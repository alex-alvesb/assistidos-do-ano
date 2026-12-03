"""Padroniza a data de todos os registros para só o ano (AAAA-01-01).

Registros cadastrados pela tela que ainda não têm "ordem" ganham uma, para
continuarem aparecendo como os mais recentes do ano.
Uso: python scripts/padronizar_ano.py
"""
import os
import time
from pathlib import Path

import yaml

REPO_DIR = Path(os.getenv("REPO_DIR", Path(__file__).resolve().parent.parent))


def main() -> None:
    agora, alterados = int(time.time()), 0
    for arq in sorted((REPO_DIR / "assistidos").rglob("*.yaml")):
        dados = yaml.safe_load(arq.read_text(encoding="utf-8")) or {}
        antes = dict(dados)
        dados["assistido_em"] = str(dados["assistido_em"])[:4] + "-01-01"
        if not dados.get("ordem"):
            dados["ordem"] = agora
            agora += 1
        if dados != antes:
            arq.write_text(yaml.safe_dump(dados, allow_unicode=True, sort_keys=False), encoding="utf-8")
            alterados += 1
            print(f"✓ {arq.relative_to(REPO_DIR)}: {antes['assistido_em']} -> {dados['assistido_em']}")
    print(f"\n{alterados} registro(s) alterado(s).")


if __name__ == "__main__":
    main()
