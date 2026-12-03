# Registro cronológico da PoC de dados

Auditoria feita em 24–25/11/2026, na branch de trabalho `registro-docker` (worktree
`~/github/POC-dados/.claude/worktrees/registro-docker`, criada a partir de `origin/revalidacao` @ `36d7fa3`).

## Como ler

**Origem de cada afirmação.** Cada uma traz a sua: commit, arquivo ou linha.

**Horários.** Os commits aparecem em horário de Brasília (−03:00). As datas vêm do histórico remoto, lido com
`gh api repos/Dengue-SMA/POC-dados/commits`.

**"mtime".** Quando não há commit, a data é a de modificação do arquivo na cópia solta. As cópias vieram de ZIPs
extraídos em 22 e 24/11/2026: as pastas têm data da extração, mas os arquivos mantêm as datas originais.
[INFERIDO: as datas preservadas são as do Windows de origem; isso é coerente com os commits, porque os arquivos
de `poc-dados-investigacao` têm a mesma hora dos commits correspondentes, como 18:18 contra o `e0c0625` das 18:19.]

**`[INFERIDO]`.** Marca o que é dedução e não está escrito em nenhuma fonte.

**Status:**
- `mantido`: vale e é usado;
- `mantido para conferência`;
- `substituído por X`;
- `superado`: artefato anterior à decisão atual;
- `descartado`.

**Fichas.** As análises A01–A12 estão detalhadas em [`../metodo-documental/`](../metodo-documental/README.md).

---

## 1. Mapa de repositórios, worktrees e branches

### 1.1 O repositório git

- **Remoto:** `github.com:Dengue-SMA/POC-dados`.
- **Histórico:** 11 commits e nenhum pull request (`gh api .../pulls?state=all` devolveu uma lista vazia).
- **Branches remotas** (`git ls-remote origin`, 24/11/2026):

| Branch | Commit da ponta | Data (−03) | Conteúdo |
|---|---|---|---|
| `main` | `b7a1f785527089a3b430e59e4b143c4ca376e657` | 07/09/2026 13:36 | só o *Initial commit* (README com `# POC-dados`) |
| `worktree-poc-dados-investigacao` | `e0c06257b39f81502d191a760bbad0e444c48350` | 02/11/2026 18:19 | investigações de 05/10, 06/10 e 02/11 |
| `revalidacao` | `36d7fa3922f1901f155a4f4ab8bc23f1837a7a85` | 04/11/2026 20:01 | a anterior + revalidação (5 commits) |
| `registro-docker` (**só local**, sem push) | a partir de `36d7fa3` | 25/11/2026 | esta organização |

**Clones locais encontrados:**

| Caminho | Situação |
|---|---|
| `~/Downloads/Dengue-SMA/POC-dados` | Clone vindo do Windows, **desatualizado**: o ponteiro local está em `a083c27` e a branch `revalidacao` não existe. Os worktrees registrados apontam para `C:/Users/raque/git/Dengue-SMA/POC-dados/...`: `.claude/worktrees/poc-dados-investigacao` (bloqueado) e `geo`, `infodengue`, `sinan` (*prunable*). As branches locais `poc-dados/geo`, `poc-dados/infodengue` e `poc-dados/sinan` apontam para `b7a1f78` e **nunca receberam commit**. |
| `~/github/POC-dados` | Clone novo, de 24/11/2026. É a base deste registro. |

### 1.2 As cópias soltas (sem `.git`) que a autora indicou

As cópias foram comparadas arquivo a arquivo por hash de blob (`git hash-object`) com a árvore remota de `36d7fa3`,
ignorando a diferença de quebra de linha (CRLF do checkout Windows).

| Pasta | Corresponde a | O que tem a mais | Papel |
|---|---|---|---|
| `~/Downloads/POC-dados/POC-dados` | `main` (`README.md` de 07/09) + o conteúdo **não versionado** dos worktrees Windows `geo/`, `infodengue/`, `sinan/` (07–08/09) e `mobilidade/` (16/11; branch `poc-dados/mobilidade`, que não aparece no clone de Downloads) | `RESULTADOS-*.md` e `raw/` (cerca de 416 MB: geo 204 MB, infodengue 173 MB, mobilidade 24 MB, sinan 15 MB); `.idea/` | investigações exploratórias (A01–A04, A12) |
| `~/Downloads/POC-dados/POC-dados-worktrees/poc-dados-investigacao` | **`revalidacao` @ `36d7fa3`, idêntica** (236/236 arquivos, só CRLF diferente) | `data/` não versionado (20 MB: `raw/manifest.jsonl` e `processed/`); 3 CSVs de registros individuais em `outputs/sinan/` (ignorados pelo `.gitignore`); `docs/respostas.md` (3 bytes, `1. `, de 06/10 13:48; sem uso [INFERIDO: rascunho abandonado]) | estado de 04/11 com os dados processados |
| `~/Downloads/POC-dados/POC-dados-worktrees/organizacao` | `revalidacao` @ `36d7fa3` | `docs/PERCURSO.md`, `exploratorio/` (cópia byte a byte dos 4 `RESULTADOS-*.md` e dos scripts exploratórios) e `README.md` reescrito; todos os arquivos com mtime de 16/11/2026 16:47–16:54. **Nunca recebeu commit.** | **versão mais recente** (decisão de 16/11) |

### 1.3 O que é versão final e o que é experimento

**Versão final:** a organização de 16/11. Ela foi importada para o git no commit 1 da `registro-docker` e
reorganizada por etapa de Gil (2022) em `metodo-documental/`. A decisão em vigor é: Mosqlimate/IMDC desde 2020 para
casos e clima, IBGE Censo 2022 para população e deslocamento, e SINAN e InfoDengue só para conferência
([`decisao-atual.md`](../metodo-documental/4-selecao-organizacao/decisao-atual.md)).

**O conjunto final que corresponde a essa decisão ainda não existe** (`PERCURSO.md` §6).

**Experimentos descartados:**

| Experimento | Ficha | Motivo (fonte) |
|---|---|---|
| **geobr** para malhas | A03 | `simplified=False` estourou a memória. A partir de 05/10 as malhas vêm direto do FTP do IBGE. O motivo da troca não está escrito [INFERIDO]. |
| **Data Commons** (datacommons.org e Brazil Data Commons) | A04, A07 | A instância padrão exige chave. A brasileira tem 1.334 variáveis para SJC e nenhuma de dengue (`RELATORIO.md` §3.1, §7). |
| `pysus.ftp.sinan("DENG", ano)` | A02, A06 | Devolve vazio na 2.11.2 e na 2.11.6. Foi trocado pela extração FTP + `pyreaddbc`. |
| Base dos Dados | A07 | Exige conta Google/GCP; não foi testada (`RELATORIO.md` §3.1). |
| Moreira et al. como fonte | A05 | A série R1 conta notificações com descartados (`RELATORIO.md` §0). |
| InfoDengue como fonte principal (casos e `tempmed`) | A01, A10 | Os casos incluem descartados, e a temperatura muda de nível, com erro de até 5,33 °C (A11 P9). |
| SINAN como série principal | A06, A10 | Decisão de 02/11, registrada em `PERCURSO.md`. |

---

## 2. Linha do tempo consolidada

| Data (−03) | Origem | Verificação feita | Fontes e ferramentas | Resultado obtido | Status atual | Ficha |
|---|---|---|---|---|---|---|
| 07/09/2026 13:36 | commit `b7a1f78` (`main`) | Criação do repositório | — | README vazio | mantido (base) | — |
| 07/09 23:26 – 08/09 01:10 (mtime; sem commit) | `RESULTADOS-infodengue.md` (branch local `poc-dados/infodengue`) | A API do InfoDengue como fonte; reprodução de Moreira R1; escala para SP + MG | API `alertcity`, API de localidades do IBGE, `requests` | 574 semanas × 29 colunas; SJC 572/574 (99,65%) e OP/Resende 574/574 contra Moreira; 1.498/1.498 municípios | substituído por A10/A11 (InfoDengue só referência) | A01 |
| 07/09 – 08/09 00:10 (mtime) | `RESULTADOS-sinan.md` (`poc-dados/sinan`) | Granularidade espacial, esquema e volume do SINAN | PySUS 2.11.2; Parquet do object storage | sem bairro, CEP ou endereço (107/121 colunas); `ftp.sinan` vazio; SJC 2014: 909 × 9.918 | substituído por A06 | A02 |
| 07/09 23:59 – 08/09 00:10 (mtime) | `RESULTADOS-geo.md` Parte A (`poc-dados/geo`) | Malhas de município e de setor | geobr 1.0.0, geopandas 1.1.2, shapely 2.1.0 | 645/853 municípios; setores de SJC: OOM em 209,98 s sem simplificação, 1.554 em 41,73 s com ela | substituído pelo IBGE direto (A08) [INFERIDO] | A03 |
| 08/09 00:10 (mtime) | `RESULTADOS-geo.md` Parte B | Data Commons acrescenta algo? | datacommons-client 2.1.6 | `DCAuthenticationError`; 0 linhas para `geoId/br3549904` | descartado | A04 |
| 05/10/2026 (texto); 30 downloads entre 05/10 22:52 e 23:30 (`manifest.jsonl`, 2026-10-06T01:52Z–02:30Z) | commit `357f8ed`, 05/10 23:42 | Auditoria de Moreira v1/v2 | Zenodo `17228633`/`18377700` com md5 | R1 = `casos` da API (0 diferenças em 574 × 3); SJC 2018: 6.022 × 192 | descartado como fonte | A05 |
| idem | `357f8ed` | SINAN do FTP × PySUS × microdatasus × TabNet | FTP DATASUS + pyreaddbc 2.0.4; PySUS 2.11.6; microdatasus 3.0.0 (R 4.6.1, Windows); TabNet | SJC/2015 idêntico (1.623.172 BR; 14.563 por residência); TabNet 100% em 13 anos (127.544); Pearson 0,9999 (SJC) | mantido para conferência | A06 |
| idem | `357f8ed` | Bases prontas (opção c) | Brazil Data Commons, Base dos Dados, datasets publicados | nenhuma resolve melhor | descartado | A07 |
| idem | `357f8ed` | IBGE Censo 2022, Recife por bairro, 4 candidatos, conjunto v1 | FTP IBGE (agregados de 20/05/2026), portal CKAN do Recife | setores para todos; só Recife tem caso por bairro (razão 0,95–1,05); recomendação SJC 2015 | IBGE mantido; conjunto v1 superado | A08 |
| 06/10/2026 10:52 | commit `a7ca806` | `RELATORIO.md` §0: as quatro opções e o veredito | — | opção (d) recomendada | substituído (decisão de 16/11) | A05–A07 |
| 06/10/2026 14:13 | commit `a083c27` | Triagem nacional (C1–C5) e Brasília | SINAN 2014–2025 (18.440.513 registros), InfoDengue, IBGE, portais | 319 → 295/283/266/219/**165**; Brasília em 8º | substituído; município em aberto | A09 |
| 02/11/2026 17:50 | commit `971d69f` | Download do sprint com MD5; teste da coluna `casos` | Zenodo `13328231` (MD5 `66ab6e5e…`) | `casos` = notificação até 2019 e = `casprov` em 2020–2023 | mantido (confirmado em A11 P1) | A10 |
| 02/11/2026 18:19 | commit `e0c0625` | Auditoria do sprint; ERA5 × INMET; temporada 2024; conjunto final do sprint | sprint, INMET (A001/A002/A301), API, SINAN (snapshot de 05/10); `manifest.jsonl`: 5 ZIPs do INMET e 3 arquivos do IBGE, entre 02/11 18:04 e 18:12 | ERA5 0,36–0,85 °C; fim na SE 23/2024; Goiânia recomendada | parcialmente substituído (P6/P9 🟡, S17 ❌; `PERCURSO.md` §5) | A10 |
| 02/11/2026 20:07 | commit `cb49501` | Revalidação (parte 1): integridade dos brutos, Censo, web, figuras | `r01`, `r02`, `r03`, `r05`, `r07`, `r08` | todos os arquivos que constam no manifesto batem em MD5 e tamanho; manifesto **incompleto** | mantido | A11 |
| 02/11/2026 21:52 | commits `9775d58` e `a463366` | Revalidação às cegas P1–P11 e demais itens | agente às cegas (`cego/`), `r09`–`r12`, microdatasus (`r10b`) | 45 itens: 28 ✅, 8 🟡, 1 ❌ (S17), 2 ❔, 6 ⏸ | mantido | A11 |
| 04/11/2026 19:52 | commit `30d680b` | Portal do Recife (descartados); SINAN por município de notificação | `r13`, `r14` | descartados ≈ `casos − casprov`; `casprov` ÷ SINAN por notificação = 1,00–1,04 | mantido | A11 |
| 04/11/2026 20:01 | commit `36d7fa3` | Documentação do SINAN, código do InfoDengue, CNES | `Docs_TAB_SINAN.zip`, GitHub AlertaDengue, CNES ST, `r15` | `ID_MUNICIP` = unidade notificadora; Recife com 38,8% (2019) e 43,0% (2023) de não residentes | mantido | A11 |
| 16/11/2026 12:44–12:58 (mtime; sem commit) | `RESULTADOS-mobilidade.md` (branch `poc-dados/mobilidade`) | Movimento pendular para `φ` e `d` | Censo 2022 (PDF + SIDRA 10329/10331), PDAD 2021, OD SJC | sem matriz origem-destino interna; em outro município: 5,9–10,8% | mantido, com pendências | A12 |
| 16/11/2026 16:47–16:54 (mtime; sem commit) | cópia `organizacao`: `docs/PERCURSO.md`, `README.md` | Organização e decisão atual | — | Mosqlimate desde 2020 + IBGE; lista do que falta | **vigente** | [decisão atual](../metodo-documental/4-selecao-organizacao/decisao-atual.md) |
| 14/11 (texto) – 18/11/2026 (mtime) | TCC1, cópia `introducao-referencial`, sem commit correspondente (`suporte-reformulado.tex`, `apendice-proposta-reformulado.tex`) | Versões das ferramentas "conferida[s] em 14 de novembro de 2026"; tabela "Situação na PoC" | — | **Incoerência:** o texto adota o Mosqlimate, mas a tabela diz "SINAN, conferido com a base do IMDC". A temperatura vai "até a SE 24 de 2024", e a base vai até a SE 23. | a corrigir no TCC (fora do escopo desta branch) | — |
| 24/11/2026 22:25 | TCC1, commit `c80c832` (`origin/main` do TCC1) | Versões no `suporte.tex` | — | Python 3.11.9, R 4.6.1 e microdatasus 3.0.0 "(Windows)"; Docker 29.0.2 "(Ubuntu)" | a revisar com o ambiente Docker (§5) | — |
| 24/11/2026 | nota `~/Documentos/TCC/REFATORACAO-22-11-2026/contexto-poc-dados-ubuntu.md` | `pip install -r requirements.txt` no Ubuntu 24.04 | Python 3.12.3 | todas as bibliotecas importaram; `03_infodengue.py` terminou com exit 0; microdatasus **não instalado** (`install.R` usa `type="binary"`) | substituído pelo ambiente Docker (§5) | — |
| 25/11/2026 | branch `registro-docker` (este registro) | Auditoria das cópias e do histórico; organização por etapa de Gil | `git`, `gh api`, `git hash-object` | §1–§4 deste documento; fichas A01–A12 | — | — |

---

## 3. Dependências reais e pontos de falha entre sistemas operacionais

### 3.1 Versões declaradas e medidas

| Item | Declarado | Onde | Medido |
|---|---|---|---|
| Python | "3.11 (testado com 3.11.9 no Windows 11)" | `requirements.txt`, linha 1 | Ubuntu 24.04: 3.12.3, instalou e rodou (nota de 24/11). Docker: §5. |
| R | 4.6.1 | comentário em `requirements.txt` e `revalidacao/requirements.txt` | Ubuntu: 4.5.2 instalado, sem microdatasus. Docker: §5. |
| microdatasus | 3.0.0 (CRAN) | idem; `RELATORIO.md` §3.2 | idem |

**Restrições de versão do Python** (PyPI, conferido em 24/11/2026):
- numpy 2.4.6, geopandas 1.2.0, pyproj 3.7.2, matplotlib 3.11.2 e scipy 1.17.1 exigem Python ≥ 3.11;
- pysus 2.11.6 exige Python ≥ 3.11 e < 3.14.

### 3.2 Bibliotecas efetivamente importadas

O levantamento foi feito com `grep` dos `import` em `scripts/`, `revalidacao/` e `metodo-documental/*/`.

| Biblioteca | Versão fixada | Onde é importada |
|---|---|---|
| pandas, numpy, requests | 2.3.3, 2.4.6, 2.34.2 | quase todos os scripts |
| pyreaddbc | 2.0.4 | `04`, `14`, `18`, `24`; `r03`, `r10`, `r14`, `r15` |
| duckdb | 1.5.6 | `05`, `22`; `r12` |
| geopandas | 1.2.0 | `09`, `10`, `12`, `13`, `26`; A03 `part_a_municipios.py` |
| pyogrio | 0.13.0 | `r05` |
| matplotlib | 3.11.2 | `12` |
| pysus | 2.11.6 | só `05` |
| pypdf | 6.19.0 | `cego/s00`, `cego/s01` |
| **PyMuPDF (`fitz`)** | **sem versão fixada** | `r08`. Foi instalado **fora do venv**, em `D:/poc-dados-data/revalidacao/pylib` (`revalidacao/requirements.txt`, linha 13). |
| shapely | 2.1.2 | só A03 `part_a4_simplify.py` |
| **geobr** | **em nenhum requirements** | só A03 (exploratório, 1.0.0 segundo o relatório) |

**Usadas de forma indireta ou sem uso direto:**
- **pyarrow:** usado por baixo do `to_parquet` e do `read_parquet`.
- **pyproj:** usado pelo geopandas.
- **dbfread:** dependência do pysus.
- **scipy e openpyxl:** fixados, mas sem `import` nem `read_excel` encontrado [INFERIDO: sobras ou dependências opcionais do pandas].

**Dependências transitivas sem versão fixada.** O `pysus==2.11.6` declara cerca de 25 dependências que o
`requirements.txt` não fixa (por exemplo, `aioftp`, `boto3`, `fastparquet<=2024.11.0`, `pydantic`, `sqlalchemy`,
`typer`). Uma reinstalação futura pode resolver para outras versões.

**Wheels disponíveis.** Todas as versões fixadas têm wheel pronta para CPython 3.11 em linux/amd64 e linux/arm64
(PyPI, 24/11/2026). Não é preciso compilador nem GDAL do sistema, porque o pyogrio e o pyproj trazem as bibliotecas
nativas.

### 3.3 Pontos de falha entre sistemas operacionais

| # | Problema | Onde (arquivo:linha) | Efeito no Linux/macOS |
|---|---|---|---|
| 1 | Valor padrão fixo `D:/poc-dados-data/...` em `SPRINT_DIR`/`SINAN_TMP` | `scripts/20_sprint_download.py:18`, `21:21`, `22:15`, `23:21`, `24:24`, `25:27`, `27:18` | Sem a variável de ambiente, cria `./D:/poc-dados-data/...` relativo ou não encontra os dados |
| 2 | Caminhos fixos **sem variável de ambiente** | `revalidacao/r01:9`, `r02:12`, `r03:20–22`, `r05:13`, `r08:8–9`, `r09:15–18`, `r10:19–21`, `r11:17–19`, `r12:14–16,61`, `r13:20–21`, `r14:14–15`, `r15:19–21` (13 de 14 scripts `r*.py`; o `r07` não tem) | Não roda fora daquela máquina Windows |
| 3 | Perfil pessoal do Windows (OneDrive) | `revalidacao/r08_figuras.py:8` (`C:/Users/raque/OneDrive/Documentos/tcc/pesquisa/objetivos`); `cego/s01_pdfs.py:9` | PDFs de referência inacessíveis |
| 4 | `sys.path.insert` para uma biblioteca fora do venv | `revalidacao/r08_figuras.py:5`, `r12_complementos.py:59` (`D:/poc-dados-data/revalidacao/pylib`) | `import fitz` falha se o PyMuPDF não estiver instalado |
| 5 | Strings cruas com barra invertida e concatenação `TMP+r"\b_x.parquet"` | `revalidacao/cego/*.py` (os 19 `.py` têm caminho Windows; 13 usam `r"\..."`) | No POSIX, gera arquivos com `\` no nome; mantido intacto como registro histórico |
| 6 | `.libPaths("D:/poc-dados-R/library")` | `revalidacao/r10b_microdatasus.R:3` | Biblioteca R inexistente |
| 7 | `install.packages(..., type = "binary")` | `scripts/r/install.R:9` | O CRAN não oferece binário para Linux, e a instalação falha (confirmado em 24/11 no Ubuntu) |
| 8 | Instruções só para Windows ou mistas | `README.md` de 16/11, linhas 33 (`.venv/Scripts/python`) e 38 (`SINAN_TMP=D:/tmp python …`: sintaxe bash com caminho Windows, que não funciona no PowerShell nem no cmd) | Usuário de outro sistema precisa adaptar |
| 9 | Quebras de linha CRLF nas cópias e nenhum `.gitattributes` | todas as cópias soltas | Scripts `.sh` quebram no Linux; os hashes diferem do git |
| 10 | Cache do PySUS em `~/pysus` (no Windows, `C:\Users\raque\pysus`) | `PERCURSO.md` §7 | Grava na pasta pessoal, fora do projeto |
| 11 | Disco temporário do SINAN 2024 (6,5 milhões de registros; `.dbf` com vários GB) | `scripts/04_sinan_ftp.py:109` (`SINAN_TMP`) | Precisa de volume com espaço |

**Não são problemas:**
- o `.replace("\\", "/")` em `scripts/common.py:79`, que só normaliza;
- as URLs `tabcgi.exe` e `deftohtm.exe` do TabNet (`08`, `28`), que são CGI remoto;
- o `normalizePath` em `scripts/r/06_sinan_microdatasus.R`, que é portável.

**Onde ficavam os dados no Windows** (`PERCURSO.md` §7):
- `data/raw` → `D:\poc-dados-data\raw`;
- revalidação → `D:\poc-dados-data\revalidacao`;
- R 4.6.1 → `D:\poc-dados-R`.

`D:/poc-dados-data` faz o papel de `data/`.

---

## 4. Organização feita nesta branch (25/11/2026)

1. **Importação da cópia `organizacao`** (16/11): `docs/PERCURSO.md`, `exploratorio/` e `README.md`, com CRLF
   convertido para LF. Nenhum dado bruto.
2. **Reorganização por etapa de Gil (2022)** em [`metodo-documental/`](../metodo-documental/README.md):
   - `exploratorio/*` foi movido com `git mv` para as fichas A01–A03 e A12;
   - foram criadas as fichas das análises A04–A11, que apontam para `scripts/`, `outputs/` e `revalidacao/`;
   - esses três diretórios **não mudaram de lugar**.
3. **Este registro.**
4. **Commits:** só na branch `registro-docker`, sem push. A integração com uma branch definitiva fica para depois, por
   decisão da autora.

---

## 5. Ambiente Docker (25/11/2026)

Feito na branch `registro-docker` depois da aprovação da Fase 1 pela autora. Testado num host Ubuntu (kernel 7.0.0-31,
x86_64) com Docker 29.0.2 e Compose v2.40.3.

### 5.1 O que foi criado ou alterado

| Arquivo | O quê |
|---|---|
| `Dockerfile` | `python:3.11.9-slim-bookworm`, fixada por digest (`sha256:8fb09919…c317`, índice multi-arquitetura). Instala `requirements.txt` + `revalidacao/requirements.txt` com `-c docker/requirements.lock.txt` e roda `pip check`. Variáveis: `TZ=America/Sao_Paulo`, `PYSUS_CACHEPATH=/poc/data/cache/pysus`. |
| `docker/requirements.lock.txt` | `pip freeze` com 80 pacotes, gerado num contêiner limpo. Fixa as transitivas do PySUS (por exemplo, `fastparquet==2024.11.0`, `pydantic==2.14.4`, `boto3==1.44.11`). |
| `docker/r.Dockerfile` | Perfil opcional `r`: `rocker/r-ver:4.6.1` + `remotes::install_version("microdatasus", "3.0.0")` + `jsonlite`. O `arrow` do `install.R` fica de fora, porque nenhum script R o usa. |
| `docker-compose.yml` | Serviços `poc` e `r` (`profiles: [r]`). Monta `${DATA_DIR_HOST:-./data}`, `outputs/`, `revalidacao/saidas/` e `docs/figuras/`. Roda como `${UID:-1000}:${GID:-1000}`. |
| `.dockerignore`, `.env.example`, `.gitattributes` | Dados fora da imagem; modelo de configuração; LF forçado em `.py`, `.R`, `.sh`, `Dockerfile` e no compose (ponto de falha 9). |
| `docker/smoke_test.py`, `docker/smoke_test.R` | Testes rápidos, sem rede |
| `scripts/common.py` | `DATA_DIR`, `OUTPUT_DIR`, `SINAN_TMP` e `SPRINT_DIR` lidos de variáveis de ambiente, com padrão relativo. O manifesto grava sempre `data/raw/...`, mesmo com `DATA_DIR` fora do repositório; antes, `relative_to(ROOT)` falhava nesse caso. |
| `scripts/20`–`25`, `27` | Usam `SPRINT_DIR`/`SINAN_TMP` do `common.py` no lugar do padrão `D:/poc-dados-data/...` (pontos de falha 1 e 11) |
| `revalidacao/caminhos.py` (novo) e `r01`–`r05`, `r08`–`r15` | `D:/poc-dados-data` → `DATA_DIR`/`RAW`/`TMP_DIR`/`REVAL_DIR`; OneDrive → `PESQUISA_DIR`; `sys.path` do pylib → `usar_pylib()`, que só age se `POC_PYLIB` estiver definida (pontos de falha 2 a 4) |
| `revalidacao/r10b_microdatasus.R` | `.libPaths` só com `POC_R_LIB` (ponto de falha 6) |
| `scripts/r/install.R` | `type = "binary"` só no Windows e no macOS; no Linux, código-fonte (ponto de falha 7) |
| `revalidacao/requirements.txt` | `pymupdf==2.1`. A versão usada no Windows não foi registrada; a 2.1 saiu em 02/11/2026 17:15 UTC, horas antes da revalidação [INFERIDO: pode ter sido a 2.1 ou a 2.0]. |
| `README.md` | Seção Docker; venv para os três sistemas; tabela de variáveis de ambiente com sintaxe para PowerShell, cmd e bash (ponto de falha 8) |

**Não alterado:** `revalidacao/cego/`, mantido como registro histórico (ponto de falha 5). A varredura do teste rápido o
exclui de propósito.

### 5.2 Testes e resultados

| Teste | Comando | Resultado |
|---|---|---|
| Resolução das dependências | `pip install` dos dois requirements em `python:3.11.9-slim-bookworm` + `pip freeze` | 80 pacotes; as 17 versões fixadas foram respeitadas |
| Build Python | `docker compose build` | ok. `pip check`: "No broken requirements found". Imagem `poc-dados-python:3.11.9`, com 1,25 GB. |
| Teste rápido Python | `docker compose run --rm poc` | **exit 0**. Python 3.11.9; 17 bibliotecas importadas nas versões fixadas (pandas 2.3.3, numpy 2.4.6, pyarrow 25.0.1, duckdb 1.5.6, pyreaddbc 2.0.4, pysus 2.11.6, geopandas 1.2.0, pyogrio 0.13.0, shapely 2.1.2, pyproj 3.7.2, matplotlib 3.11.2, scipy 1.17.1, openpyxl 3.1.5, pypdf 6.19.0, pymupdf 2.1…); GDAL 3.12.4, PROJ 9.5.1, GEOS 3.13.1; ciclo GPKG → UTM 22S → Parquet → DuckDB ok; escrita ok nas 4 pastas montadas; **0 caminhos fixos de Windows em 43 arquivos**. Controle negativo: a mesma regex detecta 19 de 19 arquivos de `cego/`. |
| Script leve real | `docker compose run --rm poc python scripts/03_infodengue.py` | **exit 0**. 4 municípios × 880 semanas, SE 201001–202645. Arquivos em `data/raw/infodengue/*_2026-11-25.csv` e `data/processed/`, com o UID do host. 4 registros novos no `data/raw/manifest.jsonl`, no formato `data/raw/...`. |
| `DATA_DIR` fora do repositório | `docker compose run --rm -e DATA_DIR=/tmp/outra poc …` | `common.DATA_DIR=/tmp/outra`; o manifesto grava `data/raw/sprint/x.zip`; a revalidação segue o mesmo `DATA_DIR` |
| Build R (perfil `r`) | `docker compose --profile r build r` | ok. Base `rocker/r-ver:4.6.1@sha256:780bc872…b4bb`. CRAN pelo snapshot `p3m.dev/cran/__linux__/noble/2026-10-28`; todos os pacotes instalados como **binário**, sem compilação (o `install.R` com `type="binary"` falhava no Ubuntu em 24/11). Imagem `poc-dados-r:4.6.1`, com 984 MB. |
| Teste rápido R | `docker compose --profile r run --rm r` | **exit 0**. R 4.6.1 (2026-06-24); microdatasus 3.0.0; `fetch_datasus` e `process_sinan_dengue` presentes; jsonlite 2.0.0; escrita ok em `data/`, `outputs/` e `revalidacao/saidas/`. |
| Rodada final | os dois builds refeitos com os arquivos definitivos + os dois testes rápidos | `poc`: **exit 0**; `r`: **exit 0** |

**Avisos observados (não são falhas):**
- O PySUS imprime uma mensagem de boas-vindas ao ser importado, mostrando `Data cache: /poc/data/cache/pysus`.
- O `import fitz` emite `FutureWarning` porque a API `fitz` foi descontinuada em favor de `import pymupdf`. Ela ainda funciona na 2.1.

**Versões para o capítulo de Suporte Tecnológico do TCC.** Todas foram medidas no contêiner, e não declaradas:
- Python 3.11.9 e as bibliotecas acima;
- R 4.6.1 e microdatasus 3.0.0;
- Docker 29.0.2 e Compose v2.40.3 no host.

Elas coincidem com as do Windows (`c80c832` do TCC1), e agora podem ser descritas como as do ambiente Docker, sem
depender do Windows [INFERIDO: decisão de redação que cabe à autora].

**Não testado no Docker:**
- Etapas que baixam vários GB: SINAN `04`/`14`, PySUS `05`, sprint `20`, revalidação `r03`.
- Scripts que dependem desses brutos.
- Os hosts Windows e macOS: só o Linux foi testado. A imagem tem wheels para arm64, mas o build arm64 não foi executado.
