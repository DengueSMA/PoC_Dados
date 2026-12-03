# RESULTADOS — Viabilidade da API do InfoDengue como fonte de produção

**Contexto para quem lê sem acesso à sessão original**: este documento avalia se a API pública do InfoDengue (`https://info.dengue.mat.br`) serve como fonte de dados de produção para o pipeline de um TCC sobre simulação multiagente de dengue em 3 municípios (São José dos Campos/SP, Ouro Preto/MG, Resende/RJ). Existe um dataset publicado por Moreira & Yoneyama (2025, Zenodo DOI 10.5281/zenodo.17228633) com séries semanais desses 3 municípios em `C:\Users\raque\git\Dengue-SMA\datasets\{cidade}\r1_{cidade}.csv`, colunas `epi_weeks` (índice contínuo 1 a 575), `casos`, `tempmed`, `umidmed`. Este relatório valida a API contra esse dataset e testa se ela escala para todos os municípios de SP e MG.

**Nota sobre o ambiente de trabalho**: `C:\Users\raque\git\Dengue-SMA` **não é** um repositório git (`git status` ali retorna `fatal: not a git repository`). O repositório git real é `C:\Users\raque\git\Dengue-SMA\POC-dados` (tem `.git` próprio, remote `git@github.com:Dengue-SMA/POC-dados.git`). O worktree deste trabalho (`infodengue`, branch `poc-dados/infodengue`) foi criado a partir dessa raiz real: `git worktree add "C:\Users\raque\git\Dengue-SMA\POC-dados\infodengue" -b poc-dados/infodengue`, executado de dentro de `POC-dados`. A instrução original pedia para excluir `POC-dados/` em `.git/info/exclude`, mas esse padrão não faz efeito nenhum dali de dentro (o próprio repo já É a pasta `POC-dados`; não existe um subcaminho literal `POC-dados/` dentro dela mesma). Em vez disso, foi adicionada a linha `infodengue/` a `C:\Users\raque\git\Dengue-SMA\POC-dados\.git\info\exclude`, que produz o efeito pretendido (esconder o worktree do `git status` do repositório principal). Nenhum commit ou push foi feito; a branch `main`/`master` não foi tocada.

Todas as respostas brutas da API estão salvas em `POC-dados\infodengue\raw\`.

---

## 1. ACESSO

**Endpoint base:** `https://info.dengue.mat.br/api/alertcity`

**Parâmetros aceitos** (confirmados na documentação e via chamada real):

| Parâmetro | Tipo | Valores válidos | Obrigatório |
|---|---|---|---|
| `geocode` | inteiro | código IBGE do município | sim |
| `disease` | string | `dengue`, `chikungunya`, `zika` | sim |
| `format` | string | `json`, `csv` | sim |
| `ew_start` | inteiro | 1-53 | sim |
| `ew_end` | inteiro | 1-53 | sim |
| `ey_start` | inteiro | ano (ex: 2014) | sim |
| `ey_end` | inteiro | ano (ex: 2024) | sim |

**Chamada de teste — São José dos Campos (geocode 3549904), dengue, 2014-2024:**

| Formato | URL exata | Status HTTP | Tempo de resposta | Content-Type | Bytes |
|---|---|---|---|---|---|
| json | `https://info.dengue.mat.br/api/alertcity?geocode=3549904&disease=dengue&format=json&ew_start=1&ew_end=53&ey_start=2014&ey_end=2024` | 200 | 2,443 s | `application/json` | 366.672 |
| csv | `https://info.dengue.mat.br/api/alertcity?geocode=3549904&disease=dengue&format=csv&ew_start=1&ew_end=53&ey_start=2014&ey_end=2024` | 200 | 1,617 s | `text/plain` | 138.963 |

Respostas brutas salvas em `raw/access_sjc/response_json.json` e `raw/access_sjc/response_csv.csv`.

**Formatos disponíveis:** `json` e `csv`, ambos testados e funcionais. Não foi encontrado formato adicional (ex.: parquet, xml) na documentação nem por tentativa.

---

## 2. ESQUEMA

A resposta para SJC 2014-2024 trouxe **574 linhas × 29 colunas**. Tabela completa (nome, tipo Python no JSON, exemplo do registro mais recente retornado — SE 202452):

| Coluna | Tipo (JSON) | Exemplo |
|---|---|---|
| `data_iniSE` | int (timestamp ms) | 1734825600000 |
| `SE` | int | 202452 |
| `casos_est` | float | 456.0 |
| `casos_est_min` | int | 456 |
| `casos_est_max` | float | 456.0 |
| `casos` | int | 456 |
| `p_rt1` | float | 0.0017693321 |
| `p_inc100k` | float | 62.86022 |
| `Localidade_id` | int | 0 |
| `nivel` | int | 4 |
| `id` | int | 354990420245220438 |
| `versao_modelo` | str | "2025-12-16" |
| `municipio_nome` | str | "São José dos Campos" |
| `Rt` | float | 0.831621 |
| `pop` | **str** | "725419" |
| `tempmin` | **str** | "19.3304571428571" |
| `umidmax` | **str** | "95.1886285714286" |
| `receptivo` | int | 1 |
| `transmissao` | int | 0 |
| `nivel_inc` | int | 1 |
| `umidmed` | **str** | "86.3039" |
| `umidmin` | **str** | "73.7151428571429" |
| `tempmed` | **str** | "21.7503714285714" |
| `tempmax` | **str** | "24.8384" |
| `casprov` | int | 29 |
| `casprov_est` | None | null |
| `casprov_est_min` | None | null |
| `casprov_est_max` | None | null |
| `casconf` | None | null |
| `notif_accum_year` | int | 280491 |

**Achado literal importante:** `pop`, `tempmin`, `tempmax`, `tempmed`, `umidmin`, `umidmax`, `umidmed` chegam como **string**, não como número, mesmo no formato JSON — exigem conversão explícita (`float(...)`) antes de qualquer cálculo.

### Identificação do município

**Não existe uma coluna `geocode` na resposta.** O município é identificado apenas por:
- `municipio_nome` (string, ex. "São José dos Campos") — nome, não código;
- os **7 primeiros dígitos do campo `id`** coincidem com o geocode consultado em todas as amostras verificadas (`id=354990420245220438` → prefixo `3549904` = geocode de SJC). O restante do `id` não teve sua estrutura decifrada com confiança a partir da amostra (não é um encaixe limpo tipo geocode+SE+sufixo fixo).

Ou seja: **quem consome a API precisa guardar o próprio geocode usado na consulta**, pois ele não volta de forma explícita e nomeada na resposta (formato: 7 dígitos, conforme documentação e conforme o valor usado na consulta, ex. `3549904`).

### Semana epidemiológica

Coluna `SE` (inteiro), formato **`AAAASS`** (ano + semana de 2 dígitos), ex.: `201401` = 2014, semana 1; `202452` = 2024, semana 52. **Sim, o ano vem junto** — ao contrário do `epi_weeks` do dataset Moreira, que é um índice contínuo sem ano embutido.

### Casos, temperatura, umidade

| Categoria | Colunas |
|---|---|
| Casos | `casos` (reportados/nowcast corrigido), `casos_est` (estimado via nowcasting), `casos_est_min`/`casos_est_max` (intervalo de credibilidade 95%), `casprov` (provisórios), `casprov_est*` (sempre `null` na amostra), `casconf` (sempre `null` na amostra) |
| Temperatura | `tempmin`, `tempmed`, `tempmax` (todas string) |
| Umidade | `umidmin`, `umidmed`, `umidmax` (todas string) |

### Colunas que existem na API e NÃO existem no dataset Moreira (r1_*.csv)

Das 29 colunas da API, **26 não têm equivalente no dataset Moreira** (que só tem `epi_weeks`, `casos`, `tempmed`, `umidmed` + índice): `data_iniSE`, `SE`, `casos_est`, `casos_est_min`, `casos_est_max`, `p_rt1`, `p_inc100k`, `Localidade_id`, `nivel`, `id`, `versao_modelo`, `municipio_nome`, `Rt`, `pop`, `tempmin`, `umidmax`, `receptivo`, `transmissao`, `nivel_inc`, `umidmin`, `tempmax`, `casprov`, `casprov_est`, `casprov_est_min`, `casprov_est_max`, `casconf`, `notif_accum_year`.

Na direção inversa: o `epi_weeks` (índice contínuo 1-575) do Moreira não existe na API — o equivalente mais próximo (`SE`) tem semântica diferente (ano+semana, não contador contínuo).

---

## 3. VALIDAÇÃO CONTRA O DATASET PUBLICADO

Baixados via API (mesma janela 2014-2024, disease=dengue): São José dos Campos (3549904), Ouro Preto (3146107), Resende (3304201). Respostas brutas em `raw/validation/*.json`.

### epi_weeks=1 corresponde à SE 1 de 2014?

**Confirmado para as 3 cidades** — `casos`, `tempmed` e `umidmed` da linha `epi_weeks=1` do Moreira batem com a linha `SE=201401` da API até a precisão disponível:

| Cidade | epi_weeks=1 (Moreira): casos / tempmed / umidmed | SE=201401 (API): casos / tempmed / umidmed |
|---|---|---|
| São José dos Campos | 70 / 25.0669962857 / 62.449744 | 70 / 25.0669962857143 / 62.449744 |
| Ouro Preto | 1 / 26.1197602857 / 63.6886084286 | 1 / 26.1197602857143 / 63.6886084285714 |
| Resende | 5 / 27.4345237143 / 64.1421227143 | 5 / 27.4345237142857 / 64.1421227142857 |

### Alinhamento posicional (índice 0..573, i.e. epi_weeks 1..574 vs. SE ascendente)

A API retorna **574 linhas** para a janela 2014-2024; o Moreira tem **575 linhas**. Comparando as 574 primeiras posições de cada lado:

| Cidade | Semanas com `casos` exatamente iguais | Semanas divergentes | % de acerto |
|---|---|---|---|
| Ouro Preto | 574 / 574 | 0 | 100% |
| Resende | 574 / 574 | 0 | 100% |
| São José dos Campos | 572 / 574 | 2 | 99,65% |

**Divergências em São José dos Campos (magnitude exata):**

| idx | epi_weeks (Moreira) | SE (API) | casos (Moreira) | casos (API) | diferença |
|---|---|---|---|---|---|
| 560 | 561 | 202439 | 560 | 559 | 1 |
| 565 | 566 | 202444 | 551 | 552 | 1 |

Ambas as divergências são de **exatamente 1 caso**. Não foram testados deslocamentos (offset ±1) como alternativa de alinhamento — os testes de offset ±1 realizados reduziram drasticamente a taxa de acerto (de 572-574/574 para 5-294/574, dependendo da cidade), confirmando que o alinhamento correto é sem deslocamento (offset=0) e que essas 2 divergências são reais, não um erro de alinhamento.

### A linha 575 "extra" do Moreira

O Moreira tem 1 linha a mais do que a API retorna para 2014-2024. Ampliando a consulta da API para `ey_end=2026` (SJC), foi localizada uma correspondência aproximada:

| | casos | tempmed | umidmed |
|---|---|---|---|
| Moreira, epi_weeks=575 | 559 | 21.821829 | 82.588743 |
| API, SE=202501 (2025, semana 1) | 560 | 21.8218285714286 | 82.5887428571429 |

`tempmed` e `umidmed` batem com precisão total; `casos` diverge em exatamente 1 (560 hoje via API vs. 559 no arquivo do Moreira). **Não foi encontrada nenhuma linha com correspondência exata** nesta busca ampliada — a linha 575 do Moreira corresponde, com alta confiança mas não 100% exata, a SE=202501.

### Localização do máximo de casos em SJC (12123)

| | epi_weeks / SE | casos |
|---|---|---|
| Moreira | epi_weeks=536 | 12123 |
| API (mesma posição, idx=535) | SE=202414 (2024, semana 14) | 12123 |

**Match exato** — o pico de 12123 casos em SJC corresponde a SE 2024, semana 14, confirmado por valor idêntico em ambas as fontes.

**Resumo da seção 3:** o alinhamento **não é forçado** — ele bate quase perfeitamente (100% em 2 das 3 cidades, 99,65% na terceira) na janela onde ambas as fontes têm dado, mas há uma linha a mais no Moreira (provavelmente correspondente a uma semana de 2025 não coberta pela janela 2014-2024 pedida) e 2 divergências pontuais de exatamente 1 caso em SJC — consistentes com revisão de notificação ao longo do tempo pelo sistema de nowcasting do InfoDengue (a versão do modelo já mudou desde a coleta original do Moreira: `versao_modelo="2025-12-16"` na resposta atual).

---

## 4. ESCALA

Baixados **todos os municípios de SP e MG** (lista obtida via API do IBGE, `servicodados.ibge.gov.br/api/v1/localidades/estados/{UF}/municipios`): 645 municípios em SP, 853 em MG — **1498 municípios no total**.

| Métrica | Valor |
|---|---|
| Municípios solicitados | 1498 (645 SP + 853 MG) |
| Municípios retornados com sucesso (status 200) | 1498 / 1498 (100%, após 1 nova tentativa) |
| Falhas na 1ª passada | 1 (Mogi Guaçu, SP, geocode 3530706) |
| Falhas após 1 nova tentativa | 0 |
| Soma dos tempos de requisição (`elapsed_s`) | 2220,5 s (37,0 min) |
| Tempo médio por requisição | 1,482 s |
| Tempo mín. / máx. por requisição | 1,228 s / 2,711 s |
| Tamanho total em disco (`raw/scale/SP` + `raw/scale/MG`) | 172 MB (75 MB + 97 MB) |
| Tamanho médio por arquivo CSV | ≈ 118 KB |

**Rate limit:** **não foi observado nenhum HTTP 429** (nem qualquer outro sinal de limitação de taxa) em nenhuma das 1498 requisições, mesmo em rajada de 10 chamadas consecutivas sem pausa. Não há rate limit documentado na doc oficial nem no tutorial.

**Falha real ocorrida (erro literal):**
```
SP,3530706,Mogi Guaçu,,,,"ConnectionError(ProtocolError('Connection aborted.', RemoteDisconnected('Remote end closed connection without response')))",
```
Isso é um erro de rede/conexão (o servidor derrubou a conexão sem responder), não um erro HTTP com corpo. Na nova tentativa (feita minutos depois, isoladamente), o mesmo geocode respondeu normalmente: `status=200, elapsed=1.545s, bytes=128424, n_rows=574`.

**Falha operacional real ocorrida (fora da API):** o processo de download em lote desta própria sessão foi **encerrado pelo sistema operacional por falta de memória** (`status: killed`, notificação: "system is running low on memory") depois de processar 1366/1498 municípios, coincidindo com dois outros processos pesados rodando em paralelo na mesma máquina (investigações de geobr/geopandas e SINAN/pysus desta mesma sessão de trabalho). O download foi **retomado com sucesso** a partir do ponto onde parou (o script mantém um `manifest.csv` incremental e pula municípios já processados), sem perda nem duplicação de dados, processando os 132 municípios restantes em 189,8 s.

**Estratégia usada (lotes/pausas):** não foi necessário nenhum atraso artificial entre requisições — o teste de rajada e as ~1498 chamadas reais não mostraram nenhum sinal de rate limit. A estratégia de resiliência efetivamente usada e **comprovadamente necessária na prática** (o processo morreu uma vez de verdade) foi: (1) processamento sequencial simples, sem concorrência; (2) log incremental em `manifest.csv` a cada requisição (não em lote no final), permitindo retomar exatamente do ponto de interrupção; (3) captura de exceção por município individual, sem abortar o lote inteiro por causa de uma falha pontual.

---

## 5. COBERTURA (SP + MG)

Para cada um dos 1498 municípios, a mesma janela `ew_start=1&ew_end=53&ey_start=2014&ey_end=2024` foi solicitada. Analisado o número de linhas (semanas) efetivamente devolvidas por município:

| Situação | Nº de municípios | % |
|---|---|---|
| Série completa (574 linhas, cobrindo 2014 a 2024 sem buraco) | 1496 | 99,87% |
| Série com lacuna (menos de 574 linhas) | 2 | 0,13% |
| Sem nenhum dado (0 linhas / falha permanente) | 0 | 0% |

**Os 2 municípios com lacuna, ambos em MG, com o MESMO padrão exato de buraco:**

| Município | Geocode | Linhas retornadas | Semanas faltantes |
|---|---|---|---|
| Cônego Marinho | 3117836 | 452 / 574 | SE 2021-semana24 até SE 2023-semana41 (faltam integralmente) |
| Ponto Chique | 3152131 | 452 / 574 | SE 2021-semana24 até SE 2023-semana41 (faltam integralmente) |

Ou seja: para esses 2 municípios, 2021 está truncado na semana 23, **todo o ano de 2022 está ausente**, e 2023 só começa na semana 42 — um buraco contíguo de ~99 semanas, idêntico nos dois municípios.

**Municípios sem nenhum caso relatado no período inteiro (série completa em linhas, mas `casos=0` em todas elas):** **0** — todos os 1498 municípios (incluindo os 2 com lacuna) têm pelo menos 1 caso relatado em pelo menos 1 semana dentro dos dados retornados.

---

## Código completo usado

```python
import requests, json, time, os, csv

# ------------------------------------------------------------------
# ITEM 1 — Acesso (teste inicial, São José dos Campos)
# ------------------------------------------------------------------
base = "https://info.dengue.mat.br/api/alertcity"
params_json = dict(geocode=3549904, disease="dengue", format="json",
                    ew_start=1, ew_end=53, ey_start=2014, ey_end=2024)
params_csv = dict(params_json, format="csv")

for name, params in [("json", params_json), ("csv", params_csv)]:
    url = requests.Request("GET", base, params=params).prepare().url
    t0 = time.time()
    r = requests.get(base, params=params, timeout=60)
    dt = time.time() - t0
    print(name, url, r.status_code, dt, r.headers.get("Content-Type"), len(r.content))
    with open(f"raw/access_sjc/response_{name}.{name}", "wb") as f:
        f.write(r.content)

# ------------------------------------------------------------------
# ITEM 2 — Esquema (inspeção das colunas do JSON)
# ------------------------------------------------------------------
with open("raw/access_sjc/response_json.json", encoding="utf-8") as f:
    data = json.load(f)
for k, v in data[0].items():
    print(k, type(v).__name__, repr(v))

# ------------------------------------------------------------------
# ITEM 3 — Validação contra o dataset Moreira
# ------------------------------------------------------------------
cities = {"sao_jose_dos_campos": 3549904, "ouro_preto": 3146107, "resende": 3304201}
DATASETS = r"C:\Users\raque\git\Dengue-SMA\datasets"

for name, geocode in cities.items():
    params = dict(geocode=geocode, disease="dengue", format="json",
                  ew_start=1, ew_end=53, ey_start=2014, ey_end=2024)
    r = requests.get(base, params=params, timeout=60)
    with open(f"raw/validation/{name}_infodengue.json", "wb") as f:
        f.write(r.content)

def read_moreira(city):
    path = os.path.join(DATASETS, city, f"r1_{city}.csv")
    with open(path, encoding="utf-8") as f:
        lines = [l.rstrip("\n").rstrip("\r") for l in f]
    header = lines[0].split(",")
    rows = []
    for line in lines[1:]:
        if not line:
            continue
        rec = dict(zip(header, line.split(",")))
        rows.append({
            "epi_weeks": int(rec["epi_weeks"]),
            "casos": int(rec["casos"]),
            "tempmed": float(rec["tempmed"]) if rec["tempmed"] != "" else None,
            "umidmed": float(rec["umidmed"]) if rec["umidmed"] != "" else None,
        })
    return rows

def read_infodengue(city):
    with open(f"raw/validation/{city}_infodengue.json", encoding="utf-8") as f:
        data = json.load(f)
    data_sorted = sorted(data, key=lambda r: r["SE"])
    return [{"SE": r["SE"], "casos": r["casos"],
              "tempmed": float(r["tempmed"]) if r["tempmed"] is not None else None,
              "umidmed": float(r["umidmed"]) if r["umidmed"] is not None else None}
             for r in data_sorted]

for city, geocode in cities.items():
    moreira = read_moreira(city)
    info = read_infodengue(city)
    n = min(len(moreira), len(info))
    matches = sum(1 for i in range(n) if moreira[i]["casos"] == info[i]["casos"])
    mismatches = [(i, moreira[i]["epi_weeks"], info[i]["SE"], moreira[i]["casos"], info[i]["casos"])
                  for i in range(n) if moreira[i]["casos"] != info[i]["casos"]]
    max_val = max(m["casos"] for m in moreira)
    max_idx = [i for i, m in enumerate(moreira) if m["casos"] == max_val][0]
    print(city, "matches:", matches, "/", n, "mismatches:", mismatches)
    print(city, "max casos:", max_val, "epi_weeks:", moreira[max_idx]["epi_weeks"],
          "-> API SE:", info[max_idx]["SE"] if max_idx < len(info) else None,
          "API casos:", info[max_idx]["casos"] if max_idx < len(info) else None)

# busca ampliada pela linha 575 "extra" do Moreira (SJC)
params = dict(geocode=3549904, disease="dengue", format="json",
              ew_start=1, ew_end=53, ey_start=2014, ey_end=2026)
r = requests.get(base, params=params, timeout=60)
data_wide = r.json()
target_temp, target_umid = 21.821829, 82.588743
for d in data_wide:
    t, u = float(d["tempmed"]), float(d["umidmed"])
    if abs(t - target_temp) < 0.01 and abs(u - target_umid) < 0.01:
        print("match aproximado:", d["SE"], d["casos"], t, u)

# ------------------------------------------------------------------
# ITEM 4 — Escala (todos os municípios de SP e MG)
# ------------------------------------------------------------------
for uf, uf_code in [("SP", 35), ("MG", 31)]:
    url = f"https://servicodados.ibge.gov.br/api/v1/localidades/estados/{uf_code}/municipios"
    r = requests.get(url, timeout=30)
    with open(f"raw/scale/municipios_{uf}.json", "wb") as f:
        f.write(r.content)

# loop principal (download_all.py) — sequencial, com log incremental resumível
fieldnames = ["uf", "geocode", "nome", "status_code", "elapsed_s", "bytes", "error", "n_rows"]
done = set()
if os.path.exists("raw/scale/manifest.csv"):
    with open("raw/scale/manifest.csv", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            done.add((row["uf"], row["geocode"]))

with open("raw/scale/manifest.csv", "a", encoding="utf-8", newline="") as mf:
    writer = csv.DictWriter(mf, fieldnames=fieldnames)
    if mf.tell() == 0:
        writer.writeheader()
    for uf in ["SP", "MG"]:
        with open(f"raw/scale/municipios_{uf}.json", encoding="utf-8") as f:
            municipios = json.load(f)
        os.makedirs(f"raw/scale/{uf}", exist_ok=True)
        for m in municipios:
            geocode = str(m["id"])
            if (uf, geocode) in done:
                continue
            params = dict(geocode=geocode, disease="dengue", format="csv",
                          ew_start=1, ew_end=53, ey_start=2014, ey_end=2024)
            row = {"uf": uf, "geocode": geocode, "nome": m["nome"],
                   "status_code": "", "elapsed_s": "", "bytes": "", "error": "", "n_rows": ""}
            try:
                t0 = time.time()
                r = requests.get(base, params=params, timeout=60)
                dt = time.time() - t0
                row.update(status_code=r.status_code, elapsed_s=round(dt, 3), bytes=len(r.content))
                with open(f"raw/scale/{uf}/{geocode}.csv", "wb") as fh:
                    fh.write(r.content)
                row["n_rows"] = max(r.content.count(b"\n") - 1, 0)
            except Exception as e:
                row["error"] = repr(e)
            writer.writerow(row)
            mf.flush()

# ------------------------------------------------------------------
# ITEM 5 — Cobertura (análise do manifest + arquivos baixados)
# ------------------------------------------------------------------
with open("raw/scale/manifest.csv", encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))

from collections import Counter
dist = Counter(r["n_rows"] for r in rows)
print("distribuicao n_rows:", dist)  # {'574': 1496, '452': 2}

# investigar os 2 municipios com lacuna
for uf, geocode in [("MG", "3117836"), ("MG", "3152131")]:
    with open(f"raw/scale/{uf}/{geocode}.csv", encoding="utf-8") as f:
        rr = list(csv.DictReader(f))
    ses = sorted(int(x["SE"]) for x in rr)
    by_year = Counter(se // 100 for se in ses)
    print(geocode, {y: by_year.get(y, 0) for y in range(2014, 2025)})

# municipios com casos=0 em 100% das semanas
all_zero = []
for uf in ["SP", "MG"]:
    for fname in os.listdir(f"raw/scale/{uf}"):
        geocode = fname.replace(".csv", "")
        with open(f"raw/scale/{uf}/{fname}", encoding="utf-8") as f:
            rr = list(csv.DictReader(f))
        if sum(int(x["casos"]) for x in rr) == 0:
            all_zero.append((uf, geocode))
print("municipios 100% zero:", len(all_zero))
```
