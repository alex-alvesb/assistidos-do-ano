"""Busca as notas (IMDb, Rotten Tomatoes, Metacritic) das obras da lista "Quero ver".

Roda no GitHub Actions antes de gerar o site. Usa o MDBList (segredo MDBLIST_KEY)
e guarda as notas em notas_cache/lista.json; cada nota vale por 7 dias,
para não gastar o limite diário do MDBList a cada publicação.
As notas do MyAnimeList dos animes vêm do mal.json (scripts/notas_mal.py).

Uso: python scripts/notas_lista.py
"""
import json
import os
import time
from pathlib import Path

import requests
import yaml

RAIZ = Path(__file__).resolve().parent.parent
CACHE = RAIZ / "notas_cache" / "lista.json"
VALIDADE = 7 * 24 * 3600


def nota(item: dict, fonte: str):
    for r in item.get("ratings") or []:
        if r.get("source") == fonte and r.get("value") is not None:
            return r["value"]
    return None


def main() -> None:
    chave = os.environ.get("MDBLIST_KEY", "").strip()
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    if not chave:
        print("sem MDBLIST_KEY: a lista fica só com as notas já guardadas")
        return
    agora = time.time()
    novas = 0
    for arq in sorted((RAIZ / "lista").glob("*.yaml")):
        d = yaml.safe_load(arq.read_text(encoding="utf-8")) or {}
        if not (d.get("tmdb_id") and d.get("tmdb_tipo")):
            continue
        id_ = f"{d['tmdb_tipo']}:{d['tmdb_id']}"
        if agora - cache.get(id_, {}).get("em", 0) < VALIDADE:
            continue
        tipo = "movie" if d["tmdb_tipo"] == "movie" else "show"
        try:
            r = requests.get(f"https://api.mdblist.com/tmdb/{tipo}/{d['tmdb_id']}",
                             params={"apikey": chave}, timeout=20)
            if r.status_code in (401, 403, 429):
                print(f"MDBList respondeu {r.status_code}; parando por aqui")
                break
            r.raise_for_status()
            item = r.json()
        except (requests.RequestException, ValueError) as e:
            print(f"  {d['titulo']}: falhou ({e.__class__.__name__})")
            continue
        cache[id_] = {"imdb": nota(item, "imdb"), "rt": nota(item, "tomatoes"),
                      "publico": nota(item, "popcorn"), "meta": nota(item, "metacritic"), "em": agora}
        novas += 1
        time.sleep(0.3)
    CACHE.parent.mkdir(exist_ok=True)
    CACHE.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
    print(f"{novas} nota(s) buscada(s) agora; {len(cache)} no cache")


if __name__ == "__main__":
    main()
