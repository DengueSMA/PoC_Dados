# A07 — Bases prontas de terceiros

| Campo | Valor |
|---|---|
| Etapa (Gil) | 2. Fontes e localização do acesso |
| Data | 05/10/2026 (`docs/RELATORIO.md`, linha 3: "Investigação feita em 05/10/2026") |
| Origem | Commit `357f8ed` (05/10/2026 23:42 −03), branch `worktree-poc-dados-investigacao` |
| Pergunta | Existe base já tratada por terceiros que resolva melhor do que a extração própria? Essa é a opção (c) do RELATORIO §0. |
| Fontes e ferramentas | Brazil Data Commons (API REST); Base dos Dados (catálogo, BigQuery); Sci Data 2022 (arboviroses 2013–2020); arXiv 2601.16994 (internações 1999–2021); OpenDataSUS/dados.gov.br |
| Scripts | Nenhum. Foram consultas de catálogo e API, registradas no texto. |
| Relatório | [`docs/RELATORIO.md`](../../../docs/RELATORIO.md) §0 (opção c), §3.1 e §6 |

Esta ficha não tem arquivos próprios, porque a avaliação foi uma leitura de catálogo.

## Resultado (citações do relatório)

- **Brazil Data Commons:** 1.334 variáveis para SJC e **nenhuma de dengue**.
- **Base dos Dados:** a tabela `br_ms_sinan.microdados_dengue` existe, mas o acesso exige conta Google/GCP. **Não foi testada**, por regra. Como deriva do mesmo FTP, não deve ter bairro (**não verificado**).
- **Datasets publicados:** param em 2020–2021 (**não auditados**).
- **OpenDataSUS/dados.gov.br:** as páginas não renderizaram e o acesso exige token (**não verificado**).

## Status: descartado (opção c, como fonte principal)

> "(c) não há base pronta melhor: Base dos Dados exige login e é o mesmo SINAN; Brazil Data Commons não tem dengue."
> (`docs/RELATORIO.md` §6)

Revalidação (A11):
- **P15a:** ❔, porque o site deu HTTP 522.
- **P15b:** 🟡. O BigQuery exige conta, e outras vias de acesso **não foram verificadas**.

A base do sprint do IMDC, avaliada depois, também é pronta, mas tem ficha própria ([A10](../../3-avaliacao/A10_2026-11-02_sprint-imdc/README.md)).
