# PoC_Dados

PoC de dados do TCC **Sistemas Multiagentes e Dengue: Uma Simulação *in silico* Orientada a Dados Abertos**, da organização
[DengueSMA](https://github.com/DengueSMA). É a pesquisa documental do trabalho: investiga as bases abertas de casos,
clima e população, compara as fontes e registra cada achado.

| Repositório | Conteúdo |
|---|---|
| [TCC1](https://github.com/DengueSMA/TCC1) | Texto do TCC em LaTeX |
| **PoC_Dados** | Seleção e tratamento dos dados abertos (este) |
| [PoC_Agentes](https://github.com/DengueSMA/PoC_Agentes) | Autômato celular SIR com agentes JADE e teste de carga |
| [DOC_DengueSMA](https://github.com/DengueSMA/DOC_DengueSMA) | Estudo dos modelos e documentação do projeto |

**Decisão atual (29/11/2026, ficha [A13](metodo-documental/4-selecao-organizacao/A13_2026-11-29_cascavel-sinan-clima-populacao/README.md)):**
- **Município:** Cascavel (PR).
- **Casos:** SINAN público, casos prováveis por residência, de 2014 a 2026. A base do IMDC fica só para conferência,
  a partir de 2020.
- **Clima:** API da Mosqlimate, série diária de 2014 a outubro de 2026.
- **População e deslocamento:** IBGE, população por ano e deslocamento para o trabalho do Censo 2022.

O resumo da decisão está em
[`metodo-documental/4-selecao-organizacao/decisao-atual.md`](metodo-documental/4-selecao-organizacao/decisao-atual.md).
O caminho até ela, em ordem, está em [`docs/PERCURSO.md`](docs/PERCURSO.md), atualizado em 03/12/2026.

Nos documentos, "sprint" é a base do IMDC (*Infodengue-Mosqlimate Dengue Challenge*), publicada para o sprint de
2024.

**Análises documentais por etapa de Gil (2022):** [`metodo-documental/`](metodo-documental/README.md), com uma ficha
por análise (A01–A14) e o status de cada uma. **Linha do tempo com commits, dependências e pontos de falha entre
sistemas:** [`docs/REGISTRO_CRONOLOGICO.md`](docs/REGISTRO_CRONOLOGICO.md).

| Etapa | Documento |
|---|---|
| Investigações exploratórias (InfoDengue, SINAN, geo, mobilidade) | fichas A01–A04 e A12 em [`metodo-documental/2-fontes-localizacao/`](metodo-documental/2-fontes-localizacao) |
| Auditoria de Moreira et al. e comparação de fontes (05/10) | [`docs/RELATORIO.md`](docs/RELATORIO.md) |
| Auditoria da base do sprint do IMDC (02/11) | [`docs/SPRINT_AUDITORIA.md`](docs/SPRINT_AUDITORIA.md) |
| Revalidação (02–04/11; P1–P11 às cegas) | [`revalidacao/RELATORIO_REVALIDACAO.md`](revalidacao/RELATORIO_REVALIDACAO.md) |
| Seleção de Cascavel: SINAN desde 2014, clima e população (29/11) | fichas A13 e A14 em [`metodo-documental/4-selecao-organizacao/`](metodo-documental/4-selecao-organizacao); dados em [`outputs/cascavel/`](outputs/cascavel) |

Os documentos abaixo descrevem a investigação de 05/10, que recomendava a extração própria do SINAN; a decisão
mudou depois (ver `docs/PERCURSO.md`).

- **Relatório:** [`docs/RELATORIO.md`](docs/RELATORIO.md)
- **Dicionário do conjunto final (05/10):** [`docs/DICIONARIO_DADOS.md`](docs/DICIONARIO_DADOS.md)
- **Perguntas em aberto (05/10):** [`docs/PERGUNTAS_EM_ABERTO.md`](docs/PERGUNTAS_EM_ABERTO.md)

## Como reproduzir

Requisitos de disco: cerca de 2 GB livres (mais vários GB temporários para o SINAN 2024, que tem
6,5 milhões de registros). A PoC completa baixa vários GB de fontes públicas.

### Com Docker (recomendado; Windows, Linux e macOS)

Precisa só do Docker (Docker Desktop no Windows e no macOS; Docker Engine + Compose v2 no Linux).
Os comandos são os mesmos em PowerShell, cmd, bash e zsh. Rode-os na raiz do repositório.

```bash
mkdir data                                   # pasta dos dados no host (fora do git)
docker compose build                         # imagem Python 3.11.9 com versões fixadas
docker compose run --rm poc                  # teste rápido do ambiente (docker/smoke_test.py)
docker compose run --rm poc python scripts/03_infodengue.py      # qualquer script do pipeline
docker compose run --rm poc python revalidacao/r02_integridade.py

# Opcional: R 4.6.1 + microdatasus 3.0.0 (conferência da extração do SINAN)
docker compose --profile r build r
docker compose --profile r run --rm r                                         # teste rápido do R
docker compose --profile r run --rm r Rscript scripts/r/06_sinan_microdatasus.R 2015 354990
```

- **Dados fora da imagem.** Quatro pastas do host são montadas no contêiner, e o que os scripts gravam nelas continua no host:
  - `data/`: brutos, processados, temporários e cache do PySUS;
  - `outputs/`;
  - `revalidacao/saidas/`;
  - `docs/figuras/`.
- **Configuração** (copie `.env.example` para `.env`):
  - `DATA_DIR_HOST` aponta os dados para outra pasta ou disco, por exemplo `D:/poc-dados-data` no Windows.
  - `UID`/`GID` fazem o contêiner rodar com o seu usuário no Linux (veja com `id -u` e `id -g`).
- **Código.** Ele fica dentro da imagem. Depois de editar um script, rode `docker compose build` de novo.
- **Versões.** `requirements.txt` fixa as bibliotecas usadas diretamente. `docker/requirements.lock.txt` fixa todas,
  inclusive as transitivas do PySUS. Para atualizar o lock, instale os dois `requirements.txt` num contêiner
  `python:3.11.9-slim-bookworm` limpo e grave o `pip freeze` (`docs/REGISTRO_CRONOLOGICO.md` §5).

### Sem Docker (ambiente local)

Python 3.11 (o Windows original usava 3.11.9; no Ubuntu, o 3.12.3 também funcionou) e, opcionalmente, R 4.6.1
com o microdatasus 3.0.0.

```bash
python -m venv .venv
# Windows:      .venv\Scripts\python -m pip install -r requirements.txt
# Linux/macOS:  .venv/bin/python -m pip install -r requirements.txt
cd scripts
python 01_moreira_download.py        # Zenodo v1 e v2 + checksum
python 02_moreira_audit.py           # esquema, qualidade, v1 x v2, R1 x R21
python 03_infodengue.py              # API InfoDengue (4 municípios, 2010-2026)
python 04_sinan_ftp.py               # SINAN do FTP do DATASUS, 2014-2025 (args: anos)
python 05_sinan_pysus.py 2015 354990 # mesma extração via PySUS
Rscript r/install.R r-lib            # opcional: instala microdatasus numa biblioteca local
Rscript r/06_sinan_microdatasus.R 2015 354990 r-lib
python 07_comparacao.py              # validação cruzada + checagem das ferramentas
python 08_tabnet.py                  # TabNet (casos prováveis SJC) x extração própria
python 09_ibge_censo2022.py          # população e malhas por setor/bairro (Censo 2022)
python 10_recife_bairros.py          # Recife por bairro (lê só colunas de agregação)
python 11_municipios_candidatos.py   # comparação dos municípios
python 12_figuras.py                 # figuras do relatório
python 13_conjunto_final.py          # protótipo do conjunto final (outputs/final/)
python 14_sinan_nacional.py          # contagem nacional do SINAN por município de residência e SE
python 15_infodengue_grandes.py      # universo da triagem (>= 100 mil hab.)
python 16_triagem.py                 # triagem nacional, critérios C1-C4
python 17_c5_portais.py              # C5: casos abaixo do município em portais municipais
python 18_brasilia.py                # Brasília: indicadores da seção 5 do relatório
python 20_sprint_download.py         # base do IMDC (sprint 2024), com conferência do MD5
python 21_sprint_teste_casos.py      # teste eliminatório da coluna de casos
python 22_sprint_auditoria.py        # auditoria da base do IMDC
python 23_clima_inmet.py             # temperatura das estações do INMET
python 24_sinan_digitacao.py         # prováveis por SE de sintomas e de digitação
python 25_sprint_validacao.py        # validação cruzada da base do IMDC
python 26_sprint_candidatos.py       # comparação dos candidatos em 2023 e 2024
python 27_sprint_conjunto_final.py   # conjunto final da base do IMDC (superado)
python 28_tabnet_goiania.py          # TabNet de Goiânia, 2022-2024
# Cascavel (29/11/2026), na raiz do repositório:
python scripts/29_clima_mosqlimate_cascavel.py   # clima diário e semanal (precisa de MOSQLIMATE_KEY ou .env)
python scripts/30_populacao_ibge_cascavel.py     # população por ano (IBGE)
python scripts/31_temporadas_cascavel.py         # casos prováveis por temporada e por semana
python scripts/32_deslocamento_sidra_cascavel.py # deslocamento para o trabalho (Censo 2022, SIDRA)
```

A chave da API da Mosqlimate vai na variável `MOSQLIMATE_KEY` ou numa linha `MOSQLIMATE_KEY=...` do `.env`, que
não é versionado. A chave nunca é gravada nas saídas.

**Variáveis de ambiente.** Todas são opcionais; sem elas, valem os padrões relativos à raiz do repositório. Elas
são lidas por `scripts/common.py` e `revalidacao/caminhos.py`.

| Variável | Padrão | Para quê |
|---|---|---|
| `DATA_DIR` | `data/` | brutos e processados. No Windows original: `D:/poc-dados-data`. |
| `OUTPUT_DIR` | `outputs/` | saídas agregadas |
| `SINAN_TMP` | `data/raw/sinan_ftp/` | `.dbf` temporário do SINAN (vários GB); aponte para um disco com espaço |
| `SPRINT_DIR` | `data/raw/sprint/` | base do sprint do IMDC (scripts `20`–`27`) |
| `TMP_DIR`, `REVAL_DIR` | `data/tmp/`, `data/revalidacao/` | temporários e brutos da revalidação |
| `PESQUISA_DIR` | `data/pesquisa/objetivos/` | PDFs de referência usados por `revalidacao/r08_figuras.py` |
| `PYSUS_CACHEPATH` | `~/pysus` (no Docker: `data/cache/pysus`) | cache do PySUS |

Como definir uma variável:
- PowerShell: `$env:SINAN_TMP="E:/tmp"`
- cmd: `set SINAN_TMP=E:/tmp`
- bash/zsh: `export SINAN_TMP=/mnt/tmp`

**Exceção:** os scripts do agente às cegas em `revalidacao/cego/` mantêm os caminhos do Windows em que rodaram e
estão documentados como registro histórico (`docs/REGISTRO_CRONOLOGICO.md` §3.3).

## Estrutura

| Pasta | Conteúdo | No git? |
|---|---|---|
| `scripts/` | pipeline Python (`01`–`32`) e R (`r/`) | sim |
| `revalidacao/` | revalidação (`r01`–`r15`, `cego/`, `saidas/`) | sim |
| `metodo-documental/` | fichas das análises A01–A14 por etapa de Gil (2022) | sim |
| `docker/`, `Dockerfile`, `docker-compose.yml` | ambiente reprodutível e testes rápidos | sim |
| `outputs/` | resultados pequenos e agregados (CSV/JSON/GPKG) que sustentam o relatório | sim, exceto registros individuais |
| `docs/` | relatório, dicionário, perguntas, figuras | sim |
| `data/raw/` | downloads brutos + `manifest.jsonl` (URL, md5, data) | não |
| `data/processed/` | extrações filtradas (SINAN dos municípios, IBGE recortado etc.) | não |

## Dados e privacidade

- Só dados públicos.
- O microdado do SINAN é anonimizado na origem; mesmo assim, só agregados são versionados.
- Os CSVs do portal do Recife contêm endereço e data de nascimento. O script `10` lê apenas as
  colunas de agregação e não grava o arquivo bruto.
- O CNEFE (endereços com coordenadas) não é usado.

## Licença

O código (scripts Python e R, Docker e testes) está sob a [GNU General Public License, versão 3](LICENSE). Os dados
vêm de fontes públicas (DATASUS/SINAN, IBGE, Mosqlimate, InfoDengue e outras citadas nas fichas) e seguem os termos
de cada fonte.
