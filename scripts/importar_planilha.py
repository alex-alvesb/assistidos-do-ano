"""Importa a planilha Assistidos.xlsx (uma aba por ano) para assistidos/<ano>/*.yaml.

Funciona em duas etapas, para você conferir antes de gravar:

  1) preparar  — lê a planilha, procura cada título no TMDB e gera importacao.csv
                 (abre no Excel). Linhas marcadas VERIFICAR ou NAO_ENCONTRADO
                 merecem uma olhada: corrija o tmdb_id / tmdb_tipo, ou apague o
                 tmdb_id para importar sem capa.
  2) gravar    — lê o importacao.csv revisado, busca capa e título no TMDB e
                 grava os YAMLs. Linhas sem nota são puladas.

Uso (dentro do container, que já tem o TMDB_TOKEN do .env):
  docker compose run --rm cadastro python /repo/scripts/importar_planilha.py preparar /repo/Assistidos.xlsx
  docker compose run --rm cadastro python /repo/scripts/importar_planilha.py gravar /repo/importacao.csv
"""
import csv
import os
import re
import sys
import time
import unicodedata
from pathlib import Path

import requests
import yaml

REPO_DIR = Path(os.getenv("REPO_DIR", Path(__file__).resolve().parent.parent))
TMDB_TOKEN = os.getenv("TMDB_TOKEN", "").strip().strip('"').strip("'")
TMDB_API = "https://api.themoviedb.org/3"
TMDB_IMG = "https://image.tmdb.org/t/p/w500"
CSV_PADRAO = REPO_DIR / "importacao.csv"

COLUNAS = {  # cabeçalho da planilha -> tipo no projeto
    "filmes": "filme",
    "series": "serie",
    "animes": "anime",
    "desenhos e animacoes": "animacao",
}

# Grafias da planilha que o TMDB não encontra do jeito que estão
APELIDOS = {
    "INVENCIBLE": "Invincible",
    "THE LASTOF US": "The Last of Us",
    "THE COFFE TABLE": "The Coffee Table",
    "KAIJUU-8": "Kaiju No. 8",
    "BOKU NO HERO": "My Hero Academia",
    "XMEN PRIMEIRA CLASSE": "X-Men: Primeira Classe",
    "XMEN DIAS DE UM FUTURO ESQUECIDO": "X-Men: Dias de um Futuro Esquecido",
    "SOUSOU NO FRIEREN": "Frieren",
    "KIMETSU NO YAIBA": "Demon Slayer",
    "SUPER HEROI O FILME": "Super-Herói: O Filme",
    "GOKUSHUFUDOU": "Gokushufudou",
    "HEROI CAUTELOSO": "Cautious Hero",
    "PARIPI KOUMEI": "Ya Boy Kongming!",
    "NOZOMANU FUSHI": "Nozomanu Fushi no Boukensha",
    "SUKI NA KO GA MEGANE WO WASURETA": "The Girl I Like Forgot Her Glasses",
    "KAORU HANA WA RIN TO SAKU": "The Fragrant Flower Blooms with Dignity",
    "TOMO-CHAN IS A GIRL": "Tomo-chan Is a Girl!",
}

CAMPOS_CSV = ["ano_planilha", "ordem", "tipo", "texto_planilha", "busca", "temporada", "observacao",
              "nota", "status", "tmdb_id", "tmdb_tipo", "titulo_tmdb", "ano_tmdb", "link"]


def normalizar(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", texto.lower()).strip()


def slug(texto: str) -> str:
    return normalizar(texto).replace(" ", "-") or "sem-titulo"


def autenticacao() -> tuple[dict, dict]:
    """Aceita o token longo (eyJ..., vai no cabeçalho) ou a API Key curta (vai na URL)."""
    if TMDB_TOKEN.startswith("eyJ"):
        return {"Authorization": f"Bearer {TMDB_TOKEN}"}, {}
    return {}, {"api_key": TMDB_TOKEN}


def tmdb(caminho: str, **params) -> dict:
    cabecalho, chave = autenticacao()
    for tentativa in range(3):
        resp = requests.get(f"{TMDB_API}{caminho}", params={"language": "pt-BR", **chave, **params},
                            headers=cabecalho, timeout=15)
        if resp.status_code == 401:
            sys.exit(f"TMDB recusou a chave (401): {resp.json().get('status_message', '')}\n"
                     "Confira o TMDB_TOKEN no .env (sem aspas e sem espaços).")
        if resp.status_code == 429:  # limite de requisições: espera e tenta de novo
            time.sleep(2 * (tentativa + 1))
            continue
        if resp.status_code == 404:
            return {}
        resp.raise_for_status()
        return resp.json()
    return {}


# ---------- Etapa 1: preparar ----------

def analisar(texto: str, tipo: str) -> dict:
    """'TOKYO REVENGERS S2 (2023)' -> busca='TOKYO REVENGERS', temporada=2, ano=2023"""
    t = re.sub(r"\s+", " ", texto).strip()
    info = {"ano": None, "temporada": None, "observacao": ""}

    m = re.search(r"\((\d{4})\)", t)
    if m:
        info["ano"] = int(m.group(1))
        t = t.replace(m.group(0), " ")
    t = re.sub(r"\([^)]*\)", " ", t)          # (CAVEIRA), (BLUE BOX)... são só lembretes
    m = re.search(r"\bPARTE (\d+)\b", t)
    if m:
        info["observacao"] = f"Parte {m.group(1)}"
        t = t.replace(m.group(0), " ")
    t = re.sub(r"\s+", " ", t).strip()

    if tipo != "filme":
        m = re.search(r"\s+S?(\d{1,2})$", t)
        if m:
            info["temporada"] = int(m.group(1))
            t = t[: m.start()].strip()

    info["busca"] = APELIDOS.get(t, t)
    return info


def ler_planilha(caminho: Path) -> list[dict]:
    import openpyxl
    wb = openpyxl.load_workbook(caminho, data_only=True, read_only=True)
    linhas, vistos = [], set()
    for ws in wb.worksheets:
        if not ws.title.strip().isdigit():
            continue
        rows = list(ws.iter_rows(values_only=True))
        # o cabeçalho é a primeira linha que tem "Filmes", "Séries"...
        topo = next((n for n, row in enumerate(rows)
                     if any(COLUNAS.get(normalizar(v or "")) for v in row)), None)
        if topo is None:
            continue
        blocos = []  # (coluna do título, coluna da nota, tipo)
        for i, nome in enumerate(rows[topo]):
            tipo = COLUNAS.get(normalizar(nome or ""))
            if tipo:
                blocos.append((i, i + 1, tipo))
        for tipo_idx, (col_t, col_n, tipo) in enumerate(blocos):
            for r, row in enumerate(rows[topo + 1:], start=1):
                texto = row[col_t] if col_t < len(row) else None
                if not texto or not str(texto).strip():
                    continue
                chave = (ws.title, tipo, normalizar(texto))
                if chave in vistos:  # linha repetida na mesma aba
                    continue
                vistos.add(chave)
                nota = row[col_n] if col_n < len(row) else None
                linhas.append({"ano_planilha": ws.title.strip(), "ordem": tipo_idx * 1000 + r,
                               "tipo": tipo, "texto_planilha": str(texto).strip(),
                               "nota": nota if isinstance(nota, (int, float)) else None})
    return linhas


def melhor_resultado(info: dict, tipo: str) -> tuple[dict | None, str, str]:
    """Retorna (resultado, tmdb_tipo, status)."""
    ordem = ["movie", "tv"] if tipo == "filme" else ["tv", "movie"]
    for media in ordem:
        params = {"query": info["busca"]}
        if info["ano"] and media == "movie":
            params["primary_release_year"] = info["ano"]
        if info["ano"] and media == "tv" and not info["temporada"]:
            params["first_air_date_year"] = info["ano"]
        res = tmdb(f"/search/{media}", **params).get("results", [])
        if not res and len(params) > 1:  # tenta de novo sem o ano
            res = tmdb(f"/search/{media}", query=info["busca"]).get("results", [])
        if res:
            r = res[0]
            nomes = {normalizar(r.get(k) or "") for k in ("title", "name", "original_title", "original_name")}
            data = r.get("release_date") or r.get("first_air_date") or ""
            mesmo_nome = normalizar(info["busca"]) in nomes
            ano_ok = not info["ano"] or data[:4] == str(info["ano"]) or info["temporada"]
            status = "OK" if mesmo_nome and ano_ok and media == ordem[0] else "VERIFICAR"
            return r, media, status
    return None, "", "NAO_ENCONTRADO"


def preparar(planilha: str) -> None:
    linhas = ler_planilha(Path(planilha))
    print(f"{len(linhas)} títulos na planilha. Procurando no TMDB...")
    saida = []
    for n, item in enumerate(linhas, start=1):
        info = analisar(item["texto_planilha"], item["tipo"])
        r, media, status = melhor_resultado(info, item["tipo"])
        if item["nota"] is None:
            status = "SEM_NOTA"
        data = (r or {}).get("release_date") or (r or {}).get("first_air_date") or ""
        saida.append({
            **item, "busca": info["busca"], "temporada": info["temporada"] or "",
            "observacao": info["observacao"], "status": status,
            "nota": "" if item["nota"] is None else str(item["nota"]).replace(".", ","),
            "tmdb_id": r["id"] if r else "", "tmdb_tipo": media,
            "titulo_tmdb": (r or {}).get("title") or (r or {}).get("name") or "",
            "ano_tmdb": data[:4],
            "link": f"https://www.themoviedb.org/{media}/{r['id']}" if r else "",
        })
        print(f"[{n:3}/{len(linhas)}] {status:15} {item['texto_planilha']}  ->  {saida[-1]['titulo_tmdb']}")

    with open(CSV_PADRAO, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS_CSV, delimiter=";")
        w.writeheader()
        w.writerows(saida)
    contagem = {s: sum(1 for x in saida if x["status"] == s) for s in ("OK", "VERIFICAR", "NAO_ENCONTRADO", "SEM_NOTA")}
    print(f"\nGerado {CSV_PADRAO.name}: {contagem}")
    print("Revise no Excel e depois rode a etapa 'gravar'.")


# ---------- Etapa 2: gravar ----------

def caminho_livre(pasta: Path, base: str) -> Path:
    caminho, n = pasta / f"{base}.yaml", 2
    while caminho.exists():
        caminho, n = pasta / f"{base}-{n}.yaml", n + 1
    return caminho


def gravar(arquivo_csv: str) -> None:
    with open(arquivo_csv, encoding="utf-8-sig", newline="") as f:
        linhas = list(csv.DictReader(f, delimiter=";"))
    gravados = pulados = 0
    for item in linhas:
        nota_txt = (item.get("nota") or "").strip().replace(",", ".")
        if not nota_txt:
            pulados += 1
            continue
        nota = float(nota_txt)
        nota = int(nota) if nota.is_integer() else nota
        temporada = int(item["temporada"]) if (item.get("temporada") or "").strip() else None
        tmdb_id = (item.get("tmdb_id") or "").strip()
        media = (item.get("tmdb_tipo") or "").strip()

        titulo, original, ano, capa = item["texto_planilha"].title(), None, None, None
        if tmdb_id and media in ("movie", "tv"):
            d = tmdb(f"/{media}/{tmdb_id}")
            if d:
                titulo = d.get("title") or d.get("name") or titulo
                original = d.get("original_title") or d.get("original_name")
                data = d.get("release_date") or d.get("first_air_date") or ""
                ano = int(data[:4]) if data[:4].isdigit() else None
                poster = d.get("poster_path")
                if media == "tv" and temporada:  # capa da temporada, se existir
                    s = tmdb(f"/tv/{tmdb_id}/season/{temporada}")
                    if s.get("poster_path"):
                        poster = s["poster_path"]
                    data_s = s.get("air_date") or ""
                    ano = int(data_s[:4]) if data_s[:4].isdigit() else ano
                capa = f"{TMDB_IMG}{poster}" if poster else None
        else:
            media, tmdb_id = None, None

        review = {
            "titulo": titulo, "titulo_original": original, "tipo": item["tipo"], "ano": ano,
            "temporada": temporada, "nota": nota,
            "assistido_em": f"{item['ano_planilha']}-01-01",
            "comentario": item.get("observacao") or None, "capa": capa,
            "tmdb_id": int(tmdb_id) if tmdb_id else None, "tmdb_tipo": media,
            "ordem": int(item["ordem"]),
        }
        pasta = REPO_DIR / "assistidos" / item["ano_planilha"]
        pasta.mkdir(parents=True, exist_ok=True)
        base = slug(titulo) + (f"-t{temporada}" if temporada else "")
        destino = caminho_livre(pasta, base)
        destino.write_text(yaml.safe_dump(review, allow_unicode=True, sort_keys=False), encoding="utf-8")
        gravados += 1
        print(f"✓ {destino.relative_to(REPO_DIR)}")
    print(f"\n{gravados} gravado(s), {pulados} pulado(s) por não ter nota.")
    print("Confira com: python scripts/validar.py   e depois faça commit + push.")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("preparar", "gravar"):
        print(__doc__)
        sys.exit(1)
    if not TMDB_TOKEN:
        sys.exit("TMDB_TOKEN não encontrado. Rode pelo docker compose (ele lê o .env).")
    preparar(sys.argv[2]) if sys.argv[1] == "preparar" else gravar(sys.argv[2])
