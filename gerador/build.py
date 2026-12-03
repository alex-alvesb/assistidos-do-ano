"""Gera o site estático em _site/ a partir de assistidos/**/*.yaml.

Uso: python gerador/build.py
Cria uma página por ano (_site/2026/, _site/2025/...) e a página inicial
com o ano mais recente.
"""
import shutil
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape

RAIZ = Path(__file__).resolve().parent.parent
SAIDA = RAIZ / "_site"
ROTULOS = {"filme": "Filme", "serie": "Série", "anime": "Anime", "animacao": "Animação"}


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
        por_ano[item["assistido_em"][:4]].append(item)
    for itens in por_ano.values():
        itens.sort(key=lambda i: (i["assistido_em"], i.get("ordem") or 0), reverse=True)
        for n, item in enumerate(reversed(itens), start=1):
            item["numero"] = f"#{n:03d}"
    return dict(sorted(por_ano.items(), reverse=True))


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

    def gerar(destino: Path, ano: str, raiz: str) -> None:
        destino.mkdir(parents=True, exist_ok=True)
        html = modelo.render(ano=ano, anos=anos, itens=dados.get(ano, []),
                             stats=estatisticas(dados.get(ano, [])),
                             raiz=raiz, atualizado=atualizado)
        (destino / "index.html").write_text(html, encoding="utf-8")

    for ano in anos:
        gerar(SAIDA / ano, ano, "../")
    ano_atual = anos[0] if anos else str(datetime.now().year)
    gerar(SAIDA, ano_atual, "")
    (SAIDA / ".nojekyll").touch()
    print(f"Site gerado em {SAIDA} — anos: {', '.join(anos) or 'nenhum'}")


if __name__ == "__main__":
    main()
