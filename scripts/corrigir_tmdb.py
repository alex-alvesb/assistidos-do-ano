"""Corrige um registro que ficou sem capa ou com o título errado.

Busca no TMDB pelo ID e atualiza título, título original, ano e capa.
Nota, tipo, temporada, comentário e data não mudam.

Como achar o ID: abra o título em themoviedb.org; o número está no endereço
(themoviedb.org/movie/634649-... -> 634649, tipo movie; /tv/... -> tipo tv).

Uso (pelo container, que tem o TMDB_TOKEN):
  docker compose run --rm cadastro python /repo/scripts/corrigir_tmdb.py \\
      /repo/assistidos/2024/homem-aranha-sem-volta-pra-casa.yaml 634649 movie
"""
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from importar_planilha import TMDB_IMG, tmdb  # noqa: E402


def main(arquivo: str, tmdb_id: int, media: str) -> None:
    caminho = Path(arquivo)
    dados = yaml.safe_load(caminho.read_text(encoding="utf-8"))
    d = tmdb(f"/{media}/{tmdb_id}")
    if not d:
        sys.exit(f"ID {tmdb_id} ({media}) não encontrado no TMDB.")

    data = d.get("release_date") or d.get("first_air_date") or ""
    poster = d.get("poster_path")
    temporada = dados.get("temporada")
    if media == "tv" and temporada:  # capa e ano da temporada, se existirem
        s = tmdb(f"/tv/{tmdb_id}/season/{temporada}")
        poster = s.get("poster_path") or poster
        data = s.get("air_date") or data

    dados.update({
        "titulo": d.get("title") or d.get("name") or dados["titulo"],
        "titulo_original": d.get("original_title") or d.get("original_name"),
        "ano": int(data[:4]) if data[:4].isdigit() else dados.get("ano"),
        "capa": f"{TMDB_IMG}{poster}" if poster else dados.get("capa"),
        "tmdb_id": tmdb_id,
        "tmdb_tipo": media,
    })
    caminho.write_text(yaml.safe_dump(dados, allow_unicode=True, sort_keys=False), encoding="utf-8")
    print(f"✓ {caminho.name}: {dados['titulo']} ({dados['ano']}) — capa {'ok' if dados['capa'] else 'não encontrada'}")


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[3] not in ("movie", "tv"):
        print(__doc__)
        sys.exit(1)
    main(sys.argv[1], int(sys.argv[2]), sys.argv[3])
