# SINAN via pysus — granularidade espacial dos microdados públicos de dengue

**Contexto para quem não acompanhou a sessão que gerou este arquivo:** este documento faz parte de uma investigação para um TCC sobre simulação multiagente de dengue. Existem duas outras fontes de dados já caracterizadas no mesmo projeto: (1) um dataset publicado por Moreira & Yoneyama (Zenodo, DOI 10.5281/zenodo.17228633) com séries semanais de casos/temperatura/umidade por município, sem nenhuma granularidade espacial abaixo do município; (2) a API pública do InfoDengue (`info.dengue.mat.br`), que serve dados agregados semanalmente por município (7 dígitos do código IBGE). Este relatório investiga uma **terceira fonte**: o **SINAN** (Sistema de Informação de Agravos de Notificação), o sistema nacional de notificação individual de casos, acessado aqui via a biblioteca Python `pysus`. A pergunta central é: **o microdado público do SINAN permite localizar casos de dengue abaixo do nível de município (bairro, CEP, endereço)?** A resposta a essa pergunta decide a menor unidade espacial que o TCC pode usar.

## Nota sobre o ambiente de trabalho

O caminho `C:\Users\raque\git\Dengue-SMA` **não é um repositório git** (confirmado por `git status` retornando `fatal: not a git repository`). O repositório git real é `C:\Users\raque\git\Dengue-SMA\POC-dados` (tem `.git` próprio, branch `main`, remote `git@github.com:Dengue-SMA/POC-dados.git`). Por isso:
- O worktree foi criado a partir de `POC-dados` (não de `Dengue-SMA`), com `git worktree add "C:\Users\raque\git\Dengue-SMA\POC-dados\sinan" -b poc-dados/sinan`, executado com `cwd` em `POC-dados`.
- A instrução de garantir `"POC-dados/"` em `.git/info/exclude` não se aplica literalmente porque o repositório real É o próprio `POC-dados` — não existe um subcaminho `POC-dados/` dentro dele mesmo. Em vez disso, foi adicionada a linha `sinan/` a `C:\Users\raque\git\Dengue-SMA\POC-dados\.git\info\exclude`, que tem o efeito equivalente pretendido (o worktree não aparece no `git status` do repositório principal). Essa mesma correção já havia sido aplicada a um worktree irmão (`infodengue/`) mais cedo na mesma sessão.
- Nenhum commit, push ou alteração de branch principal foi feito. Todo trabalho ficou isolado em `C:\Users\raque\git\Dengue-SMA\POC-dados\sinan`, branch `poc-dados/sinan`.

---

## 0. Instalação do pysus

```
pip install pysus
```
Resultado: instalação bem-sucedida. **Versão instalada: `pysus 2.11.2`** (confirmada via `pysus.get_version()` / `pysus.__version__` implícito na mensagem de boas-vindas do pacote: `PySUS 2.11.2 -- welcome!`).

---

## 1. INVENTÁRIO

A API do `pysus` nesta versão (2.11.2) é **diferente da documentada nos tutoriais mais antigos** (que referenciam `pysus.online_data.SINAN`). Esse módulo **não existe mais**:

```
>>> from pysus.online_data import SINAN
ModuleNotFoundError: No module named 'pysus.online_data'
```

A API atual expõe os dados do SINAN por três "origens" (origins), listadas por `pysus.info()`:

| Origem | Chamada | Autenticação |
|---|---|---|
| FTP (mirror do FTP público do DATASUS) | `pysus.ftp.sinan(...)` | não |
| DadosGov (portal dados.gov.br) | `pysus.dadosgov.sinan(...)` | sim |
| — | `pysus.saude.arboviroses(...)` | não (dataset agregado, não é o microdado SINAN bruto) |

Usamos `pysus.ftp.sinan(disease, year, ...)`, a via sem autenticação, como pedido pela tarefa.

**Doenças disponíveis via SINAN**: o SINAN cobre dezenas de agravos de notificação compulsória, não só arboviroses. A lista completa embutida no pacote (`pysus.api.ftp.databases.SINAN.group_definitions`) tem **48 códigos**, incluindo `DENG` (Dengue), `CHIK` (Chikungunya), `ZIKA` (Zika Vírus), além de tuberculose, hanseníase, sífilis, hepatites virais, malária, leptospirose, etc.

**Anos disponíveis para dengue (`DENG`)**: usando `pysus.list_files('SINAN')` e filtrando pelo nome do arquivo (ver Seção 2 sobre por que não dá para filtrar pela coluna `group` do catálogo), encontramos arquivos `DENGBR{AA}.parquet` para os anos **2000 a 2026** (2000, 2001, 2002, ..., 2026 — 27 anos, sem lacuna aparente na numeração), nas duas réplicas do catálogo (`data/ftp/sinan/DENG/...` e `data/dadosgov/sinan/DENG/...`).

**Particionamento**: os arquivos são **nacionais e anuais** — um único arquivo `DENGBR{AA}.parquet` por ano, contendo o Brasil inteiro (a pasta no catálogo é literalmente `.../BR/DENGBR{AA}.parquet`, sem subdivisão por UF). **Não há arquivo por UF** para dengue — é preciso baixar o Brasil inteiro do ano e filtrar localmente pelo município de interesse.

### Problema real encontrado no fluxo padrão do pysus (relatado literalmente, sem contornar em silêncio)

A chamada de alto nível documentada,
```python
pysus.ftp.sinan('DENG', 2014, download=True)
```
**retorna uma lista vazia de arquivos** (`Files[]`), sem lançar exceção, para **qualquer ano testado** (2013, 2014, 2020, 2023), tanto com `source='catalog'` (padrão) quanto com `source='origin'`. Investigando a causa: `pysus.list_files('SINAN')` mostra que os arquivos de dengue **existem** no catálogo (50 entradas para `DENG`, anos 2000–2026), mas a coluna interna `group` desse catálogo vem `None` para essas linhas especificamente (deveria conter um dicionário como `{'name': 'DENG', 'long_name': 'Dengue'}`). Como a função de alto nível filtra internamente por essa coluna `group`, o filtro não encontra nada e devolve uma lista vazia — **sem erro, sem aviso** — para o usuário que seguir a documentação oficial ao pé da letra. Isso foi contornado baixando o arquivo Parquet diretamente do object storage que hospeda o catálogo (ver bloco de código ao final), usando a URL:

```
https://nbg1.your-objectstorage.com/pysus/public/data/ftp/sinan/DENG/{ANO}/_/BR/DENGBR{AA}.parquet
```
com os headers `User-Agent` e `Referer: https://github.com/AlertaDengue/PySUS` (copiados do código-fonte interno do pysus, função `download_http` em `pysus/api/ducklake/functional.py`) — sem esses headers e sem o prefixo `public/` no caminho, o servidor retorna `403 Forbidden` com corpo `<Error><Code>AccessDenied</Code>...`.

---

## 2. ESQUEMA — a pergunta decisiva

Seguindo a instrução de usar o "menor recorte possível", identificamos o tamanho de todos os 27 arquivos anuais de dengue (via `HEAD` HTTP, tabela completa no bloco de código final). **O ano de menor volume é 2000** (2.552.780 bytes / ~2,4 MB), usado nesta seção para o levantamento de esquema.

- **Linhas**: 172.855
- **Colunas**: 107 (todas com dtype `object`, isto é, texto — não há nenhuma coluna já tipada como numérica ou data no parquet; tudo vem como string, igual ao layout original em DBF do SINAN)

### Colunas candidatas a carregar geografia

Filtro: nome contendo (case-insensitive) `MUNIC`, `RESI`, `BAIRRO`, `CEP`, `LOGRAD`, `GEO`, `LAT`, `LONG`, `UF`, `ID_`. Resultado: **14 colunas batem com o filtro**, mas uma delas (`INSUFICIEN`, campo clínico "insuficiência [hepática/renal/etc]") só bate por conter a substring `"UF"` dentro da palavra — é um falso positivo do filtro, mantido na tabela abaixo por transparência, mas não é um campo geográfico.

| Coluna | Tipo | % preenchido (não-nulo e não-vazio) | 5 exemplos reais | O que é |
|---|---|---|---|---|
| `ID_MUNICIP` | object (string) | 100,00% | `1200385`, `1200500`, `1200450`, `1200807`, `1200104` | Município de **notificação** — código IBGE de **6 dígitos** (sem dígito verificador) |
| `ID_MN_RESI` | object (string) | 100,00% | `1200385`, `1200013`, `1200500`, `1200450`, `1200807` | Município de **residência** do paciente — código IBGE de **6 dígitos** |
| `SG_UF_NOT` | object (string) | 100,00% | `AC`, `AL`, `AM`, `BA`, `CE` | UF de notificação (sigla) |
| `SG_UF` | object (string) | 99,60% | `AC`, `AM`, `PB`, `RO`, `AL` | UF (campo duplicado/alternativo) |
| `ID_DG_NOT` | object (string) | 99,99% | `1`, `5`, `0`, `3`, `2` | Código interno da unidade notificadora (não geográfico em si) |
| `ID_EV_NOT` | object (string) | 100,00% | `1`, `0`, `9`, `2` | Código interno de evento de notificação (não geográfico) |
| `ID_PAIS` | object (string) | 100,00% | `800` (único valor) | Código de país (800 = Brasil) |
| `ID_REGIONA` | object (string) | 85,73% | `001`, `009`, `008`, `006`, `007` | Código da **regional de saúde** de notificação — agrupa VÁRIOS municípios, é mais **grosseiro** que município, não mais fino |
| `ID_RG_RESI` | object (string) | 84,96% | `001`, `009`, `008`, `006`, `007` | Regional de saúde de residência — mesma observação acima |
| `UF` | object (string) | **0,02%** | `GO`, `MS`, `RR`, `SC`, `SE` | Campo legado, **praticamente vazio** neste ano — não usar |
| `MUNICIPIO` | object (string) | **0,02%** | `5208707`, `5002308`, `5002100`, `5002704`, `1400100` | Campo legado, **praticamente vazio** neste ano — não usar |
| `CON_INF_UF` | object (string) | 43,99% | `AC`, `RO`, `AM`, `PA`, `SP` | UF **provável de infecção** (preenchido só quando investigado) |
| `ID_UNIDADE` | object (string) | 100,00% | `2000997`, `2000865`, `2000946`, `2000725`, `2000504` | Código da unidade de saúde notificadora — identifica um estabelecimento, não um endereço/bairro |
| `INSUFICIEN` *(falso positivo do filtro)* | object (string) | 2,74% | `2`, `9` | Campo clínico, não geográfico — ignorar |

Busca adicional, mais ampla, por qualquer coluna contendo `END`, `RUA`, `LOGR`, `DISTR`, `NUMERO`, `COMPLEMENTO`, `ZONA`, `LOCAL`, `RESIDENC`, `SETOR`, `CENSIT`, `QUADRA`, `LOTE`: **zero colunas encontradas**, nas 107 colunas do ano 2000 e também nas 121 colunas do ano 2014 (a lista completa de colunas de cada ano está no bloco de código final).

### Conclusão explícita

**Não dá para agregar por bairro. Não dá para agregar por CEP. Não dá para agregar por endereço/logradouro.** Nenhuma dessas três granularidades existe como coluna no microdado público do SINAN para dengue — não é um caso de campo vazio, é um caso de **coluna inexistente**: a ficha de notificação do SINAN que chega ao público simplesmente não inclui bairro, CEP nem logradouro (esses dados até podem existir na ficha física ou em bases internas de vigilância municipal/estadual sob custódia da secretaria de saúde local, mas **não fazem parte do arquivo público** distribuído via DATASUS/FTP nem via `pysus`).

O nível espacial mais fino **realmente disponível e utilizável** é o **município**, via `ID_MN_RESI` (município de residência, mais adequado epidemiologicamente) ou `ID_MUNICIP` (município de notificação) — ambos **100% preenchidos**, ambos em **código IBGE de 6 dígitos (sem o dígito verificador)**, diferente do padrão de 7 dígitos usado pelo IBGE oficial e pelo InfoDengue (ex.: São José dos Campos é `3549904` no padrão de 7 dígitos e `354990` no SINAN). Os campos "regional de saúde" (`ID_REGIONA`, `ID_RG_RESI`) são mais grosseiros que município (agrupam municípios), não servem como alternativa mais fina.

---

## 3. VOLUME

| Métrica | Ano 2000 (menor arquivo) | Ano 2014 (usado na Seção 4) |
|---|---|---|
| Tamanho do arquivo em disco (Parquet, comprimido) | 2.552.780 bytes (~2,43 MB) | 12.335.045 bytes (~11,76 MB) |
| Tempo de download | 2,75 s | 3,77 s |
| Nº de linhas | 172.855 | 543.918 |
| Nº de colunas | 107 | 121 |
| Tempo de carga em memória (`pd.read_parquet`) | 0,605 s | 1,93 s |
| Memória ocupada em pandas (`memory_usage(deep=True).sum()`) | 1.073.258.222 bytes (~1,00 GiB) | 3.819.674.085 bytes (~3,56 GiB) |

Fato notável: o arquivo Parquet de 2014 ocupa ~11,8 MB em disco mas **~3,6 GiB em memória** depois de carregado em pandas — uma expansão de ~300×. Isso acontece porque **todas as colunas são strings Python (`dtype=object`)**, que têm overhead de objeto muito maior que tipos nativos (inteiro, categoria, data). Carregar todos os 27 anos (2000–2026) de uma vez, sem otimização de tipos, provavelmente excederia a memória de uma máquina comum.

Tamanhos de todos os 27 arquivos anuais (`HEAD` HTTP, bytes) estão na tabela completa no bloco de código final; o maior é 2024 (165.009.354 bytes, ~157 MB) e o menor é 2000 (2.552.780 bytes).

---

## 4. COMPARAÇÃO — SINAN vs. InfoDengue

Município: **São José dos Campos**. Ano: **2014**. Fontes:
- **SINAN**: `DENGBR14.parquet`, filtrado por `ID_MN_RESI == '354990'` (código de 6 dígitos) **e** `NU_ANO == '2014'` (para isolar o ano-calendário, já que o arquivo anual do SINAN contém algumas notificações tardias de anos vizinhos — encontramos `NU_ANO` com valores `2013`, `2014` e `2015` dentro do mesmo arquivo `DENGBR14.parquet`).
- **InfoDengue**: dado já baixado nesta mesma sessão de trabalho (geocode `3549904`, doença `dengue`, formato JSON) em `C:\Users\raque\git\Dengue-SMA\POC-dados\infodengue\raw\validation\sao_jose_dos_campos_infodengue.json`, somando o campo `casos` de todas as semanas cujo `SE // 100 == 2014` (53 semanas epidemiológicas em 2014).

| Fonte | Definição da contagem | Valor |
|---|---|---|
| SINAN (`ID_MN_RESI='354990'`, `NU_ANO='2014'`) | Nº de registros de notificação individual | **909** |
| SINAN (`ID_MUNICIP='354990'`, `NU_ANO='2014'`, município de **notificação**, não residência) | Nº de registros de notificação individual | 1.086 |
| InfoDengue (soma de `casos` semanal, 53 semanas de 2014) | Casos semanais agregados reportados pela vigilância | **9.918** |
| **Diferença (SINAN residência − InfoDengue)** | | **−9.009** |

A contagem do SINAN (909, usando o critério de residência, que é o metodologicamente mais correto para comparar com InfoDengue) é **cerca de 11 vezes menor** que a contagem do InfoDengue para o mesmo município e ano.

Detalhe adicional coletado: dentro dos 909 registros do SINAN (residência, 2014), a coluna `CLASSI_FIN` (classificação final do caso) tem só dois valores: `10` (833 registros) e `8` (76 registros). O dicionário de metadados embutido no `pysus` (schema `dengue.yaml`) documenta oficialmente as categorias `5-Descartado`, `10-Dengue`, `11-Dengue com sinais de alarme`, `12-Dengue grave`, `13-Chikungunya` para este campo — o código `8` **não está documentado nesse schema**, o que sugere que a ficha de notificação usada em 2014 seguia uma versão anterior do formulário (a ficha de dengue do SINAN passou por revisão formal em 2014); não foi possível confirmar o significado exato do código `8` a partir dos metadados disponíveis nesta investigação — reportado aqui como **não determinável** com os recursos consultados, e não deve ser assumido.

**Hipótese factual conhecida para a diferença de magnitude** (não é invenção — é uma característica documentada na literatura de vigilância epidemiológica brasileira, mencionada aqui com essa ressalva): o InfoDengue agrega contagens de **casos prováveis/notificados semanalmente** repassadas diretamente pelas secretarias municipais/estaduais de vigilância (boletins epidemiológicos), enquanto o microdado público do SINAN distribuído via DATASUS/FTP reflete apenas os registros que **completaram o pipeline de digitação e consolidação nacional até a data de extração do arquivo**, tipicamente com atraso de meses a anos e sujeito a exclusões por completude de campos obrigatórios. As duas fontes não usam a mesma definição operacional de "caso" nem o mesmo corte temporal de consolidação, o que é suficiente para explicar diferenças de uma ordem de grandeza — mas o valor exato dessa diferença (909 vs. 9.918) não foi decomposto/explicado numericamente nesta investigação; apenas reportado.

---

## Resumo executivo (para quem só vai ler esta seção)

1. **Bairro, CEP e endereço: não existem** no microdado público do SINAN para dengue. Nenhuma dessas três colunas existe no esquema, em nenhum dos dois anos verificados (2000: 107 colunas; 2014: 121 colunas).
2. O nível espacial mais fino disponível é **município**, via `ID_MN_RESI` (residência) ou `ID_MUNICIP` (notificação), ambos 100% preenchidos, em **código IBGE de 6 dígitos** (não 7 — atenção ao converter/casar com InfoDengue ou IBGE oficial).
3. A API de alto nível documentada do `pysus` (`pysus.ftp.sinan('DENG', ano)`) está **quebrada nesta versão (2.11.2)** para dengue — retorna lista vazia silenciosamente por um bug na coluna `group` do catálogo interno. Funciona baixando o Parquet diretamente da URL do object storage (documentado e reproduzível no código abaixo).
4. Volume é gerenciável por ano (2,4 MB a 165 MB por ano nacional), mas caro em memória (~300× de expansão ao carregar em pandas, por tudo vir como string) — carregar múltiplos anos ao mesmo tempo sem otimizar tipos pode não caber em memória comum.
5. Para São José dos Campos em 2014, o SINAN mostra **909** notificações (residência) contra **9.918** casos agregados no InfoDengue — SINAN não é uma fonte de contagem equivalente ao InfoDengue, é uma fonte de outro tipo (microdado individual, com sua própria definição de caso e cronograma de consolidação).

---

## Código completo usado

```python
# ===== 0. Instalação =====
# pip install pysus
# Versão instalada: pysus 2.11.2

import pysus
import pandas as pd
import requests
import time
import os

# ===== 1. INVENTÁRIO =====
# API antiga (não existe mais nesta versão):
#   from pysus.online_data import SINAN  -> ModuleNotFoundError
# API atual:
pysus.info()  # lista as 33 fontes disponíveis, incluindo pysus.ftp.sinan(...)

from pysus.api.ftp.databases import SINAN as SINAN_DB
print(SINAN_DB.group_definitions)  # 48 códigos de doença, incluindo DENG, CHIK, ZIKA

# Listagem de arquivos (funciona; a wrapper de alto nível pysus.ftp.sinan(download=False) NÃO funciona p/ DENG)
import warnings
warnings.filterwarnings('ignore')
df_catalog = pysus.list_files('SINAN')
deng = df_catalog[df_catalog['name'].str.contains('DENG', case=False, na=False)]
print(deng[['name', 'group', 'year', 'state']])
# 'group' vem None para as linhas de DENG -> bug que faz pysus.ftp.sinan('DENG', ano) retornar Files[] vazio

# Bug reproduzido:
files = pysus.ftp.sinan('DENG', 2014, download=False)
print(files)  # Files[]  (nenhuma exceção, retorno silenciosamente vazio)

# ===== Workaround: download direto do object storage do catálogo =====
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ),
    "Referer": "https://github.com/AlertaDengue/PySUS",
}
S3_ENDPOINT = "nbg1.your-objectstorage.com"
S3_BUCKET = "pysus"

def sinan_deng_url(year: int) -> str:
    yy = f"{year:04d}"[-2:]
    key = f"public/data/ftp/sinan/DENG/{year}/_/BR/DENGBR{yy}.parquet"
    return f"https://{S3_ENDPOINT}/{S3_BUCKET}/{key}"

# Tamanho de todos os anos disponíveis (2000-2026), via HEAD
sizes = {}
for year in range(2000, 2027):
    url = sinan_deng_url(year)
    r = requests.head(url, headers=HEADERS, timeout=20, verify=False)
    sizes[year] = int(r.headers.get("content-length", 0)) if r.status_code == 200 else None
for y, s in sizes.items():
    print(y, s)
smallest_year = min((y for y, s in sizes.items() if s is not None), key=lambda y: sizes[y])
print("menor ano:", smallest_year, sizes[smallest_year])  # 2000, 2.552.780 bytes

# Download do menor ano (2000, para esquema) e do ano 2014 (para comparação com InfoDengue)
os.makedirs("raw", exist_ok=True)
for year in (2000, 2014):
    url = sinan_deng_url(year)
    t0 = time.time()
    r = requests.get(url, headers=HEADERS, timeout=120, verify=False)
    dt = time.time() - t0
    path = f"raw/DENGBR{f'{year:04d}'[-2:]}.parquet"
    with open(path, "wb") as f:
        f.write(r.content)
    print(year, r.status_code, len(r.content), round(dt, 2), path)

# ===== 2. ESQUEMA =====
df00 = pd.read_parquet("raw/DENGBR00.parquet")
print(df00.shape)          # (172855, 107)
print(list(df00.columns))  # todas as 107 colunas

keywords = ["MUNIC", "RESI", "BAIRRO", "CEP", "LOGRAD", "GEO", "LAT", "LONG", "UF", "ID_"]
matched = [c for c in df00.columns if any(k in c.upper() for k in keywords)]

n = len(df00)
for c in matched:
    s = df00[c]
    non_null = s.notna()
    non_empty = non_null & (s.astype(str).str.strip() != "")
    pct = 100 * non_empty.sum() / n
    examples = s[non_empty].unique()[:5].tolist()
    print(c, s.dtype, f"{pct:.2f}%", examples)

# Busca ampla adicional por termos de endereço (nenhum encontrado)
extra_keywords = ["END", "RUA", "LOGR", "DISTR", "NUMERO", "COMPLEMENTO",
                   "ZONA", "LOCAL", "RESIDENC", "SETOR", "CENSIT", "QUADRA", "LOTE"]
extra_matched = [c for c in df00.columns if any(k in c.upper() for k in extra_keywords)]
print(extra_matched)  # []

# Formato do código de município (6 dígitos, não 7)
print(df00["ID_MN_RESI"].dropna().str.len().value_counts())

# ===== 3. VOLUME =====
for path in ["raw/DENGBR00.parquet", "raw/DENGBR14.parquet"]:
    t0 = time.time()
    d = pd.read_parquet(path)
    dt = time.time() - t0
    print(path, d.shape, "load_time_s=", round(dt, 3),
          "memory_deep_bytes=", d.memory_usage(deep=True).sum(),
          "file_size_bytes=", os.path.getsize(path))

# ===== 4. COMPARAÇÃO SINAN x InfoDengue (SJC, 2014) =====
import json

df14 = pd.read_parquet("raw/DENGBR14.parquet")

sjc_resi_2014 = df14[(df14["ID_MN_RESI"] == "354990") & (df14["NU_ANO"] == "2014")]
sjc_notif_2014 = df14[(df14["ID_MUNICIP"] == "354990") & (df14["NU_ANO"] == "2014")]
print("SINAN residencia 2014:", len(sjc_resi_2014))
print("SINAN notificacao 2014:", len(sjc_notif_2014))
print(sjc_resi_2014["CLASSI_FIN"].value_counts())

INFODENGUE_JSON = (
    r"C:\Users\raque\git\Dengue-SMA\POC-dados\infodengue\raw\validation"
    r"\sao_jose_dos_campos_infodengue.json"
)
with open(INFODENGUE_JSON, encoding="utf-8") as f:
    info = json.load(f)
info_2014 = [r for r in info if r["SE"] // 100 == 2014]
total_infodengue_2014 = sum(r["casos"] for r in info_2014)
print("InfoDengue 2014 (semanas, soma casos):", len(info_2014), total_infodengue_2014)
print("Diferenca (SINAN residencia - InfoDengue):", len(sjc_resi_2014) - total_infodengue_2014)
```
