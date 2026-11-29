# A13 — Cascavel: casos do SINAN desde 2014, clima pela API, população por ano e deslocamento

| Campo | Valor |
|---|---|
| Etapa (Gil) | 4. Seleção e organização |
| Data | 29/11/2026 |
| Origem | Sessão de definição da proposta com a autora (TCC1, worktree `citacoes`, ADRs 0001, 0016, 0017, 0021 e 0022 em `docs/adr/`) |
| Pergunta | Com Cascavel (PR, 4104808) escolhida, que séries alimentam o simulador, com uma só definição de caso e de 2014 a 2026? |
| Fontes e ferramentas | SINAN público (contagem nacional do script 14); API de clima da Mosqlimate (com chave); API de agregados do IBGE (tabelas 202, 4709 e 6579); SIDRA (tabelas 10329 e 10331); Python com `requests` e `pandas` |
| Scripts | [`29_clima_mosqlimate_cascavel.py`](../../../scripts/29_clima_mosqlimate_cascavel.py), [`30_populacao_ibge_cascavel.py`](../../../scripts/30_populacao_ibge_cascavel.py), [`31_temporadas_cascavel.py`](../../../scripts/31_temporadas_cascavel.py), [`32_deslocamento_sidra_cascavel.py`](../../../scripts/32_deslocamento_sidra_cascavel.py) |
| Saídas | [`outputs/cascavel/`](../../../outputs/cascavel) |

## Resultado

- **Município:** Cascavel (PR). Está na trilha municipal de dengue do IMDC 2026 (15 cidades); tem 348.051
  habitantes e 581 setores, e passou nos critérios C1 a C4 da triagem (A09).
- **Casos:** passam a vir do **SINAN público**, casos prováveis por município de residência e SE de início dos sintomas,
  de 2014 a 2026. O SINAN público não tem descartados (A11, item I8), então a definição de caso é a mesma em todos os
  anos. A base do IMDC só tem casos prováveis a partir de 2020 (A11, P1); ela vira **conferência** de 2020 em diante.
- **Temporadas** (`temporadas_cascavel.csv`; epidemia = incidência acima de 300 por 100 mil e pico de pelo menos 20 por
  semana, o critério do script 16; a incidência usa a população do ano em que a temporada termina):

  | Epidêmicas | Sem epidemia | Incompletas |
  |---|---|---|
  | 2015-2016, 2018-2019, 2019-2020, 2021-2022, 2023-2024, 2024-2025 | 2014-2015, 2016-2017, 2017-2018, 2020-2021, 2022-2023 | 2013-2014 (começa em 2014) e 2025-2026 (falta o `DENGBR26`) |

  A temporada 2023-2024 teve 33.535 casos prováveis (9.210 por 100 mil), com pico de 3.367 na SE 11/2024.
- **Clima:** série **diária** de 01/01/2014 a 31/10/2026 pela API da Mosqlimate (4.687 dias, sem lacunas nem
  duplicatas), agregada em 670 semanas. A temporada 2023-2024 foi a mais quente do período (média de 21,7 °C). Isso
  resolve a pendência "obter a série até a SE 40/2026 e criar a chave da API".
- **População por ano:** Censos 2010 e 2022 e estimativas de 2014 a 2025; 2023 interpolado. O simulador ajusta a
  população de cada setor ao ano da temporada.
- **Deslocamento (Censo 2022):** de 187.406 ocupados, 84,2% trabalham em Cascavel fora de casa, 11,9% em casa e cerca
  de 3% em outro município ou país. Em relação à população total, quem trabalha em Cascavel fora de casa é cerca de
  45% (estudantes não incluídos).

## Status: mantido

Substitui a linha "Casos prováveis: Mosqlimate, base do IMDC, desde 2020" da [decisão atual](../decisao-atual.md).

## Dados brutos (fora do git)

- `data/raw/mosqlimate/clima_4104808_<ano>.json` e `data/raw/sidra/cascavel_t10329.json`, `cascavel_t10331.json`, no
  `data/raw/manifest.jsonl`.
- `data/processed/sinan_nacional_mun_se.parquet`, copiado da cópia da investigação em
  `~/Downloads/POC-dados/POC-dados-worktrees/poc-dados-investigacao/` (gerado pelo script 14).
