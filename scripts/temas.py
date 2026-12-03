"""Preenche o campo "temas" de todos os registros (gêneros + palavras-chave do TMDB).

Uso (pelo container, que tem o TMDB_TOKEN):
  docker compose run --rm cadastro python /repo/scripts/temas.py          # só quem não tem temas
  docker compose run --rm cadastro python /repo/scripts/temas.py --todos  # refaz todos

No fim, grava temas_sem_traducao.txt com as palavras-chave em inglês que
ainda não estão no dicionário (app/temas.py), das mais comuns para as menos.
"""
import os
import sys
from collections import Counter
from pathlib import Path

import yaml

REPO_DIR = Path(os.getenv("REPO_DIR", Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(REPO_DIR / "app"))
from importar_planilha import tmdb  # noqa: E402
from temas import MINIMO, buscar_temas  # noqa: E402

CACHE: dict = {}  # mesma obra em vários registros (temporadas) busca uma vez só


def main(todos: bool) -> None:
    faltando, sem_traducao, alterados = [], Counter(), 0
    arquivos = sorted((REPO_DIR / "assistidos").rglob("*.yaml"))
    for n, arq in enumerate(arquivos, start=1):
        dados = yaml.safe_load(arq.read_text(encoding="utf-8")) or {}
        if dados.get("temas") and not todos:
            continue
        chave = (dados.get("tmdb_id"), dados.get("tmdb_tipo"))
        if not all(chave):
            faltando.append((arq, []))
            continue
        if chave not in CACHE:
            CACHE[chave] = buscar_temas(tmdb, *chave)
            sem_traducao.update(CACHE[chave][1])
        # temas_extras (escritos à mão) sempre entram no fim
        lista = list(CACHE[chave][0])
        lista += [x for x in (dados.get("temas_extras") or []) if x not in lista]
        dados["temas"] = lista
        arq.write_text(yaml.safe_dump(dados, allow_unicode=True, sort_keys=False), encoding="utf-8")
        alterados += 1
        if len(lista) < MINIMO:
            faltando.append((arq, lista))
        print(f"[{n:3}/{len(arquivos)}] {dados['titulo'][:40]:40} {', '.join(lista)}")

    (REPO_DIR / "temas_sem_traducao.txt").write_text(
        "".join(f"{qtd:3}  {nome}\n" for nome, qtd in sem_traducao.most_common()), encoding="utf-8")
    print(f"\n{alterados} registro(s) com temas.")
    if faltando:
        print(f"{len(faltando)} ficaram com menos de {MINIMO} temas (veja temas_sem_traducao.txt):")
        for arq, lista in faltando:
            print(f"  {arq.relative_to(REPO_DIR)}: {len(lista)}")


if __name__ == "__main__":
    main("--todos" in sys.argv)
