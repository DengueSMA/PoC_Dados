# POC-dados

PoC de dados do TCC de simulação multiagente da dengue. É a pesquisa documental do trabalho: investiga as bases
abertas de casos, clima e população, compara as fontes e registra cada achado.

**Comece por [`docs/PERCURSO.md`](docs/PERCURSO.md):** o caminho percorrido, em ordem, a decisão atual sobre as
bases, os artefatos superados e a lista do que falta para fechar a PoC.

**Análises documentais por etapa de Gil (2022):** [`metodo-documental/`](metodo-documental/README.md), com uma ficha
por análise (A01–A12) e o status de cada uma. **Linha do tempo com commits, dependências e pontos de falha entre
sistemas:** [`docs/REGISTRO_CRONOLOGICO.md`](docs/REGISTRO_CRONOLOGICO.md).

Decisão atual: **Mosqlimate (base do IMDC) para casos e clima, desde 2020; IBGE (Censo 2022) para população,
setores e deslocamento; SINAN e InfoDengue só para conferência.**

| Etapa | Documento |
|---|---|
| Investigações exploratórias (InfoDengue, SINAN, geo, mobilidade) | fichas A01–A04 e A12 em [`metodo-documental/2-fontes-localizacao/`](metodo-documental/2-fontes-localizacao) |
| Auditoria de Moreira et al. e comparação de fontes (05/10) | [`docs/RELATORIO.md`](docs/RELATORIO.md) |
| Auditoria da base do sprint do IMDC (02/11) | [`docs/SPRINT_AUDITORIA.md`](docs/SPRINT_AUDITORIA.md) |
| Revalidação às cegas (02–04/11) | [`revalidacao/RELATORIO_REVALIDACAO.md`](revalidacao/RELATORIO_REVALIDACAO.md) |

Os documentos abaixo descrevem a investigação de 05/10, que recomendava a extração própria do SINAN; a decisão
mudou depois (ver `docs/PERCURSO.md`).

- **Relatório:** [`docs/RELATORIO.md`](docs/RELATORIO.md)
- **Dicionário do conjunto final (05/10):** [`docs/DICIONARIO_DADOS.md`](docs/DICIONARIO_DADOS.md)
- **Perguntas em aberto (05/10):** [`docs/PERGUNTAS_EM_ABERTO.md`](docs/PERGUNTAS_EM_ABERTO.md)

## Como reproduzir

Requisitos: Python 3.11, cerca de 2 GB livres em disco (mais vários GB temporários para o SINAN 2024)
e, opcionalmente, R ≥ 4.4 para a checagem com microdatasus.

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt   # Linux/macOS: .venv/bin/python
cd scripts
python 01_moreira_download.py        # Zenodo v1 e v2 + checksum
python 02_moreira_audit.py           # esquema, qualidade, v1 x v2, R1 x R21
python 03_infodengue.py              # API InfoDengue (4 municípios, 2010-2026)
SINAN_TMP=D:/tmp python 04_sinan_ftp.py   # SINAN do FTP do DATASUS, 2014-2025 (args: anos)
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
```

`SINAN_TMP` é opcional: aponta para um disco com espaço para o `.dbf` descomprimido (2024 tem
6,5 milhões de registros). Sem ela, o arquivo temporário fica em `data/raw/sinan_ftp/`.

## Estrutura

| Pasta | Conteúdo | No git? |
|---|---|---|
| `scripts/` | pipeline Python (`01`–`13`) e R (`r/`) | sim |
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
