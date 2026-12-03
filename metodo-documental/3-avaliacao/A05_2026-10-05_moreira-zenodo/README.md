# A05 — Auditoria de Moreira et al. (2025), Zenodo v1 e v2

| Campo | Valor |
|---|---|
| Etapa (Gil) | 3. Avaliação dos documentos |
| Data | 05/10/2026 (`docs/RELATORIO.md`, linha 3). Download registrado em `data/raw/manifest.jsonl`: 2026-10-06T01:52Z, que corresponde a 05/10 22:52 em −03. |
| Origem | Commit `357f8ed` (05/10/2026 23:42 −03), branch `worktree-poc-dados-investigacao`. O veredito por opção está em `a7ca806` (06/10 10:52). |
| Pergunta | O dataset de Moreira et al. pode ser usado como está, a opção (a), ou com correções, a opção (b)? |
| Fontes e ferramentas | Zenodo v1 `17228633` (2025-09-29, 2014–2024; md5 `de0f0fe1…`) e v2 `18377700` (2026-01-26, 2014–2025); API do InfoDengue; SINAN (FTP); TabNet |
| Scripts | [`scripts/01_moreira_download.py`](../../../scripts/01_moreira_download.py) (download com checksum) e [`scripts/02_moreira_audit.py`](../../../scripts/02_moreira_audit.py) (esquema, qualidade, v1 × v2, R1 × R21). A reprodução a partir das fontes usa os scripts `03`, `04` e `07` (A06). |
| Saídas | [`outputs/moreira/`](../../../outputs/moreira) (`auditoria_moreira.json`, `coerencia_r1_r21_*.csv`, `r1_saltos_*`, `zenodo_metadata.json`) |
| Relatório | [`docs/RELATORIO.md`](../../../docs/RELATORIO.md) §0 (opções a e b), §1 e §2 |

## Resultado (citações do relatório)

- **Origem dos dados.** Moreira et al. "não acrescenta dado próprio". A série semanal R1 da v2 é **idêntica** à coluna
  `casos` da API do InfoDengue: 0 diferenças em 574 semanas × 3 municípios. Os anuais R21–R23 são contagens do SINAN
  por residência.
- **Definição de caso.** R1 conta **notificações com descartados**. Em SJC, 2018 tem 6.022 notificados contra 192
  prováveis (31×), e 2024 tem 163.681 contra 98.230.
- **Documentação.** A definição de caso e a data de referência não estão documentadas, e `epi_weeks` não tem ano.
- **Correção da v1.** A v2 corrige a v1, que tinha inteiros gravados como decimais e separador de milhar errado.

## Status: descartado como fonte

- **Opção (a):** descartada, porque a definição de caso é inadequada para calibrar um SIR.
- **Opção (b):** descartada, porque dá o mesmo esforço da extração própria e com menos controle.
- **Decisão de 16/11:** Moreira et al. fica como "só trabalho relacionado; não é fonte" (`docs/PERCURSO.md`).
- **Revalidação (A11):**
  - **P2 ✅:** os números 6.022 × 192 e os demais foram reproduzidos às cegas.
  - **P13:** marcado 🚫, removido do escopo a pedido da autora.
