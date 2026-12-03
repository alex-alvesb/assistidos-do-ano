"""Adiciona filmes de uma lista (CSV) direto no ano escolhido, com capa e temas.

Busca no TMDB pelo título (de preferência o original) + ano de lançamento.
Se o filme já existe no ano (mesmo ID do TMDB), é pulado: a nota existente não muda.

CSV (separado por ;): busca;ano;nota;idioma;como_voce_chama
  idioma (en, ko, pt...) é opcional e ajuda a desempatar títulos iguais.

Uso (pelo container, que tem o TMDB_TOKEN):
  docker compose run --rm cadastro python /repo/scripts/adicionar_filmes.py /repo/novos_2025.csv 2025
"""
import csv
import os
import sys
import time
from pathlib import Path

import yaml

REPO_DIR = Path(os.getenv("REPO_DIR", Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(REPO_DIR / "app"))
from importar_planilha import TMDB_IMG, caminho_livre, slug, tmdb  # noqa: E402
from temas import buscar_temas  # noqa: E402


def achar(busca: str, ano: int, idioma: str) -> dict | None:
    res = tmdb("/search/movie", query=busca, primary_release_year=ano).get("results", [])
    if not res:
        res = tmdb("/search/movie", query=busca).get("results", [])
    if idioma:
        res = [r for r in res if r.get("original_language") == idioma] or res
    return res[0] if res else None


def main(arquivo_csv: str, ano_visto: str) -> None:
    pasta = REPO_DIR / "assistidos" / ano_visto
    pasta.mkdir(parents=True, exist_ok=True)
    ja = {(yaml.safe_load(a.read_text(encoding="utf-8")) or {}).get("tmdb_id") for a in pasta.glob("*.yaml")}
    with open(arquivo_csv, encoding="utf-8-sig", newline="") as f:
        linhas = list(csv.DictReader(f, delimiter=";"))

    ordem = int(time.time())
    for n, item in enumerate(linhas):
        nome = item["como_voce_chama"]
        r = achar(item["busca"], int(item["ano"]), (item.get("idioma") or "").strip())
        if not r:
            print(f"✗ {nome}: não encontrado no TMDB (corrija a busca no CSV)")
            continue
        if r["id"] in ja:
            print(f"= {nome}: já existe em {ano_visto}, mantido como está")
            continue
        d = tmdb(f"/movie/{r['id']}")
        data = d.get("release_date") or ""
        nota = float(item["nota"].replace(",", "."))
        review = {
            "titulo": d.get("title") or nome,
            "titulo_original": d.get("original_title"),
            "tipo": "filme",
            "ano": int(data[:4]) if data[:4].isdigit() else int(item["ano"]),
            "temporada": None,
            "nota": int(nota) if nota.is_integer() else nota,
            "assistido_em": f"{ano_visto}-01-01",
            "comentario": None,
            "capa": f"{TMDB_IMG}{d['poster_path']}" if d.get("poster_path") else None,
            "tmdb_id": r["id"],
            "tmdb_tipo": "movie",
            "ordem": ordem + n,
            "temas": buscar_temas(tmdb, r["id"], "movie")[0],
        }
        destino = caminho_livre(pasta, slug(review["titulo"]))
        destino.write_text(yaml.safe_dump(review, allow_unicode=True, sort_keys=False), encoding="utf-8")
        ja.add(r["id"])
        print(f"✓ {nome} -> {review['titulo']} ({review['ano']}) nota {item['nota']}  [{destino.name}]")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    main(sys.argv[1], sys.argv[2])
