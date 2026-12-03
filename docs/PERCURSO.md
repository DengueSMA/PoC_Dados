# Percurso da PoC de dados

Este documento é o ponto de entrada do repositório. Ele conta, em ordem, como as bases do TCC foram escolhidas, aponta
onde está a evidência de cada etapa e lista o que falta para fechar a PoC. A ordem segue as etapas da pesquisa
documental de Gil (2022), as mesmas da Seção "Método Documental" da Metodologia do TCC.

## Decisão atual (29/11/2026)

- **Município:** Cascavel (PR), da trilha municipal de dengue do IMDC 2026; 348.051 habitantes e 581 setores
  censitários; aprovado nos critérios C1 a C4 da triagem (A09, A13).
- **Casos:** SINAN público, casos prováveis por município de residência e SE de início dos sintomas, de 2014 a 2026.
  A base do IMDC passa a ser só conferência, a partir de 2020.
- **Clima:** API da Mosqlimate, série diária de 2014 a outubro de 2026.
- **População e deslocamento:** IBGE (Censo 2022 e estimativas anuais).
- **InfoDengue:** só conferência. **Moreira et al. (2025):** só trabalho relacionado; não é fonte.

Detalhes na ficha [A13](../metodo-documental/4-selecao-organizacao/A13_2026-11-29_cascavel-sinan-clima-populacao/README.md).

**Decisão anterior (16/11/2026), substituída pela de 29/11:** casos e clima pela base do IMDC (Mosqlimate), com os
casos só a partir de 2020, para manter uma única definição de caso; SINAN e InfoDengue só para conferência. Essa
decisão veio da autora em 02/11 ("a única fonte de dados do TCC passa a ser o dataset do sprint… SINAN e API do
InfoDengue ficam apenas como referência") e em 04/11 ("posso não me comprometer a usar exatamente o mesmo dado da
sprint, mas usar a metodologia").

## 1. Problema e objetivos

Quais bases abertas fornecem, por município e semana epidemiológica (SE), os casos que o simulador deve reproduzir, o
clima que entra como parâmetro e a população que define a residência dos agentes; com que definição de caso; e com que
esforço de tratamento. As bases precisam servir às temporadas de calibração e validação, de 2014-2015 a 2025-2026.

## 2. Fontes e localização do acesso (o caminho, em ordem)

| Quando | Fonte investigada | Onde está | Resultado |
|---|---|---|---|
| até 08/09 | API do InfoDengue | `metodo-documental/2-fontes-localizacao/A01_2026-09-08_infodengue-api/` | Acesso e escala funcionam; série igual à de Moreira |
| até 08/09 | SINAN via PySUS | `metodo-documental/2-fontes-localizacao/A02_2026-09-08_sinan-pysus/` | Microdado público sem bairro; esquema e volume levantados |
| até 08/09 | geobr e Data Commons | `metodo-documental/2-fontes-localizacao/A03_2026-09-08_geobr-malhas/` (e A04) | geobr serve para malhas; Data Commons sem dado de dengue |
| 05/10 | Moreira et al. (Zenodo v1 e v2) | `docs/RELATORIO.md` §2, `scripts/01`–`02`, `outputs/moreira/` | v2 corrige a v1; R1 = notificações com descartados |
| 05/10 | SINAN direto do FTP, PySUS, microdatasus, TabNet | `docs/RELATORIO.md` §3, `scripts/03`–`08`, `outputs/comparacao/`, `outputs/tabnet/` | Ferramentas idênticas; TabNet bate 100% em SJC |
| 05/10 | Bases prontas (Brazil Data Commons, Base dos Dados, datasets publicados) | `docs/RELATORIO.md` §3.1 | Nenhuma resolve melhor |
| 05–06/10 | IBGE Censo 2022, triagem nacional, Recife, Brasília | `docs/RELATORIO.md` §5, `docs/BRASILIA.md`, `outputs/ibge/`, `outputs/triagem/` | 165 municípios adequados; só Recife tem caso por bairro |
| 02/11 | Base do sprint do IMDC (Mosqlimate, Zenodo 10.5281/zenodo.13328231) | `docs/SPRINT_AUDITORIA.md`, `scripts/20`–`28`, `outputs/sprint/` | Base padronizada, mas com quebra de definição em 2020 |
| 02–04/11 | Revalidação das afirmações acima (P1–P11 às cegas; demais itens por scripts novos) | `revalidacao/RELATORIO_REVALIDACAO.md`, `revalidacao/cego/` | Dos 45 itens: 28 confirmados, 8 parciais, 1 refutado, 2 não verificáveis e 6 não priorizados |
| 16/11 | Movimento pendular (Censo 2022 e PDAD) | `metodo-documental/2-fontes-localizacao/A12_2026-11-16_mobilidade/` | Local de trabalho, retorno e tempo por município no SIDRA; sem matriz origem-destino |
| 28–29/11 | Fluxo de pessoas dentro de Cascavel | `metodo-documental/2-fontes-localizacao/A14_2026-11-29_mobilidade-intramunicipal/` | Sem dado aberto de fluxo; CNEFE 2022 dá a atratividade dos setores |
| 29/11 | Cascavel: SINAN desde 2014, clima, população anual e deslocamento | `metodo-documental/4-selecao-organizacao/A13_2026-11-29_cascavel-sinan-clima-populacao/`, `scripts/29`–`32`, `outputs/cascavel/` | Município escolhido e séries do simulador definidas |

## 3. Avaliação dos documentos (achados que sustentam a decisão)

1. **Moreira et al.** não acrescenta dado próprio: a série semanal R1 é a coluna `casos` da API do InfoDengue (0
   diferenças em 574 semanas × 3 municípios), que inclui descartados (SJC 2018: 6.022 notificações para 192 prováveis).
   A v2 do Zenodo (jan. 2026) corrige a v1 (inteiros gravados como decimais, separador de milhar). `RELATORIO.md` §2.
2. **Fontes diretas** são confiáveis, mas exigem mais manipulação: extração própria, PySUS 2.11.6 e microdatasus 3.0.0
   dão contagens idênticas (SJC 2015); o TabNet bate 100% nos 13 anos de SJC; o arquivo nacional de 2024 tem 6,5 milhões
   de registros. `RELATORIO.md` §3.2.
3. **Temperatura da API do InfoDengue** muda de nível; erro até 5,33 °C contra o INMET. `RELATORIO_REVALIDACAO.md` P9.
4. **Base do sprint do IMDC:** a coluna `casos` é notificação até a SE 201952 e `casprov` de 202001 a 202401 (0
   exceções); termina na SE 23/2024; conta pelo município de notificação; razão sprint ÷ SINAN de 1,22 a 4,02 em
   2014–2019 e 0,91 a 1,11 em 2020–2023, sem fator de correção simples. ERA5 contra INMET: 0,32 a 1,15 °C.
   `RELATORIO_REVALIDACAO.md` §1 e §5.
5. **IBGE:** população e malha por setor para todos os candidatos; deslocamento casa-trabalho por município no SIDRA.
6. **Cascavel** (A13): o SINAN público não tem descartados, então a definição de caso é a mesma em todos os anos.
   Temporadas epidêmicas (mais de 300 casos por 100 mil e pico de pelo menos 20 por semana): 2015-2016, 2018-2019,
   2019-2020, 2021-2022, 2023-2024 e 2024-2025. Em 2023-2024, 33.535 casos prováveis (9.210 por 100 mil). Do Censo
   2022, 84,2% dos ocupados trabalham em Cascavel fora de casa, cerca de 45% da população.

## 4. Seleção e organização

| Dado | Fonte adotada | Papel no simulador |
|---|---|---|
| Casos prováveis por SE de início dos sintomas | SINAN (DATASUS), moradores de Cascavel, de 2014 a 2026 | Alvo da calibração e da validação; uma só definição de caso, pelo município de residência |
| Casos da base do IMDC | Mosqlimate, desde 2020 | Só conferência da série adotada |
| Temperatura | API da Mosqlimate, série diária de 2014 a outubro de 2026 (reanálise do Copernicus) | Parâmetro do vetor; uma só fonte para todas as temporadas |
| Precipitação | Mosqlimate | Só análise de sensibilidade |
| População por setor | IBGE, Censo 2022: pessoas por setor censitário e malhas | Residência dos agentes |
| População por ano | Estimativas anuais do IBGE (2014 a 2021, 2024 e 2025), Censo 2022 e 2023 interpolado | Ajuste da população a cada temporada |
| Deslocamento para o trabalho | IBGE, Censo 2022, Cascavel | Fração da população que trabalha fora de casa no município |
| Casos do InfoDengue | API do InfoDengue | Só conferência |

## 5. Artefatos superados (não usar sem revisar)

- `outputs/sprint/final/casos_clima_semanal.csv` e `docs/DICIONARIO_SPRINT.md`: usam o **SINAN** como série principal e
  a temperatura da API depois de 2024. São anteriores à decisão de 02/11.
- `docs/SPRINT_AUDITORIA.md` §8 e `docs/DECISOES_SPRINT.md`: recomendações anteriores à revalidação.
- `outputs/final/` e `docs/DICIONARIO_DADOS.md`: conjunto da investigação de 05/10 (SJC 2015, SINAN).
- `docs/PERGUNTAS_EM_ABERTO.md`: perguntas de 05/10; parte delas já foi respondida pelas decisões acima.

## 6. Para fechar a PoC

- [x] Escolher o município: Cascavel (PR), entre os 43 aprovados nos estados do IMDC (A13, 29/11).
- [x] Obter a série de clima até outubro de 2026 pela API da Mosqlimate e criar a chave (A13). Os casos passaram a vir
      do SINAN, o que tornou desnecessária a série de casos da Mosqlimate.
- [ ] Incorporar o SINAN de 2026 (`DENGBR26`), quando for publicado.
- [ ] Montar a camada dos 581 setores censitários de Cascavel (malha e população de cada ano).
- [ ] Responder às perguntas que restam da revalidação (`RELATORIO_REVALIDACAO.md` §5). A de aceitar só 2020 em diante
      foi resolvida pela troca para o SINAN (A13).
- [ ] Decidir entre ERA5 e ERA5-Land para a temperatura e registrar a correção da precipitação do Mosqlimate.
- [ ] Refazer o conjunto final com a decisão atual (SINAN + Mosqlimate + IBGE, Cascavel) e atualizar o dicionário.
- [ ] Conferir a série do SINAN contra a base do IMDC em Cascavel, a partir de 2020 (inclui o efeito do município de
      notificação).
- [ ] Versionar o `data/raw/manifest.jsonl` e registrar nele o download da base do IMDC.
- [ ] Integrar os ramos na `main` (branch `registro-docker`).
- [ ] Atualizar a coluna "Situação na PoC" da tabela do Método Documental no TCC.

## 7. Onde ficam os dados brutos (fora do git)

- `data/raw` → `D:\poc-dados-data\raw` (Moreira, SINAN, InfoDengue, IBGE, TabNet, PySUS, sprint)
- `D:\poc-dados-data\revalidacao` (INMET, revalidação às cegas)
- Pastas exploratórias: `infodengue/raw`, `sinan/raw`, `geo/raw`, `mobilidade/raw/fontes` (cerca de 400 MB)
- Cache do PySUS em `C:\Users\raque\pysus`; R 4.6.1 em `D:\poc-dados-R`

Esses caminhos são do Windows original. Hoje os scripts leem `DATA_DIR` e as demais variáveis de ambiente, com
padrão `data/` na raiz do repositório; no Docker, o README explica como montar a pasta (`docs/REGISTRO_CRONOLOGICO.md` §5).
