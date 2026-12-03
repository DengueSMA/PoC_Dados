# A06 — SINAN direto do FTP, PySUS, microdatasus e TabNet

| Campo | Valor |
|---|---|
| Etapa (Gil) | 3. Avaliação dos documentos |
| Data | 05/10/2026. Downloads no `manifest.jsonl`: 13 arquivos `DENGBR14–26.dbc` e 4 snapshots do InfoDengue, em 2026-10-06 UTC (noite de 05/10 em −03). |
| Origem | Commit `357f8ed` (05/10/2026 23:42 −03) |
| Pergunta | A extração própria do SINAN é confiável? As ferramentas de acesso concordam entre si e com o TabNet? |
| Fontes e ferramentas | FTP do DATASUS (`DENGBRaa.dbc`, FINAIS 2014–2025, PRELIM 2026) + `pyreaddbc` 2.0.4; **PySUS 2.11.6**; **microdatasus 3.0.0** (R 4.6.1, Windows); TabNet/DATASUS (formulário POST); API do InfoDengue (`casprov`) |
| Scripts | [`03_infodengue.py`](../../../scripts/03_infodengue.py), [`04_sinan_ftp.py`](../../../scripts/04_sinan_ftp.py), [`05_sinan_pysus.py`](../../../scripts/05_sinan_pysus.py), [`r/06_sinan_microdatasus.R`](../../../scripts/r/06_sinan_microdatasus.R), [`07_comparacao.py`](../../../scripts/07_comparacao.py), [`08_tabnet.py`](../../../scripts/08_tabnet.py) |
| Saídas | [`outputs/comparacao/`](../../../outputs/comparacao), [`outputs/tabnet/`](../../../outputs/tabnet), [`outputs/sinan/`](../../../outputs/sinan) (só contagens; os registros individuais ficam fora do git) |
| Relatório | [`docs/RELATORIO.md`](../../../docs/RELATORIO.md) §1 (item 3), §3.1 (SINAN, TabNet) e §3.2 (ferramentas) |

## Resultado (citações do relatório)

- **Ferramentas.** No recorte SJC/2015, a extração própria, o PySUS 2.11.6 e o microdatasus 3.0.0 deram contagens
  **idênticas**: 1.623.172 registros no Brasil, 14.563 por residência e todas as tabelas de frequência.
- **TabNet.** Bate **100%** com a extração própria nos 13 anos de SJC (127.544 casos prováveis).
- **Concordância com o InfoDengue.** A série de prováveis coincide com o `casprov` do InfoDengue (Pearson 0,9999 em SJC).
- **Descartados.** O arquivo público **não tem `CLASSI_FIN = 5`** (descartado) em nenhum ano de 2014 a 2026. Ele já é
  o universo de prováveis.
- **Problemas do PySUS 2.11.6.**
  - `ftp.sinan("DENG", ano)` devolve vazio.
  - `sinan("DENG", ano)` baixa duas cópias para o mesmo caminho, e qual delas sobra não é determinístico.
- **Desempenho do microdatasus.** Carrega o Brasil inteiro em memória; 2015 levou 96 s.
- **Desempenho da extração própria.** 2015 levou 7 s. 2024 tem 6,56 milhões de registros e levou 25 s; o `.dbf`
  temporário tem vários GB (`SINAN_TMP`).

## Status: mantido para conferência

- **Opção (d), recomendada em 05/10.** A extração própria funciona, mas o SINAN deixou de ser a fonte principal
  com a decisão de 16/11. Ele fica como referência para conferir a fonte adotada
  ([decisão atual](../../4-selecao-organizacao/decisao-atual.md)).
- **Revalidação (A11), P12 🟡.** As ferramentas são idênticas em 23 contagens, e o TabNet bate 104 de 104 semanas. O
  Pearson de 0,9999 **só vale para SJC** (0,99984). Nos 319 municípios a mediana é 0,9946, e o mínimo é 0,474.
- **Revalidação (A11), §8.** `ID_MUNICIP` é o município da unidade notificadora, e o InfoDengue conta por esse campo.
  **Nenhum documento oficial diz que o arquivo público exclui os descartados**: isso segue sendo uma constatação feita
  nos dados.
