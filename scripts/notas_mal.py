"""Baixa as notas do MyAnimeList para a página "O que assistir?".

O navegador não consegue consultar o MyAnimeList direto, então o GitHub Actions
baixa a lista uma vez por semana e o site publica um mal.json com {id_do_mal: nota}.

Fonte: API oficial do MyAnimeList. Precisa do segredo MAL_CLIENT_ID
(Settings → Secrets and variables → Actions no repositório).

Uso: python scripts/notas_mal.py
"""
import json
import os
import sys
import time
from pathlib import Path

import requests

RAIZ = Path(__file__).resolve().parent.parent
ARQUIVO = RAIZ / "cache_mal" / "mal.json"


def pedir(url, params, headers=None, tentativas=3):
    for tentativa in range(tentativas):
        try:
            r = requests.get(url, params=params, headers=headers or {}, timeout=20)
            if r.status_code == 429 or r.status_code >= 500:
                time.sleep(3 * (tentativa + 1))
                continue
            r.raise_for_status()
            return r.json()
        except requests.HTTPError:
            raise
        except requests.RequestException as e:
            print(f"  falhou ({e.__class__.__name__}), tentando de novo")
            time.sleep(3 * (tentativa + 1))
    return None


def pelo_mal(client_id):
    """API oficial: ranking geral, 500 por página."""
    notas, offset = {}, 0
    while offset < 30000:
        dados = pedir("https://api.myanimelist.net/v2/anime/ranking",
                      {"ranking_type": "all", "limit": 500, "offset": offset, "fields": "mean", "nsfw": "true"},
                      {"X-MAL-CLIENT-ID": client_id})
        if not dados:
            print(f"MAL: offset {offset} falhou; parando aqui")
            break
        for item in dados.get("data", []):
            no = item.get("node", {})
            if no.get("mean"):
                notas[str(no["id"])] = no["mean"]
        if not dados.get("paging", {}).get("next"):
            break
        offset += 500
        time.sleep(0.5)
    return notas


def main():
    client_id = os.environ.get("MAL_CLIENT_ID", "").strip()
    if not client_id:
        print("falta o segredo MAL_CLIENT_ID; o site fica sem notas do MAL")
        sys.exit(1)
    try:
        notas = pelo_mal(client_id)
    except requests.HTTPError as e:
        print(f"erro: {e} (o MAL_CLIENT_ID está certo?)")
        notas = {}
    if not notas:
        print("nenhuma nota baixada; o site fica sem notas do MAL desta vez")
        sys.exit(1)
    ARQUIVO.parent.mkdir(exist_ok=True)
    ARQUIVO.write_text(json.dumps(notas, separators=(",", ":")), encoding="utf-8")
    print(f"{len(notas)} notas salvas")


if __name__ == "__main__":
    main()
