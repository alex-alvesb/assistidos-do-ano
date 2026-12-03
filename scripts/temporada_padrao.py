"""Coloca temporada 1 em tudo que não é filme e está sem temporada.

Também corrige casos especiais (JoJo, em que cada arco é uma temporada no TMDB).
Uso (pelo container, que tem o TMDB_TOKEN para buscar a capa de cada temporada):
  docker compose run --rm cadastro python /repo/scripts/temporada_padrao.py
"""
import os
import sys
from pathlib import Path

import yaml

REPO_DIR = Path(os.getenv("REPO_DIR", Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
JOJO = 45790

# arquivo -> correções. Ordem/nota conferidas com as planilhas originais.
ESPECIAIS = {
    "2024/jojo-s-bizarre-adventure.yaml": {"temporada": 1, "comentario": "Phantom Blood"},
    "2024/jojo-s-bizarre-adventure-2.yaml": {"temporada": 1, "comentario": "Battle Tendency"},
    "2024/jojo-s-bizarre-adventure-3.yaml": {"temporada": 2, "comentario": "Stardust Crusaders"},
    "2025/jojo-s-bizarre-adventures-diamond-is-unbreakable.yaml": {
        "titulo": "JoJo's Bizarre Adventure", "titulo_original": "ジョジョの奇妙な冒険",
        "temporada": 3, "comentario": "Diamond Is Unbreakable", "tmdb_id": JOJO, "tmdb_tipo": "tv"},
    "2026/jojo-s-bizarre-adventure.yaml": {"temporada": 4, "comentario": "Golden Wind"},
    "2026/jojo-s-bizarre-adventure-2.yaml": {"temporada": 5, "comentario": "Stone Ocean"},
}
# títulos que vieram em japonês do TMDB
TITULOS = {"坂本ですが？": "Sakamoto desu ga?"}


def capa_temporada(tmdb_id: int, temporada: int) -> str | None:
    if not os.getenv("TMDB_TOKEN"):
        return None
    from importar_planilha import TMDB_IMG, tmdb
    poster = tmdb(f"/tv/{tmdb_id}/season/{temporada}").get("poster_path")
    return f"{TMDB_IMG}{poster}" if poster else None


def main() -> None:
    alterados = 0
    for arq in sorted((REPO_DIR / "assistidos").rglob("*.yaml")):
        rel = arq.relative_to(REPO_DIR / "assistidos").as_posix()
        dados = yaml.safe_load(arq.read_text(encoding="utf-8")) or {}
        antes = dict(dados)

        if rel in ESPECIAIS:
            dados.update(ESPECIAIS[rel])
            capa = capa_temporada(dados["tmdb_id"], dados["temporada"])
            if capa:
                dados["capa"] = capa
        elif dados.get("tipo") != "filme" and dados.get("tmdb_tipo") != "movie" and not dados.get("temporada"):
            dados["temporada"] = 1
        if dados.get("titulo") in TITULOS:
            dados["titulo"] = TITULOS[dados["titulo"]]

        if dados != antes:
            arq.write_text(yaml.safe_dump(dados, allow_unicode=True, sort_keys=False), encoding="utf-8")
            alterados += 1
            print(f"✓ {rel}: T{dados.get('temporada')}"
                  + (f" ({dados['comentario']})" if rel in ESPECIAIS else ""))
    print(f"\n{alterados} registro(s) alterado(s).")


if __name__ == "__main__":
    main()
