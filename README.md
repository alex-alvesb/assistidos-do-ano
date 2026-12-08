# Assistidos do ano

[![CI](https://github.com/alex-alvesb/assistidos-do-ano/actions/workflows/ci.yml/badge.svg)](https://github.com/alex-alvesb/assistidos-do-ano/actions/workflows/ci.yml)
[![Publicar site](https://github.com/alex-alvesb/assistidos-do-ano/actions/workflows/deploy.yml/badge.svg)](https://github.com/alex-alvesb/assistidos-do-ano/actions/workflows/deploy.yml)

Diário dos filmes, séries, animes e animações que eu assisto, com nota, capa e temas.
Cada registro é um arquivo YAML versionado no Git; um pipeline do GitHub Actions valida os dados,
gera um site estático e publica no GitHub Pages. O site também recomenda o que assistir
e guarda uma lista do que eu quero ver.

**Site:** https://alex-alvesb.github.io/assistidos-do-ano/

<p>
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/python/python-original.svg" height="36" alt="Python">
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/flask/flask-original.svg" height="36" alt="Flask">
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/docker/docker-original.svg" height="36" alt="Docker">
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/githubactions/githubactions-original.svg" height="36" alt="GitHub Actions">
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/yaml/yaml-original.svg" height="36" alt="YAML">
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/javascript/javascript-original.svg" height="36" alt="JavaScript">
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/linux/linux-original.svg" height="36" alt="Linux (WSL)">
</p>

## Telas

| Site (página do ano / Geral) | Tela de cadastro |
|---|---|
| ![Site](docs/site.jpg) | ![Cadastro](docs/cadastro.jpg) |

**O que devo assistir?** — recomendações por tipo, tema e época, com notas do IMDb, Rotten Tomatoes e MyAnimeList:

![Recomendação](docs/recomendar.jpg)

## Como funciona

```mermaid
flowchart LR
    subgraph Local["Notebook (WSL + Docker)"]
        A["Tela de cadastro<br/>Flask :8080"] -->|busca capa e temas| T[(TMDB API)]
        A -->|grava| Y["assistidos/ano/titulo.yaml"]
    end
    Y -->|git commit + push| G[GitHub]
    G --> CI["CI<br/>ruff · schema · docker build"]
    G --> D["Publicar site<br/>valida → gera → publica"]
    M[(API do MyAnimeList)] -->|toda segunda| D
    D --> P[GitHub Pages]
    P --> R["O que assistir?<br/>roda no navegador"]
    R --> X[(TMDB · AniList · MDBList · OMDb)]
    R -->|"+ lista (API do GitHub)"| G
```

1. **Cadastro** — uma tela em Flask, rodando em Docker no WSL, busca o título no TMDB, mostra a capa,
   preenche os temas (gêneros + palavras-chave traduzidas) e grava um YAML. Ao salvar, faz commit e push
   com um token de acesso restrito a este repositório.
2. **CI** (`ci.yml`) — lint com ruff, validação de todos os YAMLs contra o `schema.json` e build da imagem Docker.
3. **Deploy** (`deploy.yml`) — valida os dados, baixa as notas do MyAnimeList (com cache semanal),
   gera o site com Jinja2 e publica no GitHub Pages. Roda a cada push e toda segunda-feira.
4. **Recomendação** — página estática que consulta as APIs direto do navegador. As chaves de API ficam
   só no navegador de quem usa (`localStorage`), nunca no repositório.
5. **Quero ver** — lista de obras para assistir depois (`lista/*.yaml`). Entra pela aba Lista do cadastro
   ou pelo botão **+ lista** das recomendações, que grava o arquivo pela API do GitHub. As notas
   (IMDb, Rotten Tomatoes, MyAnimeList) são buscadas no deploy. Quando a obra é cadastrada como
   assistida, ela sai da lista no mesmo commit.

## Estrutura

| Caminho | O que faz |
|---|---|
| `app/` | Tela de cadastro (Flask) e lista de registros com opção de apagar. `temas.py` traduz gêneros e palavras-chave do TMDB. |
| `assistidos/<ano>/` | Os dados: um YAML por título assistido. |
| `lista/` | A lista "Quero ver": um YAML por obra (`schema_lista.json`). |
| `schema.json` | Regras dos dados (tipo válido, nota de 0 a 10, temporada, temas...). |
| `gerador/` | Gera o site estático: uma página por ano, a página Geral e a de recomendação. |
| `scripts/validar.py` | Confere os YAMLs contra o schema; quebra o pipeline se algo estiver errado. |
| `scripts/notas_mal.py` | Baixa as notas do MyAnimeList para o site (roda no GitHub Actions). |
| `scripts/notas_lista.py` | Busca as notas das obras da lista no MDBList, com cache de 7 dias. |
| `scripts/temas.py` | Preenche ou refaz os temas de todos os registros. |
| `scripts/corrigir_tmdb.py` | Corrige um registro que ficou com o título ou a capa errada. |
| `scripts/adicionar_filmes.py` | Adiciona vários filmes de uma vez a partir de uma lista (CSV). |
| `scripts/importar_planilha.py` | Importa notas de planilhas do Excel (usado na migração inicial). |
| `.github/workflows/` | `ci.yml` (qualidade) e `deploy.yml` (publicação). |

## Formato de um registro

```yaml
titulo: Akira
titulo_original: AKIRA
tipo: anime            # filme | serie | anime | animacao
ano: 1988              # ano de lançamento
temporada: null        # filmes: null; séries, animes e animações: 1 se não informar
nota: 9.25             # 0 a 10, de 0,25 em 0,25
assistido_em: '2026-01-01'   # só o ano importa
comentario: Neo-Tóquio continua absurda.
capa: https://image.tmdb.org/t/p/w500/....jpg
tmdb_id: 149
tmdb_tipo: movie
temas: [Ação, Ficção científica, Cyberpunk, Distopia, Motocicleta]
```

## Rodando localmente

Pré-requisitos: Docker (no WSL ou Linux) e uma chave da API do TMDB.

```bash
git clone https://github.com/alex-alvesb/assistidos-do-ano.git
cd assistidos-do-ano
cp .env.example .env        # preencha TMDB_TOKEN, GITHUB_TOKEN etc.
docker compose up -d --build
# abra http://localhost:8080
```

Para gerar o site sem Docker:

```bash
pip install -r requirements.txt
python scripts/validar.py
python gerador/build.py     # o site fica em _site/
```

## Segredos

| Onde | O quê |
|---|---|
| `.env` (fora do Git) | `TMDB_TOKEN` e `GITHUB_TOKEN` (fine-grained, só *Contents: read and write* neste repositório) |
| Secrets do GitHub Actions | `MAL_CLIENT_ID` (notas do MyAnimeList) e `MDBLIST_KEY` (notas da lista "Quero ver") |
| Navegador (`localStorage`) | Chaves do TMDB, MDBList e OMDb da recomendação e o token do GitHub do botão "+ lista" |

## Créditos

Dados e capas: [TMDB](https://www.themoviedb.org/) (este produto usa a API do TMDB, mas não é endossado nem certificado pelo TMDB) e [AniList](https://anilist.co/).
Notas: [MDBList](https://mdblist.com/), [OMDb](https://www.omdbapi.com/) e [MyAnimeList](https://myanimelist.net/).
