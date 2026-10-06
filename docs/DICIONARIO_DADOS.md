# Dicionário de dados — conjunto final para o simulador (rascunho)

Gerado por [`scripts/13_conjunto_final.py`](../scripts/13_conjunto_final.py) em
[`outputs/final/`](../outputs/final). O protótipo traz dois cenários: `sjc_municipio` (recomendado) e
`recife_bairro` (alternativa espacial). Todos os arquivos são **agregados**; nenhuma linha
corresponde a uma pessoa.

Convenções:
- Codificação UTF-8; separador `,`; ponto decimal `.`; vazio = desconhecido (≠ 0).
- Códigos IBGE como texto (setor tem 15 dígitos e não cabe com segurança em `int` de 32 bits; ler
  como `String` em Java).
- Semana epidemiológica (SE): regra do Ministério da Saúde, de domingo a sábado. A SE 1 é a semana
  que contém o primeiro sábado de janeiro com pelo menos 4 dias no ano. Os anos 2014, 2020 e 2025
  têm 53 SE.
- CRS das malhas: SIRGAS 2000 geográfico (EPSG:4674). As áreas foram calculadas em EPSG:5880.

## 1. `casos_semanais.csv` — uma linha por (cenário, unidade, SE)

| Coluna | Tipo | Unidade | Descrição | Origem |
|---|---|---|---|---|
| `cenario` | texto | — | `sjc_municipio` ou `recife_bairro` | — |
| `cod_municipio_ibge7` | texto(7) | — | código IBGE do município (7 dígitos) | IBGE |
| `tipo_unidade` | texto | — | `municipio` ou `bairro` | — |
| `cod_unidade` | texto | — | código da unidade espacial: IBGE de 7 dígitos (município) ou `CD_BAIRRO` do Censo 2022 (10 dígitos) | IBGE |
| `ano_epi` | inteiro | ano | ano epidemiológico | calendário |
| `se_epi` | inteiro | 1–53 | semana epidemiológica | calendário |
| `se_codigo` | inteiro | AAAASS | chave de junção (igual a `SE` do InfoDengue e `SEM_PRI` do SINAN) | calendário |
| `data_inicio_se` | data ISO | — | domingo que inicia a SE | calendário |
| `data_referencia` | texto | — | sempre `inicio_sintomas`: casos alocados pela SE de início dos sintomas (`SEM_PRI`) | — |
| `notificados` | inteiro | casos/semana | todas as notificações, **incluindo descartadas** | SJC: InfoDengue `casos`; Recife: portal municipal |
| `provaveis` | inteiro | casos/semana | notificações **não descartadas** (inclui inconclusivas e em investigação). **Série recomendada para calibrar e validar o SIR.** | SJC: SINAN público (residência); Recife: portal municipal |
| `confirmados` | inteiro | casos/semana | `CLASSI_FIN` ∈ {1, 2, 3, 4, 10, 11, 12} | idem |
| `confirmados_lab` | inteiro | casos/semana | confirmados com `CRITERIO = 1`; vazio no cenário Recife | SINAN |

Relações esperadas: `confirmados_lab ≤ confirmados ≤ provaveis ≤ notificados`. A última pode ser
violada em semanas isoladas por diferença entre fontes; ver
`outputs/comparacao/semanas_provaveis_maior_que_notificados.csv`.

## 2. `populacao.csv` — uma linha por unidade espacial de população

| Coluna | Tipo | Unidade | Descrição | Origem |
|---|---|---|---|---|
| `cenario` | texto | — | cenário | — |
| `cod_municipio_ibge7` | texto(7) | — | município | IBGE |
| `tipo_unidade` | texto | — | `setor_censitario` (SJC) ou `bairro` (Recife) | — |
| `cod_unidade` | texto | — | `CD_SETOR` (15 dígitos) ou `CD_BAIRRO` (10 dígitos) | IBGE Censo 2022 |
| `nome_unidade` | texto | — | nome do bairro (vazio para setores) | IBGE |
| `populacao_2022` | inteiro | pessoas | moradores (variável `v0001` do arquivo "Agregados por setores – básico", versão 20/05/2026) | IBGE Censo 2022 |
| `area_km2` | decimal | km² | área do polígono | calculado da malha |

## 3. `clima_semanal.csv` — opcional (uso futuro)

| Coluna | Tipo | Unidade | Descrição | Origem |
|---|---|---|---|---|
| `se_codigo` | inteiro | AAAASS | semana | — |
| `tempmin`, `tempmed`, `tempmax` | decimal | °C | média semanal das temperaturas diárias mínima, média e máxima | InfoDengue `alertcity` |
| `umidmed` | decimal | % | umidade relativa média; há valor > 100% (SJC SE 2019-48), a tratar | InfoDengue |
| `cenario`, `cod_municipio_ibge7`, `fonte` | texto | — | identificação | — |

Lacunas conhecidas: SE 2017-37 a 2017-45 e 2020-49 a 2020-52 (nos três municípios de Moreira). Em
Recife há 25 semanas nulas no período 2010–2026.

## 4. Malhas (`malha_sjc_setores.gpkg`, `malha_recife_bairros.gpkg`)

| Campo | Descrição |
|---|---|
| `CD_SETOR` / `CD_BAIRRO` | chave para `populacao.csv` e `casos_semanais.csv` |
| `CD_MUN`, `CD_DIST`, `SITUACAO` | município, distrito, situação urbana ou rural (setores) |
| `NM_BAIRRO` | nome do bairro (Recife) |
| `v0001` | população 2022 (redundante com `populacao.csv`) |
| `geometry` | polígono, EPSG:4674 |

Para Java, converter para GeoJSON (`ogr2ogr`) ou ler GeoPackage com GeoTools.

## 5. `metadados.json`

Data de geração, período, definições, fontes por cenário e inventário dos arquivos SINAN usados (ano,
pasta FINAIS/PRELIM, data do arquivo no FTP). A data da consulta ao InfoDengue está no nome do
arquivo bruto (`data/raw/infodengue/<municipio>_<data>.csv`), e os md5 de todos os downloads estão em
`data/raw/manifest.jsonl`.

## 6. Pendências do dicionário (dependem de decisão)

- Unidade espacial dos agentes em SJC: setor censitário (1.554) ou agregação maior (distrito, 3)?
- Para a v3 (inicialização a partir de notificações), como distribuir os casos iniciais municipais
  entre setores: proporcional à população ou uniforme?
- Incluir `casos_est` (nowcasting do InfoDengue) para temporadas recentes ainda incompletas?
