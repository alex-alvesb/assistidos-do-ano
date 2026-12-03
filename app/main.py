"""Assistidos do ano — tela de cadastro.

Roda em http://localhost:8080. Busca títulos no TMDB, salva cada review como
YAML em assistidos/<ano>/<titulo>.yaml e (opcionalmente) faz commit + push.
"""
import os
import re
import subprocess
import time
import unicodedata
from datetime import date
from pathlib import Path

import requests
import yaml
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from temas import buscar_temas

load_dotenv()

REPO_DIR = Path(os.getenv("REPO_DIR", Path(__file__).resolve().parent.parent))
TMDB_TOKEN = os.getenv("TMDB_TOKEN", "").strip().strip('"').strip("'")
PUBLICAR = os.getenv("PUBLICAR", "false").lower() == "true"
GITHUB_REPO = os.getenv("GITHUB_REPO", "")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")
GIT_NOME = os.getenv("GIT_NOME", "Assistidos do ano")
GIT_EMAIL = os.getenv("GIT_EMAIL", "assistidos@localhost")

TMDB_API = "https://api.themoviedb.org/3"
TMDB_IMG = "https://image.tmdb.org/t/p/w500"
GENERO_ANIMACAO = 16
TIPOS = ["filme", "serie", "anime", "animacao"]
ROTULOS = {"filme": "Filme", "serie": "Série", "anime": "Anime", "animacao": "Animação"}

app = Flask(__name__)


# ---------- TMDB ----------

def sugerir_tipo(item: dict) -> str:
    """Chuta o tipo a partir dos dados do TMDB (você pode trocar na tela)."""
    animacao = GENERO_ANIMACAO in item.get("genre_ids", [])
    if animacao and item.get("original_language") == "ja":
        return "anime"
    if animacao:
        return "animacao"
    return "serie" if item.get("media_type") == "tv" else "filme"


def tmdb_get(caminho: str, **params) -> dict:
    """Chamada genérica ao TMDB (usada para buscar os temas)."""
    longo = TMDB_TOKEN.startswith("eyJ")
    resp = requests.get(
        f"{TMDB_API}{caminho}",
        params={"language": "pt-BR", **params, **({} if longo else {"api_key": TMDB_TOKEN})},
        headers={"Authorization": f"Bearer {TMDB_TOKEN}"} if longo else {},
        timeout=10,
    )
    resp.raise_for_status()
    return resp.json()


def buscar_tmdb(termo: str) -> list[dict]:
    # token longo (eyJ...) vai no cabeçalho; a API Key curta vai na URL
    longo = TMDB_TOKEN.startswith("eyJ")
    resp = requests.get(
        f"{TMDB_API}/search/multi",
        params={"query": termo, "language": "pt-BR", "include_adult": "false",
                **({} if longo else {"api_key": TMDB_TOKEN})},
        headers={"Authorization": f"Bearer {TMDB_TOKEN}"} if longo else {},
        timeout=10,
    )
    if resp.status_code == 401:
        raise requests.RequestException("chave recusada (401). Confira o TMDB_TOKEN no .env")
    resp.raise_for_status()
    resultados = []
    for item in resp.json().get("results", []):
        if item.get("media_type") not in ("movie", "tv"):
            continue
        data = item.get("release_date") or item.get("first_air_date") or ""
        poster = item.get("poster_path")
        resultados.append({
            "tmdb_id": item["id"],
            "tmdb_tipo": item["media_type"],
            "titulo": item.get("title") or item.get("name"),
            "titulo_original": item.get("original_title") or item.get("original_name"),
            "ano": int(data[:4]) if data[:4].isdigit() else None,
            "capa": f"{TMDB_IMG}{poster}" if poster else None,
            "tipo": sugerir_tipo(item),
        })
    return resultados[:8]


# ---------- Arquivos ----------

def slug(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    texto = re.sub(r"[^a-zA-Z0-9]+", "-", texto).strip("-").lower()
    return texto or "sem-titulo"


def caminho_livre(pasta: Path, base: str) -> Path:
    """akira.yaml, akira-2.yaml (rewatch), akira-3.yaml..."""
    caminho = pasta / f"{base}.yaml"
    n = 2
    while caminho.exists():
        caminho = pasta / f"{base}-{n}.yaml"
        n += 1
    return caminho


def montar_review(d: dict) -> dict:
    tipo = d.get("tipo")
    if tipo not in TIPOS:
        raise ValueError("Tipo inválido.")
    nota = float(d.get("nota", -1))
    if not 0 <= nota <= 10 or not (nota * 4).is_integer():
        raise ValueError("A nota precisa ser de 0 a 10, de 0,25 em 0,25.")
    nota = int(nota) if nota.is_integer() else nota
    titulo = (d.get("titulo") or "").strip()
    if not titulo:
        raise ValueError("Escolha um título.")
    # só o ano importa: guarda sempre 1º de janeiro (2026 -> 2026-01-01)
    assistido_em = str(d.get("assistido_em") or date.today().year)[:4] + "-01-01"
    date.fromisoformat(assistido_em)  # valida a data
    temporada = d.get("temporada")
    capa = d.get("capa")
    if capa and not capa.startswith("https://image.tmdb.org/"):
        capa = None
    return {
        "titulo": titulo,
        "titulo_original": d.get("titulo_original"),
        "tipo": tipo,
        "ano": int(d["ano"]) if d.get("ano") else None,
        # o que não é filme e veio sem temporada vira T1 (evita confusão quando sair a T2)
        "temporada": int(temporada) if temporada else (None if tipo == "filme" or d.get("tmdb_tipo") == "movie" else 1),
        "nota": nota,
        "assistido_em": assistido_em,
        "comentario": (d.get("comentario") or "").strip() or None,
        "capa": capa,
        "tmdb_id": int(d["tmdb_id"]) if d.get("tmdb_id") else None,
        "tmdb_tipo": d.get("tmdb_tipo") if d.get("tmdb_tipo") in ("movie", "tv") else None,
        # ordem de cadastro dentro do ano (o mais novo aparece primeiro no site)
        "ordem": int(time.time()),
    }


# ---------- Git ----------

def git(*args: str) -> str:
    proc = subprocess.run(
        ["git", "-c", f"user.name={GIT_NOME}", "-c", f"user.email={GIT_EMAIL}", *args],
        cwd=REPO_DIR, capture_output=True, text=True, timeout=60, check=False,
    )
    if proc.returncode != 0:
        msg = (proc.stderr or proc.stdout).replace(GITHUB_TOKEN, "***") if GITHUB_TOKEN else proc.stderr
        raise RuntimeError(f"git {args[0]} falhou: {msg.strip()}")
    return proc.stdout


def publicar(arquivo: Path, review: dict) -> str:
    git("add", str(arquivo.relative_to(REPO_DIR)))
    nota_txt = f"{review['nota']:g}".replace(".", ",")
    git("commit", "-m", f"assistido: {review['titulo']} ({nota_txt}/10)")
    return enviar()


def enviar() -> str:
    """Puxa o que houver de novo no GitHub e envia os commits locais."""
    if not (GITHUB_REPO and GITHUB_TOKEN):
        raise RuntimeError("GITHUB_REPO e GITHUB_TOKEN precisam estar no .env")
    remoto = f"https://x-access-token:{GITHUB_TOKEN}@github.com/{GITHUB_REPO}.git"
    git("pull", "--rebase", remoto, "main")
    git("push", remoto, "HEAD:main")
    return git("rev-parse", "--short", "HEAD").strip()


def arquivo_seguro(rel: str) -> Path:
    """Garante que o caminho pedido é um .yaml dentro de assistidos/."""
    base = (REPO_DIR / "assistidos").resolve()
    alvo = (base / rel).resolve()
    if alvo.suffix != ".yaml" or base not in alvo.parents or not alvo.is_file():
        raise ValueError("Registro não encontrado.")
    return alvo


def listar_registros(ano: str) -> list[dict]:
    pasta = REPO_DIR / "assistidos" / ano
    itens = []
    for arq in pasta.glob("*.yaml"):
        dados = yaml.safe_load(arq.read_text(encoding="utf-8")) or {}
        itens.append({
            "arquivo": f"{ano}/{arq.name}",
            "titulo": dados.get("titulo"),
            "tipo": ROTULOS.get(dados.get("tipo"), dados.get("tipo") or ""),
            "temporada": dados.get("temporada"),
            "nota": dados.get("nota"),
            "capa": dados.get("capa"),
            "ano": dados.get("ano"),
            "assistido_em": str(dados.get("assistido_em", "")),
            "ordem": dados.get("ordem") or 0,
        })
    itens.sort(key=lambda i: (i["assistido_em"], i["ordem"]), reverse=True)
    return itens


# ---------- Rotas ----------

@app.get("/")
def index():
    return render_template("index.html", hoje=date.today().year,
                           publicar=PUBLICAR, token_ok=bool(TMDB_TOKEN))


@app.get("/registros")
def registros():
    pasta = REPO_DIR / "assistidos"
    anos = sorted((p.name for p in pasta.iterdir() if p.is_dir() and p.name.isdigit()), reverse=True)
    ano = request.args.get("ano") or (anos[0] if anos else str(date.today().year))
    return render_template("registros.html", anos=anos, ano=ano,
                           itens=listar_registros(ano), publicar=PUBLICAR)


@app.delete("/api/registros/<path:rel>")
def api_apagar(rel):
    try:
        arquivo = arquivo_seguro(rel)
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    titulo = (yaml.safe_load(arquivo.read_text(encoding="utf-8")) or {}).get("titulo", arquivo.stem)

    if not PUBLICAR:
        arquivo.unlink()
        return jsonify({"apagado": True, "publicado": False})
    try:
        git("rm", "-q", str(arquivo.relative_to(REPO_DIR)))
        git("commit", "-m", f"remove: {titulo}")
    except RuntimeError as e:
        return jsonify({"erro": f"Não consegui apagar: {e}"}), 500
    try:
        return jsonify({"apagado": True, "publicado": True, "commit": enviar()})
    except (RuntimeError, subprocess.TimeoutExpired) as e:
        return jsonify({"apagado": True, "publicado": False,
                        "aviso": f"Apagado, mas não publicado: {e}"})


@app.get("/api/buscar")
def api_buscar():
    termo = request.args.get("q", "").strip()
    if len(termo) < 2:
        return jsonify([])
    if not TMDB_TOKEN:
        return jsonify({"erro": "TMDB_TOKEN não configurado no .env"}), 500
    try:
        return jsonify(buscar_tmdb(termo))
    except requests.RequestException as e:
        return jsonify({"erro": f"Falha ao falar com o TMDB: {e}"}), 502


@app.post("/api/salvar")
def api_salvar():
    try:
        review = montar_review(request.get_json(force=True))
    except (ValueError, TypeError, KeyError) as e:
        return jsonify({"erro": str(e)}), 400

    # temas (gêneros + palavras-chave). Se o TMDB falhar, salva sem temas mesmo.
    if review["tmdb_id"] and review["tmdb_tipo"]:
        try:
            review["temas"] = buscar_temas(tmdb_get, review["tmdb_id"], review["tmdb_tipo"])[0]
        except requests.RequestException:
            review["temas"] = None

    pasta = REPO_DIR / "assistidos" / review["assistido_em"][:4]
    pasta.mkdir(parents=True, exist_ok=True)
    base = slug(review["titulo"])
    if review["temporada"]:
        base += f"-t{review['temporada']}"
    arquivo = caminho_livre(pasta, base)
    arquivo.write_text(
        yaml.safe_dump(review, allow_unicode=True, sort_keys=False), encoding="utf-8"
    )
    resposta = {"arquivo": str(arquivo.relative_to(REPO_DIR)), "publicado": False}

    if PUBLICAR:
        try:
            resposta["commit"] = publicar(arquivo, review)
            resposta["publicado"] = True
        except (RuntimeError, subprocess.TimeoutExpired) as e:
            resposta["aviso"] = f"Salvo, mas não publicado: {e}"
    return jsonify(resposta)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=False)
