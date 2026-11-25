# A10 — Base do sprint do IMDC (Mosqlimate, Zenodo 13328231)

| Campo | Valor |
|---|---|
| Etapa (Gil) | 3. Avaliação dos documentos |
| Data | 02/11/2026 (`docs/SPRINT_AUDITORIA.md`, linha 3). Referências usadas: SINAN com snapshot de 05/10/2026 e API do InfoDengue com snapshot de 02/11/2026. |
| Origem | Commits `971d69f` (02/11 17:50 −03: download com MD5 e teste da coluna `casos`) e `e0c0625` (02/11 18:19 −03: auditoria, validação cruzada, conjunto final) |
| Pergunta | A base pública do sprint do IMDC serve como série de casos e clima do TCC? Qual temperatura usar? Qual município? |
| Fontes e ferramentas | Zenodo [10.5281/zenodo.13328231](https://doi.org/10.5281/zenodo.13328231) (CC BY 4.0; MD5 `66ab6e5efe7566afca390f51a160310a`); SINAN; API do InfoDengue; INMET (estações A001, A002 e A301); TabNet Goiânia (falhou); DuckDB |
| Scripts | [`scripts/20`](../../../scripts/20_sprint_download.py) a [`28`](../../../scripts/28_tabnet_goiania.py) |
| Saídas | [`outputs/sprint/`](../../../outputs/sprint) e [`outputs/sprint/final/`](../../../outputs/sprint/final) (superado) |
| Relatórios | [`docs/SPRINT_AUDITORIA.md`](../../../docs/SPRINT_AUDITORIA.md), [`docs/DECISOES_SPRINT.md`](../../../docs/DECISOES_SPRINT.md), [`docs/DICIONARIO_SPRINT.md`](../../../docs/DICIONARIO_SPRINT.md) |

## Resultado (citações do `SPRINT_AUDITORIA.md` §1)

1. **Quebra de definição em 2020.** O `casos` do arquivo público "muda de definição em 2020: é notificação até 2019
   e prováveis (`casprov`) de 2020 a 2023". O dicionário descreve tudo como prováveis.
2. **Fim da temporada 2024.** A temporada 2024 termina na SE 23. No Espírito Santo, as SE 19–23 têm 0 casos no sprint
   contra 13.653 no SINAN.
3. **Temperatura.** A temperatura do ERA5 do sprint erra de 0,36 a 0,85 °C contra o INMET. A API do InfoDengue chega a
   4,30 °C de erro e muda de nível em 2016 e 2020.
4. **Município recomendado na época:** Goiânia.
5. **Série de casos recomendada na época:** "a série de casos do TCC é o SINAN (prováveis) desde 2014". O sprint
   ficaria para clima, flags e referência.

## Status: parcialmente substituído

| Ponto | Situação depois da revalidação (A11) |
|---|---|
| Quebra de 2020 | **Confirmada (P1 ✅)**, com 0 exceções. Vale até a SE 202401. |
| Faixas de temperatura | **Parcial (P9 🟡)**: vieram de só 5 anos. Com 2014–2024, o ERA5 erra 0,32–1,15 °C e a API até 5,33 °C. |
| "ERA5 só perde em Brasília 2015" | **Refutada (S17 ❌)**: a API também é melhor em Recife 2016, 2017 e 2019. |
| Tabela de 2024 | **Parcial (P6 🟡)**: Brasília exclui os códigos `5399xx`. |
| SINAN como série principal | **Substituído** pela decisão de 16/11: Mosqlimate desde 2020. |
| Goiânia | Passa em tudo (P18 ✅), mas **não foi escolhida de novo**. O município está em aberto. |
| `outputs/sprint/final/`, `DICIONARIO_SPRINT.md`, §8 da auditoria, `DECISOES_SPRINT.md` | **Superados** (`docs/PERCURSO.md` §5) |
