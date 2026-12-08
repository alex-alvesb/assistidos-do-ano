"""Valida assistidos/**/*.yaml (schema.json) e lista/*.yaml (schema_lista.json).

Uso: python scripts/validar.py
Sai com código 1 se algum arquivo estiver errado (faz o pipeline falhar).
"""
import json
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

RAIZ = Path(__file__).resolve().parent.parent


def validar(pasta: str, schema_arq: str) -> tuple[int, int]:
    schema = json.loads((RAIZ / schema_arq).read_text(encoding="utf-8"))
    validador = Draft202012Validator(schema)
    arquivos = sorted((RAIZ / pasta).rglob("*.yaml"))
    erros = 0

    for arq in arquivos:
        nome = arq.relative_to(RAIZ)
        try:
            dados = yaml.safe_load(arq.read_text(encoding="utf-8"))
        except yaml.YAMLError as e:
            print(f"ERRO {nome}: YAML inválido: {e}")
            erros += 1
            continue
        for erro in validador.iter_errors(dados or {}):
            campo = ".".join(str(p) for p in erro.path) or "(raiz)"
            print(f"ERRO {nome}: campo '{campo}': {erro.message}")
            erros += 1
    return len(arquivos), erros


def main() -> int:
    total = erros = 0
    for pasta, schema in (("assistidos", "schema.json"), ("lista", "schema_lista.json")):
        n, e = validar(pasta, schema)
        total, erros = total + n, erros + e
    print(f"{total} arquivo(s) verificado(s), {erros} erro(s).")
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main())
