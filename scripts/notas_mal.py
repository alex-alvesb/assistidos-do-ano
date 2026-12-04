"""Baixa as notas do MyAnimeList (via Jikan) para a página "O que assistir?".

O navegador do Alex não alcança o Jikan, então o GitHub Actions baixa a lista
uma vez por semana e o site publica um mal.json com {id_do_mal: nota}.

Uso: python scripts/notas_mal.py [--forcar]
"""
import json
import sys
import time
from pathlib import Path

import requests

RAIZ = Path(__file__).resolve().parent.parent
ARQUIVO = RAIZ / "cache_mal" / "mal.json"
URL = "https://api.jikan.moe/v4/top/anime"
MAX_PAGINAS = 500   # 25 por página: até ~12.500 animes
VALIDADE = 6 * 24 * 3600  # segundos: baixa de novo depois de 6 dias


def pagina(n):
    for tentativa in range(5):
        try:
            r = requests.get(URL, params={"page": n}, timeout=30)
            if r.status_code == 429 or r.status_code >= 500:
                time.sleep(3 * (tentativa + 1))
                continue
            r.raise_for_status()
            return r.json()
        except requests.RequestException:
            time.sleep(3 * (tentativa + 1))
    return None


def main():
    forcar = "--forcar" in sys.argv
    antigo = {}
    if ARQUIVO.exists():
        antigo = json.loads(ARQUIVO.read_text(encoding="utf-8"))
        idade = time.time() - ARQUIVO.stat().st_mtime
        if not forcar and idade < VALIDADE and len(antigo) > 1000:
            print(f"mal.json tem {len(antigo)} notas e é recente; nada a fazer")
            return
    notas = dict(antigo)  # se o Jikan falhar no meio, fica com o que já tinha
    novos = 0
    for n in range(1, MAX_PAGINAS + 1):
        dados = pagina(n)
        if not dados:
            print(f"página {n} falhou; parando aqui")
            break
        for a in dados.get("data", []):
            if a.get("score"):
                notas[str(a["mal_id"])] = a["score"]
                novos += 1
        if not dados.get("pagination", {}).get("has_next_page"):
            break
        time.sleep(1.1)  # limite do Jikan: 60 por minuto
    ARQUIVO.parent.mkdir(exist_ok=True)
    ARQUIVO.write_text(json.dumps(notas, separators=(",", ":")), encoding="utf-8")
    print(f"{novos} notas baixadas agora; {len(notas)} no total")


if __name__ == "__main__":
    main()
