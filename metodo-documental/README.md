# Método documental da PoC de dados

Esta pasta organiza as análises documentais da PoC pelas etapas da pesquisa documental de Gil (2022), as mesmas da
seção "Método Documental" da Metodologia do TCC. Cada análise tem uma **ficha** (`README.md`) com:

- data;
- origem (commit ou cópia);
- pergunta;
- fontes e ferramentas;
- scripts;
- resultado;
- status;
- evidência.

A ordem cronológica completa, com os commits, está em [`../docs/REGISTRO_CRONOLOGICO.md`](../docs/REGISTRO_CRONOLOGICO.md).
A narrativa da autora (16/11/2026) está em [`../docs/PERCURSO.md`](../docs/PERCURSO.md).

**O código não foi movido.** Os scripts (`scripts/`, `revalidacao/`) e as saídas (`outputs/`) continuam onde estão,
para que o pipeline e o Docker rodem sem mudança de caminho. As fichas só apontam para eles. Nas pastas das fichas
há arquivos apenas no caso das investigações exploratórias (A01–A03, A12): elas não fazem parte do pipeline e
estavam em `exploratorio/`.

## Status usados

| Status | Significado |
|---|---|
| `mantido` | resultado vale e é usado na decisão atual |
| `mantido para conferência` | fonte ou resultado usado só para conferir a fonte adotada |
| `substituído por X` | a pergunta continua válida, mas a resposta foi trocada por outra análise |
| `superado` | artefato anterior à decisão atual; não usar sem revisar |
| `descartado` | fonte ou ferramenta testada e abandonada |

## Índice

| Etapa | Ficha | Data | Pergunta (resumo) | Status |
|---|---|---|---|---|
| 1 | [Problema e objetivos](1-problema-objetivos/README.md) | — | Que dados o simulador precisa | — |
| 2 | [A01 API do InfoDengue](2-fontes-localizacao/A01_2026-09-08_infodengue-api/README.md) | 07–08/09 | A API serve como fonte semanal? | substituído por A10/A11 (só referência) |
| 2 | [A02 SINAN via PySUS](2-fontes-localizacao/A02_2026-09-08_sinan-pysus/README.md) | 07–08/09 | O SINAN tem casos abaixo do município? | substituído por A06 |
| 2 | [A03 Malhas com geobr](2-fontes-localizacao/A03_2026-09-08_geobr-malhas/README.md) | 07–08/09 | O geobr fornece as malhas? | substituído pelo IBGE direto (A08) [INFERIDO] |
| 2 | [A04 Data Commons](2-fontes-localizacao/A04_2026-09-08_data-commons/README.md) | 07–08/09 | O Data Commons tem dengue? | descartado |
| 2 | [A07 Bases prontas](2-fontes-localizacao/A07_2026-10-05_bases-prontas/README.md) | 05/10 | Há base tratada melhor que a extração própria? | descartado |
| 2 | [A12 Movimento pendular](2-fontes-localizacao/A12_2026-11-16_mobilidade/README.md) | 16/11 | Há dado para `φ` e `d`? | mantido, com pendências |
| 2 | [A14 Fluxo dentro de Cascavel](2-fontes-localizacao/A14_2026-11-29_mobilidade-intramunicipal/README.md) | 28–29/11 | Há dado aberto de fluxo entre setores? | mantido (melhoria do simulador) |
| 3 | [A05 Moreira et al. (Zenodo)](3-avaliacao/A05_2026-10-05_moreira-zenodo/README.md) | 05/10 | O dataset de Moreira serve? | descartado como fonte |
| 3 | [A06 SINAN, ferramentas e TabNet](3-avaliacao/A06_2026-10-05_sinan-ferramentas-tabnet/README.md) | 05/10 | As ferramentas de extração concordam? | mantido para conferência |
| 3 | [A10 Base do sprint do IMDC](3-avaliacao/A10_2026-11-02_sprint-imdc/README.md) | 02/11 | A base do IMDC serve? | parcialmente substituído por A11 |
| 3 | [A11 Revalidação](3-avaliacao/A11_2026-11-02_revalidacao/README.md) | 02–04/11 | As afirmações anteriores se sustentam? | mantido |
| 4 | [A08 IBGE, Recife e conjunto v1](4-selecao-organizacao/A08_2026-10-05_ibge-recife-conjunto-v1/README.md) | 05/10 | População, malha e primeiro conjunto final | IBGE mantido; conjunto superado |
| 4 | [A09 Triagem nacional e Brasília](4-selecao-organizacao/A09_2026-10-06_triagem-brasilia/README.md) | 06/10 | Qual município? | triagem mantida; município escolhido em A13 |
| 4 | [A13 Cascavel: SINAN, clima, população e deslocamento](4-selecao-organizacao/A13_2026-11-29_cascavel-sinan-clima-populacao/README.md) | 29/11 | Que séries alimentam o simulador em Cascavel? | mantido |
| 4 | [Decisão atual](4-selecao-organizacao/decisao-atual.md) | 16/11, atualizada em 29/11 | Fontes adotadas e o que falta | vigente |
| 5 | [Artefatos superados](5-artefatos-superados.md) | — | O que não usar sem revisar | — |

A numeração A01–A14 segue a ordem em que as análises foram feitas; dentro de cada etapa, as fichas aparecem por data.

## Caminhos antigos

Os relatórios exploratórios foram escritos em worktrees próprios e citam caminhos que não existem mais aqui
(por exemplo, `../infodengue/RESULTADOS-infodengue.md`, `C:\Users\raque\git\Dengue-SMA\POC-dados\geo`). Eles foram
mantidos sem edição, como registro histórico. Correspondência:

| Caminho citado nos relatórios | Onde está agora |
|---|---|
| `POC-dados/infodengue/` (branch `poc-dados/infodengue`) | `2-fontes-localizacao/A01_2026-09-08_infodengue-api/` |
| `POC-dados/sinan/` (branch `poc-dados/sinan`) | `2-fontes-localizacao/A02_2026-09-08_sinan-pysus/` |
| `POC-dados/geo/` (branch `poc-dados/geo`), Partes A e B | `A03_2026-09-08_geobr-malhas/` (arquivos) e `A04_2026-09-08_data-commons/` (ficha) |
| `POC-dados/mobilidade/` (branch `poc-dados/mobilidade`) | `2-fontes-localizacao/A12_2026-11-16_mobilidade/` |
| `*/raw/` (dados brutos) | fora do git; cópia em `~/Downloads/POC-dados/POC-dados/*/raw/` (cerca de 416 MB) |
| `exploratorio/*` (cópia "organizacao", 16/11) | as mesmas fichas acima |
