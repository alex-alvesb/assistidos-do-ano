"""Gera o site estático em _site/ a partir de assistidos/**/*.yaml.

Uso: python gerador/build.py
Cria uma página por ano (_site/2026/, _site/2025/...) e a página inicial
com o ano mais recente.
"""
import json
import shutil
import unicodedata
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import sys

import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape

RAIZ = Path(__file__).resolve().parent.parent
SAIDA = RAIZ / "_site"
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "app"))
from temas import GENEROS  # noqa: E402  (para separar "gêneros" de "temas" no filtro)

NOMES_GENEROS = {nome for nomes in GENEROS.values() for nome in nomes}
ROTULOS = {"filme": "Filme", "serie": "Série", "anime": "Anime", "animacao": "Animação"}


def normalizar(texto: str) -> str:
    """'Pânico 2' -> 'panico 2' (para a busca ignorar acentos e maiúsculas)"""
    texto = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return " ".join(texto.lower().split())


def formatar_nota(nota: float) -> str:
    """9 -> '9'   8.75 -> '8,75'"""
    return f"{nota:g}".replace(".", ",")


def carregar() -> dict[str, list[dict]]:
    por_ano = defaultdict(list)
    for arq in sorted((RAIZ / "assistidos").rglob("*.yaml")):
        item = yaml.safe_load(arq.read_text(encoding="utf-8"))
        item["assistido_em"] = str(item["assistido_em"])
        item["rotulo"] = ROTULOS[item["tipo"]]
        item["nota_txt"] = formatar_nota(item["nota"])
        ano_visto = item["assistido_em"][:4]
        # assistido no mesmo ano em que lançou (ou em que saiu a temporada)
        item["lancamento"] = bool(item.get("ano")) and str(item["ano"]) == ano_visto
        item["data_txt"] = ano_visto  # padronizado: só o ano
        campos = ("titulo", "titulo_original", "comentario")
        item["busca"] = normalizar(" ".join(str(item.get(k) or "") for k in campos))
        por_ano[item["assistido_em"][:4]].append(item)
    for itens in por_ano.values():
        itens.sort(key=lambda i: (i["assistido_em"], i.get("ordem") or 0), reverse=True)
        for n, item in enumerate(reversed(itens), start=1):
            item["numero"] = f"#{n:03d}"
    return dict(sorted(por_ano.items(), reverse=True))


def lista_temas(itens: list[dict]) -> dict[str, list[dict]]:
    """Temas da página com a quantidade de obras, separados em gêneros e temas."""
    cont = defaultdict(int)
    for i in itens:
        for tema in i.get("temas") or []:
            cont[tema] += 1
    ordenado = sorted(cont.items(), key=lambda x: (-x[1], x[0]))
    return {
        "generos": [{"nome": n, "qtd": q} for n, q in ordenado if n in NOMES_GENEROS],
        "temas": [{"nome": n, "qtd": q} for n, q in ordenado if n not in NOMES_GENEROS],
    }


def estatisticas(itens: list[dict]) -> dict:
    cont = defaultdict(int)
    for i in itens:
        cont[i["tipo"]] += 1
    media = sum(i["nota"] for i in itens) / len(itens) if itens else 0
    return {"total": len(itens), "filme": cont["filme"], "serie": cont["serie"],
            "anime": cont["anime"] + cont["animacao"], "media": f"{media:.1f}".replace(".", ",")}


def main() -> None:
    env = Environment(loader=FileSystemLoader(RAIZ / "gerador" / "templates"),
                      autoescape=select_autoescape(["html"]))
    modelo = env.get_template("ano.html")
    dados = carregar()
    anos = list(dados.keys())
    atualizado = datetime.now(timezone.utc).strftime("%d/%m/%Y")

    if SAIDA.exists():
        shutil.rmtree(SAIDA)
    SAIDA.mkdir()

    def gerar(destino: Path, ano: str, itens: list[dict], raiz: str, geral: bool = False) -> None:
        destino.mkdir(parents=True, exist_ok=True)
        html = modelo.render(ano=ano, anos=anos, itens=itens, stats=estatisticas(itens),
                             temas=lista_temas(itens),
                             raiz=raiz, atualizado=atualizado, geral=geral)
        (destino / "index.html").write_text(html, encoding="utf-8")

    for ano in anos:
        gerar(SAIDA / ano, ano, dados[ano], "../")
    ano_atual = anos[0] if anos else str(datetime.now().year)
    gerar(SAIDA, ano_atual, dados.get(ano_atual, []), "")
    # página "Geral": todos os anos juntos, do mais recente para o mais antigo
    todos = [i for ano in anos for i in dados[ano]]
    gerar(SAIDA / "geral", "geral", todos, "../", geral=True)
    # página "O que assistir?": as chaves ficam no navegador; aqui vão só os gêneros e o que já vi
    vistos = {f"{i['tmdb_tipo']}:{i['tmdb_id']}": i["nota_txt"] for i in todos if i.get("tmdb_id")}
    (SAIDA / "recomendar").mkdir()
    (SAIDA / "recomendar" / "index.html").write_text(
        env.get_template("recomendar.html").render(
            anos=anos, raiz="../",
            assistidos_json=json.dumps(vistos, ensure_ascii=False)),
        encoding="utf-8")
    # notas do MyAnimeList baixadas pelo scripts/notas_mal.py (no GitHub Actions, toda semana)
    mal = RAIZ / "cache_mal" / "mal.json"
    if mal.exists():
        shutil.copy(mal, SAIDA / "mal.json")
    (SAIDA / ".nojekyll").touch()
    print(f"Site gerado em {SAIDA} — anos: {', '.join(anos) or 'nenhum'}")


if __name__ == "__main__":
    main()
