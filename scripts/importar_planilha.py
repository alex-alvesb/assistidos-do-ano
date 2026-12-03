"""Importa a planilha Assistidos.xlsx (uma aba por ano) para assistidos/<ano>/*.yaml.

Funciona em duas etapas, para você conferir antes de gravar:

  1) preparar  — lê a planilha, procura cada título no TMDB e gera importacao.csv
                 (abre no Excel). Linhas marcadas VERIFICAR ou NAO_ENCONTRADO
                 merecem uma olhada: corrija o tmdb_id / tmdb_tipo, ou apague o
                 tmdb_id para importar sem capa.
  2) gravar    — lê o importacao.csv revisado, busca capa e título no TMDB e
                 grava os YAMLs. Linhas sem nota são puladas.

Planilha do NR Awards (só a coluna de notas do ALECO):
  preparar-nr — lê todas as abas com ano (NR AWARDS 2025, NR AWARDS 2026...).
     Linhas sem nota do ALECO são ignoradas. Se o título já existe no ano:
     nota igual -> JA_EXISTE (pula); nota diferente -> ATUALIZAR (vale a nota da NR).
     Depois rode o mesmo 'gravar'.

Uso (dentro do container, que já tem o TMDB_TOKEN do .env):
  docker compose run --rm cadastro python /repo/scripts/importar_planilha.py preparar /repo/Assistidos.xlsx
  docker compose run --rm cadastro python /repo/scripts/importar_planilha.py gravar /repo/importacao.csv
  docker compose run --rm cadastro python /repo/scripts/importar_planilha.py preparar-nr /repo/NR.xlsx
"""
import csv
import os
import re
import sys
import time
import unicodedata
from pathlib import Path

import requests
import yaml

REPO_DIR = Path(os.getenv("REPO_DIR", Path(__file__).resolve().parent.parent))
TMDB_TOKEN = os.getenv("TMDB_TOKEN", "").strip().strip('"').strip("'")
TMDB_API = "https://api.themoviedb.org/3"
TMDB_IMG = "https://image.tmdb.org/t/p/w500"
GENERO_ANIMACAO = 16
CSV_PADRAO = REPO_DIR / "importacao.csv"

sys.path.insert(0, str(REPO_DIR / "app"))
from temas import buscar_temas  # noqa: E402

COLUNAS = {  # cabeçalho da planilha -> tipo no projeto
    "filmes": "filme",
    "series": "serie",
    "animes": "anime",
    "desenhos e animacoes": "animacao",
}

# Grafias da planilha que o TMDB não encontra do jeito que estão
APELIDOS = {
    "INVENCIBLE": "Invincible",
    "THE LASTOF US": "The Last of Us",
    "THE COFFE TABLE": "The Coffee Table",
    "KAIJUU-8": "Kaiju No. 8",
    "BOKU NO HERO": "My Hero Academia",
    "XMEN PRIMEIRA CLASSE": "X-Men: Primeira Classe",
    "XMEN DIAS DE UM FUTURO ESQUECIDO": "X-Men: Dias de um Futuro Esquecido",
    "SOUSOU NO FRIEREN": "Frieren",
    "KIMETSU NO YAIBA": "Demon Slayer",
    "SUPER HEROI O FILME": "Super-Herói: O Filme",
    "GOKUSHUFUDOU": "Gokushufudou",
    "HEROI CAUTELOSO": "Cautious Hero",
    "PARIPI KOUMEI": "Ya Boy Kongming!",
    "NOZOMANU FUSHI": "Nozomanu Fushi no Boukensha",
    "SUKI NA KO GA MEGANE WO WASURETA": "The Girl I Like Forgot Her Glasses",
    "KAORU HANA WA RIN TO SAKU": "The Fragrant Flower Blooms with Dignity",
    "TOMO-CHAN IS A GIRL": "Tomo-chan Is a Girl!",
    "INVENCIVEL": "Invincible",
    "VIGILANTE: BOKU NO HERO": "My Hero Academia: Vigilantes",
    "ZERO NO TSUKAIMA": "The Familiar of Zero",
    "DR STONE: SCIENCE FUTURE": "Dr. Stone",
    "SENTENCED TO BE A HERO": "Sentenced to Be a Hero",
    "MARVEL - O JUSTICEIRO": "O Justiceiro",
    "KAIJUU 8-GOU": "Kaiju No. 8",
    "BOKU NO HERO: FINAL SEASON": "My Hero Academia",
    "YOFUKASHI NO UTA": "Call of the Night",
    "DANDADAN": "Dan Da Dan",
    "SAKAMOTO DESU GA?": "Haven't You Heard? I'm Sakamoto",
    "PIRATAS DO CARIBE: A MALDIÇÃO DO PEROLA NEGRA": "Piratas do Caribe: A Maldição do Pérola Negra",
}

# Trocas de grafia dentro do título (erros de digitação da planilha)
CORRECOES = {"CARILLE": "CARIBE"}

CAMPOS_CSV = ["ano_planilha", "ordem", "tipo", "texto_planilha", "busca", "temporada", "observacao",
              "nota", "status", "tmdb_id", "tmdb_tipo", "titulo_tmdb", "ano_tmdb", "link",
              "arquivo_existente", "nota_atual"]


def normalizar(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", texto.lower()).strip()


def slug(texto: str) -> str:
    return normalizar(texto).replace(" ", "-") or "sem-titulo"


def autenticacao() -> tuple[dict, dict]:
    """Aceita o token longo (eyJ..., vai no cabeçalho) ou a API Key curta (vai na URL)."""
    if TMDB_TOKEN.startswith("eyJ"):
        return {"Authorization": f"Bearer {TMDB_TOKEN}"}, {}
    return {}, {"api_key": TMDB_TOKEN}


def tmdb(caminho: str, **params) -> dict:
    cabecalho, chave = autenticacao()
    for tentativa in range(3):
        resp = requests.get(f"{TMDB_API}{caminho}", params={"language": "pt-BR", **chave, **params},
                            headers=cabecalho, timeout=15)
        if resp.status_code == 401:
            sys.exit(f"TMDB recusou a chave (401): {resp.json().get('status_message', '')}\n"
                     "Confira o TMDB_TOKEN no .env (sem aspas e sem espaços).")
        if resp.status_code == 429:  # limite de requisições: espera e tenta de novo
            time.sleep(2 * (tentativa + 1))
            continue
        if resp.status_code == 404:
            return {}
        resp.raise_for_status()
        return resp.json()
    return {}


# ---------- Etapa 1: preparar ----------

def analisar(texto: str, tipo: str) -> dict:
    """'TOKYO REVENGERS S2 (2023)' -> busca='TOKYO REVENGERS', temporada=2, ano=2023"""
    t = re.sub(r"\s+", " ", texto).strip()
    info = {"ano": None, "temporada": None, "observacao": ""}

    m = re.search(r"\[([^\]]*)\]", t)  # [observação] vira comentário do registro
    if m:
        info["observacao"] = m.group(1).strip()
        t = t.replace(m.group(0), " ")
    m = re.search(r"\((\d{4})\)", t)
    if m:
        info["ano"] = int(m.group(1))
        t = t.replace(m.group(0), " ")
    t = re.sub(r"\([^)]*\)", " ", t)          # (CAVEIRA), (BLUE BOX)... são só lembretes
    m = re.search(r"\bPARTE (\d+)\b", t)
    if m:
        parte = f"Parte {m.group(1)}"
        info["observacao"] = f"{info['observacao']}, {parte}" if info["observacao"] else parte
        t = t.replace(m.group(0), " ")
    t = re.sub(r"\s+", " ", t).strip()

    if tipo != "filme":
        m = re.search(r"\s+S?(\d{1,2})$", t)
        if m:
            info["temporada"] = int(m.group(1))
            t = t[: m.start()].strip()

    for errado, certo in CORRECOES.items():
        t = t.replace(errado, certo)
    t = re.sub(r"([A-Z])\1{2,}", r"\1", t)    # LAAAAAST -> LAST
    info["busca"] = APELIDOS.get(t, t)
    return info


def ler_planilha(caminho: Path) -> list[dict]:
    import openpyxl
    wb = openpyxl.load_workbook(caminho, data_only=True, read_only=True)
    linhas, vistos = [], set()
    for ws in wb.worksheets:
        if not ws.title.strip().isdigit():
            continue
        rows = list(ws.iter_rows(values_only=True))
        # o cabeçalho é a primeira linha que tem "Filmes", "Séries"...
        topo = next((n for n, row in enumerate(rows)
                     if any(COLUNAS.get(normalizar(v or "")) for v in row)), None)
        if topo is None:
            continue
        blocos = []  # (coluna do título, coluna da nota, tipo)
        for i, nome in enumerate(rows[topo]):
            tipo = COLUNAS.get(normalizar(nome or ""))
            if tipo:
                blocos.append((i, i + 1, tipo))
        for tipo_idx, (col_t, col_n, tipo) in enumerate(blocos):
            for r, row in enumerate(rows[topo + 1:], start=1):
                texto = row[col_t] if col_t < len(row) else None
                if not texto or not str(texto).strip():
                    continue
                chave = (ws.title, tipo, normalizar(texto))
                if chave in vistos:  # linha repetida na mesma aba
                    continue
                vistos.add(chave)
                nota = row[col_n] if col_n < len(row) else None
                linhas.append({"ano_planilha": ws.title.strip(), "ordem": tipo_idx * 1000 + r,
                               "tipo": tipo, "texto_planilha": str(texto).strip(),
                               "nota": nota if isinstance(nota, (int, float)) else None})
    return linhas


def melhor_resultado(info: dict, tipo: str) -> tuple[dict | None, str, str]:
    """Retorna (resultado, tmdb_tipo, status)."""
    ordem = ["movie", "tv"] if tipo == "filme" else ["tv", "movie"]
    for media in ordem:
        params = {"query": info["busca"]}
        if info["ano"] and media == "movie":
            params["primary_release_year"] = info["ano"]
        if info["ano"] and media == "tv" and not info["temporada"]:
            params["first_air_date_year"] = info["ano"]
        res = tmdb(f"/search/{media}", **params).get("results", [])
        if not res and len(params) > 1:  # tenta de novo sem o ano
            res = tmdb(f"/search/{media}", query=info["busca"]).get("results", [])
        if res:
            r = res[0]
            nomes = {normalizar(r.get(k) or "") for k in ("title", "name", "original_title", "original_name")}
            data = r.get("release_date") or r.get("first_air_date") or ""
            mesmo_nome = normalizar(info["busca"]) in nomes
            ano_ok = not info["ano"] or data[:4] == str(info["ano"]) or info["temporada"]
            status = "OK" if mesmo_nome and ano_ok and media == ordem[0] else "VERIFICAR"
            return r, media, status
    return None, "", "NAO_ENCONTRADO"


def preparar(planilha: str) -> None:
    linhas = ler_planilha(Path(planilha))
    print(f"{len(linhas)} títulos na planilha. Procurando no TMDB...")
    saida = []
    for n, item in enumerate(linhas, start=1):
        info = analisar(item["texto_planilha"], item["tipo"])
        r, media, status = melhor_resultado(info, item["tipo"])
        if item["nota"] is None:
            status = "SEM_NOTA"
        data = (r or {}).get("release_date") or (r or {}).get("first_air_date") or ""
        saida.append({
            **item, "busca": info["busca"], "temporada": info["temporada"] or "",
            "observacao": info["observacao"], "status": status,
            "nota": "" if item["nota"] is None else str(item["nota"]).replace(".", ","),
            "tmdb_id": r["id"] if r else "", "tmdb_tipo": media,
            "titulo_tmdb": (r or {}).get("title") or (r or {}).get("name") or "",
            "ano_tmdb": data[:4],
            "link": f"https://www.themoviedb.org/{media}/{r['id']}" if r else "",
        })
        print(f"[{n:3}/{len(linhas)}] {status:15} {item['texto_planilha']}  ->  {saida[-1]['titulo_tmdb']}")

    escrever_csv(saida)


# ---------- Etapa 1 (formato NR Awards) ----------

BLOCOS_NR = {"filmes": "filme", "series desenhos": "serie", "animes": "anime"}


def ler_planilha_nr(caminho: Path, aba: str, pessoa: str = "ALECO") -> list[dict]:
    import openpyxl
    wb = openpyxl.load_workbook(caminho, data_only=True, read_only=True)
    ws = wb[aba]
    rows = list(ws.iter_rows(values_only=True))
    topo = next(n for n, row in enumerate(rows) if any(normalizar(v or "") in BLOCOS_NR for v in row))
    cab = [normalizar(v or "") for v in rows[topo]]
    ano_aba = re.search(r"\d{4}", aba).group(0)
    linhas, vistos = [], set()
    for col, nome in enumerate(cab):
        tipo = BLOCOS_NR.get(nome)
        if not tipo:
            continue
        col_ano = col + 1
        col_nota = next(i for i in range(col + 1, len(cab)) if cab[i] == normalizar(pessoa))
        for r, row in enumerate(rows[topo + 1:], start=1):
            texto, nota = row[col], row[col_nota]
            if not texto or not isinstance(nota, (int, float)):
                continue  # sem nota da pessoa: ignora
            chave = (tipo, normalizar(texto))
            if chave in vistos:
                continue
            vistos.add(chave)
            linhas.append({"ano_planilha": ano_aba, "ordem": col * 1000 + r,
                           "tipo": tipo, "texto_planilha": str(texto).strip(),
                           "ano_coluna": row[col_ano], "nota": round(float(nota), 2)})
    return linhas


def analisar_nr(item: dict) -> dict:
    """Junta o nome com a coluna ANO: 2011 | 'T2: 2025' | 'T1: 2015 | T2: 2018'."""
    texto = item["texto_planilha"]
    m = re.search(r"\s+-\s+(ARCO .+)$", texto)        # BLEACH - ARCO ARRANKAR PARTE 1
    arco = m.group(1).title() if m else ""
    if m:
        texto = texto[: m.start()]
    info = analisar(texto, item["tipo"])
    if arco:
        info["observacao"] = ", ".join(x for x in (arco, info["observacao"]) if x)
    if item["tipo"] == "filme" and re.search(r"\s1$", info["busca"]):
        info["busca"] = info["busca"][:-2]               # TODO MUNDO EM PÂNICO 1 -> ...PÂNICO
    if normalizar(item["texto_planilha"]) == "dr stone science future":
        info["temporada"], info["observacao"] = 4, "Science Future"
    if normalizar(item["texto_planilha"]) == "boku no hero final season":
        info["temporada"], info["observacao"] = 8, "Final Season"
    ano_col = item["ano_coluna"]
    if isinstance(ano_col, (int, float)):
        info["ano"] = int(ano_col)
    elif isinstance(ano_col, str):
        temporadas = re.findall(r"T(\d+)", ano_col)
        anos = re.findall(r"\d{4}", ano_col)
        if info["temporada"] is None and len(temporadas) == 1 and int(temporadas[0]) > 1:
            info["temporada"] = int(temporadas[0])
        if anos and not info["temporada"]:
            info["ano"] = int(anos[0])
        m = re.search(r"PART\w*\s*(\d+)", ano_col.upper())
        if m and not info["observacao"]:
            info["observacao"] = f"Parte {m.group(1)}"
    return info


def existentes(ano: str) -> list[tuple[Path, dict]]:
    pasta = REPO_DIR / "assistidos" / ano
    return [(a, yaml.safe_load(a.read_text(encoding="utf-8")) or {}) for a in sorted(pasta.glob("*.yaml"))]


def parte_de(texto: str) -> str:
    m = re.search(r"parte\s*(\d+)", normalizar(texto or ""))
    return m.group(1) if m else ""


def procurar_existente(ja: list, r: dict | None, info: dict) -> tuple[Path, dict] | None:
    """Mesmo título (pelo ID do TMDB ou pelo nome), mesma temporada e mesma parte."""
    nome_tmdb = normalizar((r or {}).get("title") or (r or {}).get("name") or "-")
    for caminho, e in ja:
        mesmo_id = r is not None and e.get("tmdb_id") == r["id"]
        mesmo_nome = normalizar(e.get("titulo", "")) in (normalizar(info["busca"]), nome_tmdb)
        mesma_temp = (e.get("temporada") or 1) == (info["temporada"] or 1)
        mesma_parte = parte_de(e.get("comentario")) == parte_de(info["observacao"])
        if (mesmo_id or mesmo_nome) and mesma_temp and mesma_parte:
            return caminho, e
    return None


def abas_nr(planilha: str) -> list[str]:
    import openpyxl
    wb = openpyxl.load_workbook(planilha, read_only=True)
    return [n for n in wb.sheetnames if re.search(r"\d{4}", n)]


def preparar_nr(planilha: str, abas: list[str]) -> None:
    saida = []
    for aba in abas:
        linhas = ler_planilha_nr(Path(planilha), aba)
        if not linhas:
            continue
        ja = existentes(linhas[0]["ano_planilha"])
        print(f"\n== {aba}: {len(linhas)} títulos com nota do ALECO. Procurando no TMDB...")
        for n, item in enumerate(linhas, start=1):
            info = analisar_nr(item)
            r, media, status = melhor_resultado(info, item["tipo"])
            tipo = item["tipo"]
            if r and tipo == "serie" and GENERO_ANIMACAO in r.get("genre_ids", []):
                tipo = "animacao"  # coluna SÉRIES/DESENHOS: desenho vira animação
            arquivo, nota_atual = "", ""
            achado = procurar_existente(ja, r, info)
            if achado:
                caminho, e = achado
                arquivo = str(caminho.relative_to(REPO_DIR))
                nota_atual = f"{e.get('nota'):g}".replace(".", ",")
                status = "JA_EXISTE" if float(e.get("nota")) == item["nota"] else "ATUALIZAR"
            data = (r or {}).get("release_date") or (r or {}).get("first_air_date") or ""
            saida.append({
                "ano_planilha": item["ano_planilha"], "ordem": item["ordem"], "tipo": tipo,
                "texto_planilha": item["texto_planilha"], "busca": info["busca"],
                "temporada": info["temporada"] or "", "observacao": info["observacao"],
                "nota": f"{item['nota']:g}".replace(".", ","), "status": status,
                "tmdb_id": r["id"] if r else "", "tmdb_tipo": media,
                "titulo_tmdb": (r or {}).get("title") or (r or {}).get("name") or "",
                "ano_tmdb": data[:4],
                "link": f"https://www.themoviedb.org/{media}/{r['id']}" if r else "",
                "arquivo_existente": arquivo, "nota_atual": nota_atual,
            })
            extra = f"  (nota {nota_atual} -> {saida[-1]['nota']})" if status == "ATUALIZAR" else ""
            print(f"[{n:3}/{len(linhas)}] {status:15} {item['texto_planilha']}  ->  "
                  f"{saida[-1]['titulo_tmdb']}{extra}")
    escrever_csv(saida)


def escrever_csv(saida: list[dict]) -> None:
    with open(CSV_PADRAO, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS_CSV, delimiter=";")
        w.writeheader()
        w.writerows(saida)
    contagem = {s: sum(1 for x in saida if x["status"] == s)
                for s in ("OK", "VERIFICAR", "NAO_ENCONTRADO", "SEM_NOTA", "ATUALIZAR", "JA_EXISTE")}
    print(f"\nGerado {CSV_PADRAO.name}: {contagem}")
    print("Revise no Excel e depois rode a etapa 'gravar'.")


# ---------- Etapa 2: gravar ----------

def caminho_livre(pasta: Path, base: str) -> Path:
    caminho, n = pasta / f"{base}.yaml", 2
    while caminho.exists():
        caminho, n = pasta / f"{base}-{n}.yaml", n + 1
    return caminho


def gravar(arquivo_csv: str) -> None:
    with open(arquivo_csv, encoding="utf-8-sig", newline="") as f:
        linhas = list(csv.DictReader(f, delimiter=";"))
    gravados = pulados = atualizados = 0
    for item in linhas:
        nota_txt = (item.get("nota") or "").strip().replace(",", ".")
        if not nota_txt or item.get("status") == "JA_EXISTE":
            pulados += 1
            continue
        if item.get("status") == "ATUALIZAR" and item.get("arquivo_existente"):
            caminho = REPO_DIR / item["arquivo_existente"]
            dados = yaml.safe_load(caminho.read_text(encoding="utf-8"))
            nova = float(nota_txt)
            dados["nota"] = int(nova) if nova.is_integer() else nova
            caminho.write_text(yaml.safe_dump(dados, allow_unicode=True, sort_keys=False), encoding="utf-8")
            atualizados += 1
            print(f"↻ {item['arquivo_existente']}: nota {item.get('nota_atual')} -> {item['nota']}")
            continue
        nota = float(nota_txt)
        nota = int(nota) if nota.is_integer() else nota
        temporada = int(item["temporada"]) if (item.get("temporada") or "").strip() else None
        tmdb_id = (item.get("tmdb_id") or "").strip()
        media = (item.get("tmdb_tipo") or "").strip()
        if temporada is None and item["tipo"] != "filme" and media != "movie":
            temporada = 1  # sem temporada indicada: T1

        titulo, original, ano, capa = item["texto_planilha"].title(), None, None, None
        if tmdb_id and media in ("movie", "tv"):
            d = tmdb(f"/{media}/{tmdb_id}")
            if d:
                titulo = d.get("title") or d.get("name") or titulo
                original = d.get("original_title") or d.get("original_name")
                data = d.get("release_date") or d.get("first_air_date") or ""
                ano = int(data[:4]) if data[:4].isdigit() else None
                poster = d.get("poster_path")
                if media == "tv" and temporada:  # capa da temporada, se existir
                    s = tmdb(f"/tv/{tmdb_id}/season/{temporada}")
                    if s.get("poster_path"):
                        poster = s["poster_path"]
                    data_s = s.get("air_date") or ""
                    ano = int(data_s[:4]) if data_s[:4].isdigit() else ano
                capa = f"{TMDB_IMG}{poster}" if poster else None
        else:
            media, tmdb_id = None, None

        review = {
            "titulo": titulo, "titulo_original": original, "tipo": item["tipo"], "ano": ano,
            "temporada": temporada, "nota": nota,
            "assistido_em": f"{item['ano_planilha']}-01-01",
            "comentario": item.get("observacao") or None, "capa": capa,
            "tmdb_id": int(tmdb_id) if tmdb_id else None, "tmdb_tipo": media,
            "ordem": int(item["ordem"]),
            "temas": buscar_temas(tmdb, int(tmdb_id), media)[0] if tmdb_id and media else None,
        }
        pasta = REPO_DIR / "assistidos" / item["ano_planilha"]
        pasta.mkdir(parents=True, exist_ok=True)
        base = slug(titulo) + (f"-t{temporada}" if temporada else "")
        destino = caminho_livre(pasta, base)
        destino.write_text(yaml.safe_dump(review, allow_unicode=True, sort_keys=False), encoding="utf-8")
        gravados += 1
        print(f"✓ {destino.relative_to(REPO_DIR)}")
    print(f"\n{gravados} novo(s), {atualizados} nota(s) atualizada(s), "
          f"{pulados} pulado(s) (sem nota ou já iguais).")
    print("Confira com: python scripts/validar.py   e depois faça commit + push.")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 2 else ""
    if cmd not in ("preparar", "gravar", "preparar-nr"):
        print(__doc__)
        sys.exit(1)
    if not TMDB_TOKEN:
        sys.exit("TMDB_TOKEN não encontrado. Rode pelo docker compose (ele lê o .env).")
    if cmd == "preparar":
        preparar(sys.argv[2])
    elif cmd == "gravar":
        gravar(sys.argv[2])
    else:
        preparar_nr(sys.argv[2], sys.argv[3:] or abas_nr(sys.argv[2]))
