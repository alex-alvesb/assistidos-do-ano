# Assistidos do ano

Diário dos filmes, séries, animes e animações que eu assisto, com nota de 0 a 10 e capa.
Cada registro é um arquivo YAML versionado no Git. Um pipeline do GitHub Actions valida os dados, gera um site estático e publica no GitHub Pages.

**Site:** https://alex-alvesb.github.io/assistidos-do-ano/

<p>
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/python/python-original.svg" height="36" alt="Python">
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/flask/flask-original.svg" height="36" alt="Flask">
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/docker/docker-original.svg" height="36" alt="Docker">
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/githubactions/githubactions-original.svg" height="36" alt="GitHub Actions">
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/yaml/yaml-original.svg" height="36" alt="YAML">
</p>

## Como funciona

```
[ Tela de cadastro ]  →  assistidos/2026/akira.yaml  →  git commit + push
   (Docker, :8080)                                             │
   busca capa no TMDB                                          ▼
                                     GitHub Actions: valida schema → gera site → GitHub Pages
```

| Parte | O que faz |
|---|---|
| `app/` | Tela de cadastro em Flask. Busca o título no TMDB, mostra a capa, salva o YAML e faz commit/push. |
| `assistidos/` | Os dados: um arquivo YAML por registro, separado por ano. |
| `schema.json` | Regras dos dados (nota de 0 a 10, tipo válido, data no formato certo). |
| `scripts/validar.py` | Confere todos os YAMLs contra o schema; quebra o pipeline se algo estiver errado. |
| `gerador/` | Gera o site estático em `_site/` (uma página por ano). |
| `.github/workflows/deploy.yml` | Valida → gera → publica no GitHub Pages a cada push em `assistidos/`. |
| `.github/workflows/ci.yml` | Lint (ruff), validação e build da imagem Docker do app. |

## Formato de um registro

```yaml
titulo: Akira
titulo_original: AKIRA
tipo: anime            # filme | serie | anime | animacao
ano: 1988
temporada: null        # número da temporada para séries/animes
nota: 9                # 0 a 10
assistido_em: '2026-12-02'
comentario: Neo-Tóquio continua absurda.
capa: https://image.tmdb.org/t/p/w500/....jpg
tmdb_id: 149
tmdb_tipo: movie
```

## Rodando a tela de cadastro

Pré-requisitos: Docker, uma chave do TMDB e um fine-grained token do GitHub com permissão *Contents: Read and write* só neste repositório.

```bash
git clone https://github.com/alex-alvesb/assistidos-do-ano.git
cd assistidos-do-ano
cp .env.example .env        # preencha TMDB_TOKEN, GITHUB_TOKEN etc.
docker compose up -d --build
```

Abra http://localhost:8080, busque o título, escolha a nota e clique em **Salvar & publicar**. Em cerca de 1 minuto o site é atualizado.

Para parar: `docker compose down`.

### Gerar o site localmente (opcional)

```bash
pip install -r requirements.txt
python scripts/validar.py
python gerador/build.py     # abre _site/index.html no navegador
```

## Créditos

Capas e dados: [TMDB](https://www.themoviedb.org/). Este produto usa a API do TMDB, mas não é endossado nem certificado pelo TMDB.
