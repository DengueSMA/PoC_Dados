# Resultados — geobr e Data Commons para o TCC de Simulação Multiagente de Dengue

**Contexto para quem lê sem acesso à sessão original:** este documento faz parte da investigação de fontes de dados para um TCC sobre simulação multiagente (agent-based) da dinâmica de dengue em municípios brasileiros. O pipeline precisa de duas coisas: (1) uma malha geográfica (polígonos de municípios/setores censitários) para posicionar os agentes espacialmente, e (2) séries de casos de dengue (já investigadas separadamente via API do InfoDengue e microdados do SINAN/pysus em relatórios irmãos deste mesmo diretório `POC-dados/`). Este relatório avalia se o pacote Python `geobr` serve como fonte da malha geográfica, e se a ferramenta "Data Commons" (do Google, e sua variante brasileira) acrescenta algo útil ao pipeline.

## Nota sobre o ambiente de trabalho

`C:\Users\raque\git\Dengue-SMA` **não é** um repositório git — é apenas uma pasta que agrupa vários repositórios independentes. O repositório git real usado aqui é `C:\Users\raque\git\Dengue-SMA\POC-dados`. Um worktree dedicado foi criado nele:

```
git worktree add "C:\Users\raque\git\Dengue-SMA\POC-dados\geo" -b poc-dados/geo
```

A instrução original pedia para adicionar `"POC-dados/"` ao `.git/info/exclude` — mas como o repositório real É a pasta `POC-dados`, essa entrada não faz sentido escrita literalmente (não existe um caminho `POC-dados/` dentro do próprio repositório `POC-dados`). Em vez disso, foi adicionada a entrada `geo/` (mesmo padrão já usado para os worktrees irmãos `infodengue/` e `sinan/` criados em investigações paralelas desta mesma sessão), que efetivamente esconde esta pasta do `git status` do repositório principal, cumprindo a intenção original do pedido.

Nenhum commit ou push foi feito. A branch `main` não foi tocada.

---

## PARTE A — geobr

**Versão instalada:** `geobr==1.0.0` (junto com `geopandas==1.1.2`, `shapely==2.1.0`, `pyogrio==0.13.0`, `pyproj==3.7.2`). Esta versão do geobr usa um backend DuckDB internamente (módulo expõe `GeoBrDuckDB`, `duckdb_connection`) — diferente de versões mais antigas do pacote.

### A.1 — Malha de municípios de SP e MG

Carregada via `geobr.read_municipality(year=2022, code_muni=<35 ou 31>, simplified=False)`.

| Estado | Nº polígonos | CRS | Tempo de carga | Memória (deep) | Tamanho GeoJSON | Tamanho GeoParquet |
|---|---|---|---|---|---|---|
| SP (código 35) | 645 | EPSG:4674 (SIRGAS 2000) | 21,75 s | 213.499 bytes (~208 KB) | 32.350.309 bytes (~30,9 MB) | 13.781.808 bytes (~13,1 MB) |
| MG (código 31) | 853 | EPSG:4674 (SIRGAS 2000) | 0,50 s | 265.031 bytes (~259 KB) | 98.816.557 bytes (~94,2 MB) | 45.372.401 bytes (~43,3 MB) |

**Observação sobre o tempo de carga:** a carga de MG foi ~44x mais rápida que a de SP (0,50s vs 21,75s), apesar de ter mais polígonos (853 vs 645). Isso é consistente com o backend DuckDB baixando e armazenando em cache local um arquivo-fonte maior (possivelmente nacional ou multi-UF) na primeira chamada (SP), e reaproveitando esse cache local na segunda chamada (MG) sem nova requisição de rede. Não foi investigado o local exato nem o tamanho desse cache.

GeoParquet ficou consistentemente menor que GeoJSON: ~43% do tamanho para SP, ~46% para MG.

### A.2 — Colunas do GeoDataFrame

| Coluna | dtype | Exemplo (São José dos Campos) |
|---|---|---|
| `code_muni` | float64 | `3549904.0` |
| `name_muni` | object (str) | `São José dos Campos` |
| `code_state` | float64 | `35.0` |
| `abbrev_state` | object (str) | `SP` |
| `name_state` | object (str) | `São Paulo` |
| `code_region` | float64 | `3.0` |
| `name_region` | object (str) | `Sudeste` |
| `year` | float64 | `2022.0` |
| `geometry` | geometry | (polígono/multipolígono) |

**Código IBGE do município:** é a coluna `code_muni`, com **7 dígitos** (ex.: `3549904.0`). Isso **bate em formato** com o `geocode` usado pela API do InfoDengue (também 7 dígitos, confirmado em investigação irmã: `geocode=3549904` para São José dos Campos).

**Atenção — tipo de dado:** `code_muni` vem como **float64**, não como int ou string. Para um join exato com o `geocode` inteiro retornado pela API do InfoDengue, é necessário converter (`int(code_muni)`) antes de comparar — não há perda de precisão nesse caso específico (todos os códigos IBGE de 7 dígitos cabem exatamente em float64 sem arredondamento), mas o tipo por si só não é diretamente comparável a um int/string sem conversão explícita.

**Nomes de município:** os valores de `name_muni` (e demais colunas de texto) estão corretamente em UTF-8 (`'São José dos Campos'.encode('utf-8')` produz os bytes esperados) — qualquer aparência de caracteres corrompidos (ex. `S�o Jos�`) ao imprimir no terminal Windows é um artefato de code page do console, não um problema real dos dados.

### A.3 — `read_census_tract` para São José dos Campos (3549904)

**Primeira tentativa, com `simplified=False` (geometria em resolução total):**

```
ERRO apos 209.98 s: OutOfMemoryException('Out of Memory Error: Allocation failure')
```

Esse é o erro literal completo retornado pelo backend DuckDB do geobr, após quase 3,5 minutos de execução. A hipótese mais provável (não confirmada em profundidade) é que a função tenta processar/baixar a malha de setores censitários em resolução total para todo o Brasil (centenas de milhares de setores) antes de filtrar pelo município solicitado, esgotando a memória disponível.

**Segunda tentativa, com `simplified=True` (padrão da função):**

Funcionou: **1.554 setores censitários** retornados para São José dos Campos, em **41,73 s**, arquivo salvo como GeoJSON com **1.654.285 bytes (~1,58 MB)**.

Não foram necessários parâmetros extras além de `year=2022` e `code_tract=3549904` — mas o parâmetro `simplified` teve que ser deixado no valor padrão (`True`) para a chamada não estourar memória neste ambiente.

**Colunas retornadas por `read_census_tract`:**

| Coluna | Exemplo |
|---|---|
| `code_tract` | `354990400000123` (código do setor, 15 dígitos) |
| `code_muni` | `3549904.0` |
| `name_muni` | `São José dos Campos` |
| `code_neighborhood` | `3549904009` |
| `name_neighborhood` | `Setor Socioeconômico 03` |
| `code_district` | `354990405.0` |
| `name_district` | `São José dos Campos` (também aparecem `Eugênio de Melo`, `São Francisco Xavier` — distritos do município) |
| `code_subdistrict` | (presente) |
| `name_subdistrict` | `None` (nulo) |
| `zone` | `Urbana` / `Rural` |
| `code_state`, `abbrev_state`, `name_state`, `code_region`, `name_region`, `year` | mesmos de `read_municipality` |
| `geometry` | polígono do setor censitário |

**Achado importante sobre granularidade "bairro":** existe uma coluna chamada `name_neighborhood`, o que sugere nível de bairro. Porém, ao inspecionar os valores reais, **todos os 35 valores distintos de `code_neighborhood`/`name_neighborhood` em São José dos Campos são rotulados como `"Setor Socioeconômico NN"`** (NN = número de 01 a 35), e **não** como nomes de bairro coloquiais (ex. não aparece "Vila Ema", "Jardim Satélite", etc.). Ou seja, essa coluna representa uma divisão administrativa/estatística própria do Censo do IBGE ("setor socioeconômico"), não o bairro do dia a dia da cidade. Adicionalmente, 66 dos 1.554 setores (4,2%) têm `name_neighborhood` nulo (provavelmente as zonas rurais), e a coluna `name_subdistrict` está 100% nula para este município. `name_district` traz nomes reais e utilizáveis (distritos administrativos do município), uma granularidade intermediária entre município e setor censitário.

### A.4 — Simplificação de geometria (3 tolerâncias)

Malha usada: municípios de SP (`simplified=False`), CRS EPSG:4674 (graus decimais). `.simplify(tolerance=X, preserve_topology=True)` aplicado independentemente a cada polígono.

**Área da união (`unary_union`) de todos os 645 polígonos, antes e depois:**

| Tolerância (graus) | Tempo | Tamanho GeoJSON | Área da união (graus²) | Δ área vs. original | Geometria válida (`is_valid`) |
|---|---|---|---|---|---|
| (original, sem simplificar) | — | 32.350.309 bytes | 21,7534158644 | — | True |
| 0,0001 | 1,206 s | 17.289.314 bytes | 21,7531086529 | −0,001412% | True |
| 0,001 | 1,014 s | 3.662.180 bytes | 21,7430412916 | −0,047692% | True |
| 0,01 | 0,774 s | 659.207 bytes | 21,5114437234 | −1,112341% | True |

**Teste mais preciso — soma das áreas individuais vs. área da união** (esta diferença é, por definição matemática, sempre ≥ 0, e mede especificamente sobreposição entre polígonos, não apenas encolhimento do contorno externo):

| Tolerância | Soma áreas individuais | Área da união | Diferença (= sobreposição) |
|---|---|---|---|
| original | 21,7534158644 | 21,7534158644 | **0,0000000000** (partição perfeita, sem sobreposição nem lacuna) |
| 0,0001 | 21,7534358533 | 21,7531086529 | 0,0003272005 |
| 0,001 | 21,7540212267 | 21,7430412916 | 0,0109799351 |
| 0,01 | 21,7485438046 | 21,5114437234 | 0,2371000813 |

Antes da simplificação, a soma das áreas individuais é **exatamente igual** à área da união (diferença = 0) — ou seja, os municípios formam uma partição perfeita do espaço, sem sobreposição nem lacuna nas fronteiras compartilhadas. Após simplificar (em qualquer das 3 tolerâncias testadas, inclusive a mais suave, 0,0001), essa diferença deixa de ser zero e **cresce com a tolerância** — isso prova matematicamente que **sobreposições** (não lacunas) aparecem entre polígonos vizinhos quando cada um é simplificado de forma independente.

**Confirmação direta e visual, em um par específico de vizinhos** (São José dos Campos × Caçapava, municípios que se tocam):

| | `touches()` | `overlaps()` | Área de interseção |
|---|---|---|---|
| Antes da simplificação | True | False | 0,0 (fronteira perfeita, sem sobreposição) |
| Depois, tol=0,0001 | False | **True** | 0,00000063 |
| Depois, tol=0,001 | False | **True** | 0,00000595 |
| Depois, tol=0,01 | False | **True** | 0,00001058 |

Conclusão factual: simplificar cada polígono de forma independente (como no código testado) **introduz sobreposições reais e mensuráveis entre municípios vizinhos**, crescentes com a tolerância, em qualquer dos 3 níveis testados — mesmo o mais conservador (0,0001 graus). Isso não foi corrigido nem contornado neste teste (nenhuma simplificação "topológica conjunta" foi tentada); é reportado como um fato a considerar caso o pipeline do TCC precise de fronteiras exatas entre municípios vizinhos (ex. para não contar área duas vezes num agente que cruza fronteira).

### A.5 — Confirmação dos 3 municípios do TCC

| Município | Código usado | Encontrado na malha do geobr? | Nome retornado | UF real (não SP nem MG) |
|---|---|---|---|---|
| São José dos Campos | 3549904 | Sim (na malha de SP) | São José dos Campos | SP |
| Ouro Preto | 3146107 | Sim (na malha de MG) | Ouro Preto | MG |
| Resende | 3304201 | Sim (na malha de RJ) | Resende | **RJ** |

**Atenção:** a Parte A, item 1, pediu explicitamente para carregar apenas as malhas de SP e MG — mas **Resende fica no Rio de Janeiro (RJ)**, não em SP nem em MG (os dois primeiros dígitos do código, "33", correspondem ao RJ). Para confirmar Resende, foi necessário carregar adicionalmente a malha de RJ (92 municípios). Os três códigos batem exatamente com os nomes esperados.

---

## PARTE B — Data Commons (timebox de 30 minutos)

**Pacote instalado:** `datacommons-client==2.1.6`. **Efeito colateral observado:** essa instalação atualizou o pacote `requests` do ambiente Python global de `2.31.0` para `2.34.2` — como este é um ambiente Python compartilhado (não uma venv isolada) e há outras investigações rodando em paralelo nesta mesma sessão (worktrees `infodengue/` e `sinan/`), essa atualização de dependência pode ter efeitos colaterais nelas. Isso não foi revertido nem investigado mais a fundo (fora do escopo desta tarefa).

### B.1 — Data Commons (instância padrão, `datacommons.org`)

Tentativa de consulta básica (`observations_dataframe`) para variáveis relacionadas a dengue/saúde para um município brasileiro:

```
DCAuthenticationError('Authentication failed. Please check your API key.')
```

Este é o erro literal. **A API pública do Data Commons (instância padrão do Google) exige uma API key para QUALQUER consulta**, mesmo as mais básicas — não foi possível prosseguir sem registrar uma (processo externo, fora do escopo desta sessão). Portanto: **não foi possível determinar** se dados de dengue/saúde para municípios brasileiros existem nesta instância, pois o bloqueio ocorre antes de qualquer consulta de conteúdo.

### B.2 — brazildatacommons.com.br

| Teste | Resultado |
|---|---|
| `GET https://brazildatacommons.com.br` | Status 200. Site existe, título "Brazil Data Commons". |
| `GET https://www.brazildatacommons.com.br` (com "www") | Status 525 (erro de handshake SSL/Cloudflare) — subdomínio "www" não funciona corretamente. |
| `GET https://brazildatacommons.com.br/api` | Status 404. |
| `GET https://brazildatacommons.com.br/api/place/resolve?name=...` (tentativa de endpoint de busca) | Status 404. |

O site menciona genericamente "DataSUS" entre suas fontes de dados, mas **não há nenhuma menção a "SINAN" ou "dengue"** na página inicial.

**Teste via `datacommons_client` apontando para esta instância** (`DataCommonsClient(dc_instance='brazildatacommons.com.br')`, sem API key):

- Não houve erro de autenticação (diferente da instância padrão do Google) — a consulta é aceita sem chave.
- Consulta de uma variável de teste conhecida e universal (`Count_Person`, população) para `country/BRA`: **funcionou**, retornou 6 linhas com valores plausíveis de população do Brasil (ex. 211.998.573 em 2024).
- A mesma variável (`Count_Person`) para as entidades de município tentadas (`geoId/br3549904` e `geoId/3549904`, referentes a São José dos Campos): **retornou 0 linhas** em ambos os formatos de DCID testados.
- Uma variável específica de dengue (`Count_MedicalConditionIncident_Dengue`, nome inventado por hipótese/tentativa, não confirmado como existente) também retornou 0 linhas para essas mesmas entidades.

**Não foi possível determinar**, dentro do timebox de 30 minutos, se a ausência de dados a nível de município se deve a (a) esta instância realmente não ter dados abaixo do nível de país, ou (b) o formato de DCID usado para municípios brasileiros estar incorreto (não foi encontrado, no tempo disponível, o formato correto de identificador de município nesta instância — o endpoint de busca/resolução testado retornou 404).

### B.3 — Conclusão objetiva da Parte B

**O Data Commons (nem a instância padrão do Google, nem a Brazil Data Commons) não demonstrou, dentro do tempo investigado, acrescentar nada de útil e comprovado ao pipeline já formado por geobr (malha geográfica) + InfoDengue (série de casos por município) + pysus/SINAN (microdados).** A instância padrão está bloqueada por exigência de API key não obtida; a instância brasileira respondeu sem exigir chave, mas não devolveu nenhum dado a nível municipal nos testes realizados, e nenhuma referência a dengue/SINAN foi encontrada em sua documentação de superfície. Não é possível descartar que dados úteis existam ali sob um formato de identificador diferente do testado, mas isso não foi encontrado dentro do timebox — não estou inflando o valor da ferramenta para justificar o tempo gasto: o resultado líquido observado é "nenhum dado utilizável obtido".

---

## Resumo executivo

| Pergunta | Resposta |
|---|---|
| geobr serve como fonte de malha geográfica? | **Sim**, para nível de município (código IBGE 7 dígitos, mesmo formato do geocode do InfoDengue) e para setores censitários (funciona com `simplified=True`; `simplified=False` estourou memória). |
| geobr tem nível de bairro real? | Tem uma função `read_neighborhood` (não testada em profundidade aqui) e uma coluna `name_neighborhood` em `read_census_tract`, mas esta última contém "Setor Socioeconômico NN" — nomenclatura censitária/estatística, não bairros coloquiais. |
| Simplificar geometria é seguro? | Não sem cuidado: introduz sobreposições reais entre municípios vizinhos em qualquer tolerância testada (mesmo a mais suave). |
| Data Commons acrescenta algo? | **Não, comprovadamente, dentro do tempo investigado.** Instância padrão bloqueada por API key; instância brasileira sem dados municipais nos testes realizados. |

---

## Código completo usado

```python
# ============================================================
# Instalação
# ============================================================
# pip install geobr
# pip install datacommons-client

# ============================================================
# PARTE A.1 e A.2 — malha de municípios de SP e MG
# ============================================================
import geobr, time, os, json
import geopandas as gpd

results = {}
for uf_code, uf_name in [(35, "SP"), (31, "MG")]:
    t0 = time.time()
    gdf = geobr.read_municipality(year=2022, code_muni=uf_code, simplified=False, show_progress=False)
    dt = time.time() - t0
    mem = gdf.memory_usage(deep=True).sum()

    geojson_path = f"municipios_{uf_name}.geojson"
    parquet_path = f"municipios_{uf_name}.parquet"
    gdf.to_file(geojson_path, driver="GeoJSON")
    gdf.to_parquet(parquet_path)

    results[uf_name] = {
        "n_poligonos": len(gdf), "crs": str(gdf.crs), "tempo_carga_s": round(dt, 3),
        "memoria_bytes": int(mem), "colunas": list(gdf.columns),
        "geojson_bytes": os.path.getsize(geojson_path),
        "parquet_bytes": os.path.getsize(parquet_path),
        "dtypes": {c: str(gdf[c].dtype) for c in gdf.columns},
    }
    print(uf_name, results[uf_name])

# ============================================================
# A.3 — census tract
# ============================================================
# Falhou com simplified=False:
try:
    gdf = geobr.read_census_tract(year=2022, code_tract=3549904, simplified=False, show_progress=False)
except Exception as e:
    print("ERRO:", repr(e))  # OutOfMemoryException('Out of Memory Error: Allocation failure')

# Funcionou com simplified=True (padrão):
gdf_ct = geobr.read_census_tract(year=2022, code_tract=3549904, simplified=True, show_progress=False)
print(len(gdf_ct), list(gdf_ct.columns))
print(gdf_ct["code_neighborhood"].nunique(), gdf_ct["name_neighborhood"].dropna().unique()[:10])
print(gdf_ct["name_neighborhood"].isna().sum(), "/", len(gdf_ct), "nulos")

# ============================================================
# A.4 — simplificação e teste de sobreposição/lacuna
# ============================================================
from shapely.ops import unary_union

gdf = geobr.read_municipality(year=2022, code_muni=35, simplified=False, show_progress=False)
sum_before = gdf.geometry.area.sum()
union_before = unary_union(gdf.geometry.values).area
print("ANTES:", sum_before, union_before, sum_before - union_before)  # diferença = 0

for tol in [0.0001, 0.001, 0.01]:
    t0 = time.time()
    simp = gdf.geometry.simplify(tolerance=tol, preserve_topology=True)
    dt = time.time() - t0
    gdf_s = gdf.copy(); gdf_s["geometry"] = simp
    path = f"municipios_SP_simplify_{tol}.geojson"
    gdf_s.to_file(path, driver="GeoJSON")

    sum_after = simp.area.sum()
    union_after = unary_union(simp.values).area
    print(tol, dt, os.path.getsize(path), union_after, sum_after - union_after)

# teste direto em par de vizinhos
sjc = gdf[gdf["code_muni"] == 3549904.0].geometry.iloc[0]
neighbors = gdf[gdf.geometry.touches(sjc)]
neighbor_geom = neighbors.geometry.iloc[0]
print("ANTES:", sjc.touches(neighbor_geom), sjc.overlaps(neighbor_geom), sjc.intersection(neighbor_geom).area)
for tol in [0.0001, 0.001, 0.01]:
    sjc_s = sjc.simplify(tol, preserve_topology=True)
    nb_s = neighbor_geom.simplify(tol, preserve_topology=True)
    inter = sjc_s.intersection(nb_s)
    print(tol, sjc_s.touches(nb_s), sjc_s.overlaps(nb_s), inter.area)

# ============================================================
# A.5 — confirmação dos 3 municípios (SJC/SP, Ouro Preto/MG, Resende/RJ)
# ============================================================
gdf_mg = geobr.read_municipality(year=2022, code_muni=31, simplified=False, show_progress=False)
gdf_rj = geobr.read_municipality(year=2022, code_muni=33, simplified=False, show_progress=False)
print(gdf_mg[gdf_mg["code_muni"] == 3146107.0]["name_muni"].tolist())  # Ouro Preto
print(gdf_rj[gdf_rj["code_muni"] == 3304201.0]["name_muni"].tolist())  # Resende

# ============================================================
# PARTE B — Data Commons
# ============================================================
from datacommons_client.client import DataCommonsClient

# Instância padrão (Google) — bloqueada sem API key
client = DataCommonsClient()
try:
    df = client.observations_dataframe(
        variable_dcids=["Count_MedicalConditionIncident_Dengue"],
        date="latest", entity_dcids=["brazil/geoId/3549904"],
    )
except Exception as e:
    print("ERRO:", repr(e))  # DCAuthenticationError('Authentication failed. Please check your API key.')

# Brazil Data Commons — sem exigir API key, mas sem dado municipal encontrado
client_br = DataCommonsClient(dc_instance="brazildatacommons.com.br")
df_country = client_br.observations_dataframe(
    variable_dcids=["Count_Person"], date="latest", entity_dcids=["country/BRA"]
)
print(len(df_country))  # 6 linhas, dado real de população do Brasil

df_muni = client_br.observations_dataframe(
    variable_dcids=["Count_Person"], date="latest", entity_dcids=["geoId/br3549904"]
)
print(len(df_muni))  # 0 linhas

import requests
for url in ["https://brazildatacommons.com.br", "https://brazildatacommons.com.br/api"]:
    r = requests.get(url, timeout=15)
    print(url, r.status_code)
```
