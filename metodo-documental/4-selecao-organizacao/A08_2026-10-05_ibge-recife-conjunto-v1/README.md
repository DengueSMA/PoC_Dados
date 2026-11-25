# A08 — IBGE Censo 2022, Recife por bairro, comparação de municípios e conjunto final v1

| Campo | Valor |
|---|---|
| Etapa (Gil) | 4. Seleção e organização |
| Data | 05/10/2026. Downloads do IBGE no `manifest.jsonl`: 11 arquivos em 2026-10-06 UTC (agregados de 20/05/2026 e GPKG de SP, MG, RJ e PE). |
| Origem | Commit `357f8ed` (05/10/2026 23:42 −03) |
| Pergunta | Há população e malha abaixo do município para os candidatos? Algum município publica casos por bairro? Qual dos 4 candidatos (SJC, Ouro Preto, Resende, Recife) serve melhor? Como fica o conjunto que o simulador consome? |
| Fontes e ferramentas | IBGE Censo 2022: agregados por setor (468.099 setores) e por bairro (17.576), malhas GPKG por UF (EPSG:4674); Portal de Dados Abertos do Recife (CKAN, ODbL); geopandas 1.2.0 |
| Scripts | [`09_ibge_censo2022.py`](../../../scripts/09_ibge_censo2022.py), [`10_recife_bairros.py`](../../../scripts/10_recife_bairros.py) (lê só as colunas de agregação), [`11_municipios_candidatos.py`](../../../scripts/11_municipios_candidatos.py), [`12_figuras.py`](../../../scripts/12_figuras.py), [`13_conjunto_final.py`](../../../scripts/13_conjunto_final.py) |
| Saídas | [`outputs/ibge/`](../../../outputs/ibge), [`outputs/recife/`](../../../outputs/recife), [`outputs/municipios/`](../../../outputs/municipios), [`outputs/final/`](../../../outputs/final), [`docs/figuras/`](../../../docs/figuras) |
| Relatório | [`docs/RELATORIO.md`](../../../docs/RELATORIO.md) §3.1 (IBGE, Recife), §4.3 (LGPD), §5.0 (4 municípios) e §6; [`docs/DICIONARIO_DADOS.md`](../../../docs/DICIONARIO_DADOS.md) |

## Resultado (citações do relatório)

**Setores e população por município (Censo 2022):**

| Município | Setores | População | Observação |
|---|---|---|---|
| SJC | 1.554 | 697.054 | os "bairros" do IBGE são 37 "Setores Socioeconômicos" (não usar) |
| Ouro Preto | 202 | 74.847 | |
| Resende | 374 | 129.612 | 66 bairros, com cobertura parcial |
| Recife | 2.836 | 1.488.924 | 95 bairros |

**Portal do Recife:**
- É o único dos portais municipais consultados com casos por bairro.
- Bate com o SINAN: razão de 0,95 a 1,05 em 2015–2024.
- 94 dos 95 bairros foram pareados com o IBGE (99,5% das notificações).
- **Risco LGPD:** o arquivo traz logradouro, CEP e data de nascimento.

**Recomendação de 05/10:** SJC, temporada 2015. A alternativa, se a validação espacial por bairro virar objetivo, era Recife 2021.

**Conjunto final v1** (`outputs/final/`):
- SINAN, SE 201401–202552 (`metadados.json`);
- malha de setores de SJC e de bairros do Recife;
- clima da API do InfoDengue.

## Status

| Parte | Status |
|---|---|
| IBGE Censo 2022: população e malha por setor | **Mantido.** É a fonte adotada para a residência dos agentes ([decisão atual](../decisao-atual.md)). |
| População de Ouro Preto | **Corrigida** na revalidação: 202 linhas para 201 setores, então 74.821 e não 74.847 (A11 §4, falha 5) |
| Recife por bairro | **Fora dos candidatos.** Na revalidação, "SJC, Ouro Preto, Resende e Recife saíram" (A11 §5), e o item S18 registra: "Candidatos fora do IMDC saíram do escopo". Antes disso, `SPRINT_AUDITORIA.md` §7 já mostrava Recife sem sinal claro em 2023 e 2024 e fora dos estados do IMDC. Os cerca de 40% de não residentes (A11 §8) são um achado posterior; os documentos não os citam como motivo. |
| Escolha de SJC 2015 | **Substituída** (A09 → A10 → município em aberto) |
| `outputs/final/` e `DICIONARIO_DADOS.md` | **Superados** (`docs/PERCURSO.md` §5) |
