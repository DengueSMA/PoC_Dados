# Etapa 1 — Problema e objetivos

Fonte: [`docs/PERCURSO.md`](../../docs/PERCURSO.md), §1 (16/11/2026).

> Quais bases abertas fornecem, por município e semana epidemiológica (SE), os casos que o simulador deve reproduzir,
> o clima que entra como parâmetro e a população que define a residência dos agentes; com que definição de caso; e
> com que esforço de tratamento. As bases precisam servir às temporadas 2023-2024 e 2025-2026.

## Dados de que o simulador precisa

| Dado | Uso no simulador | Fichas que investigaram |
|---|---|---|
| Casos por município e SE | Alvo da calibração e da avaliação | A01, A02, A05, A06, A07, A10, A11 |
| Temperatura e precipitação semanais | Parâmetro do vetor; sensibilidade | A01, A10, A11 |
| População e malha abaixo do município | Residência dos agentes | A03, A08 |
| Casos abaixo do município | Validação espacial (desejável) | A02, A08, A09 |
| Deslocamento casa-trabalho | Parâmetros de mobilidade `φ` e `d` | A12 |
| Município e temporada | Recorte do estudo | A08, A09, A10, A11 |

## Como a pergunta mudou ao longo da PoC

- **Até 06/10:** a pergunta era escolher entre quatro opções: (a) Moreira como está, (b) Moreira corrigido,
  (c) outra base pronta e (d) extração própria (`docs/RELATORIO.md` §0).
- **A partir de 02/11:** a base do sprint do IMDC entrou na avaliação (A10).
- **Depois da revalidação (04/11):** a decisão passou a ser "Mosqlimate/IMDC desde 2020 + IBGE"
  ([decisão atual](../4-selecao-organizacao/decisao-atual.md)).
