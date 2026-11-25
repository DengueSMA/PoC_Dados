# A11 — Revalidação às cegas das investigações anteriores

| Campo | Valor |
|---|---|
| Etapa (Gil) | 3. Avaliação dos documentos |
| Data | 02/11/2026 (relatório, linha 3: "Feita em 02/11/2026, na branch `revalidacao`"), com testes adicionais em 04/11/2026 (§7 e §8) |
| Origem | Branch `revalidacao`. Commits: `cb49501` (02/11 20:07 −03, parcial), `9775d58` + `a463366` (02/11 21:52 −03), `30d680b` (04/11 19:52 −03) e `36d7fa3` (04/11 20:01 −03) |
| Pergunta | As afirmações das investigações de 05/10 (A05–A09) e de 02/11 (A10) se sustentam quando são recalculadas de forma independente? |
| Fontes e ferramentas | Os mesmos brutos: sprint, SINAN (snapshot de 05/10), API (02/11), INMET 2014–2024, IBGE, Recife; microdatasus (`r10b`); documentação do DATASUS (`Docs_TAB_SINAN.zip`); código do AlertaDengue no GitHub; CNES (arquivos ST de dez./2019 e dez./2023) |
| Scripts | [`revalidacao/r01`–`r15`](../../../revalidacao) e [`revalidacao/cego/`](../../../revalidacao/cego) (agente às cegas: `s_*.py`, `b_*.py`) |
| Saídas | [`revalidacao/saidas/`](../../../revalidacao/saidas) e [`revalidacao/cego/*.csv`](../../../revalidacao/cego) |
| Relatório | [`revalidacao/RELATORIO_REVALIDACAO.md`](../../../revalidacao/RELATORIO_REVALIDACAO.md) e [`revalidacao/cego/RESPOSTAS.md`](../../../revalidacao/cego/RESPOSTAS.md) |

## Método (relatório §2)

- **P1–P11:** recalculados por um agente novo, **às cegas**, sem acesso aos valores esperados nem aos scripts antigos.
- **Demais itens:** recalculados por scripts novos (`r01`–`r12`), **sem ser às cegas**.
- **SINAN:** lido duas vezes, pelo agente e pelo `r03`, com o mesmo resultado.
- **Limites declarados no relatório:**
  - a primeira rodada do agente foi descartada por colisão de arquivos temporários;
  - só 320 dos 5.561 municípios têm API local.

## Resultado

- **Totais.** Dos 45 itens classificados, **28 foram confirmados, 8 parciais, 1 refutado, 2 não verificáveis e 6 não
  priorizados** (§1).
- **P1 ✅.** O `casos` do sprint é igual às notificações até a SE 201952 e igual ao `casprov` de 202001 a 202401, com
  0 exceções.
- **Parciais:** P6, P9, P12, P15b, P17b, S13, S16 e X2b. **Refutada:** S17.
- **P17c ❔.** Os critérios da triagem foram "fixados antes" de ver os resultados? Não dá para verificar, porque os
  critérios e os resultados entraram no mesmo commit (`a083c27`).
- **§7, 04/11: o que o sprint conta.** Os descartados do portal do Recife têm o tamanho de `casos − casprov` (2015:
  7.872 contra 8.565). O `casprov` bate com o SINAN contado pelo **município de notificação** (razão 1,00–1,04).
- **§8, 04/11: o que é `ID_MUNICIP`.** É o município da unidade notificadora. Em Recife, 38,8% dos notificados em
  2019 e 43,0% em 2023 são não residentes. Em Goiânia, o efeito líquido é de +0,3% (2019) e +2,8% (2023).
- **Falhas das investigações anteriores (§4):**
  - manifesto incompleto (sem sprint, snapshots, PySUS e TabNet);
  - Pearson generalizado a partir de SJC;
  - população de Ouro Preto somada em duplicidade (74.847 contra 74.821);
  - rótulo "Evidência nacional" para dados de 320 municípios.

## Status: mantido

É a avaliação mais recente e é a base da [decisão atual](../../4-selecao-organizacao/decisao-atual.md). As quatro
perguntas do §5 continuam em `docs/PERCURSO.md` §6:

- aceitar só os dados de 2020 em diante;
- se o Censo continua no ambiente espacial;
- o que fazer com a extensão até a SE 40/2024;
- se o achado de P1 deve ser comunicado.

**Portabilidade:** `revalidacao/cego/` usa caminhos fixos do Windows (`r"D:\poc-dados-data\..."` e concatenação com
`\`). Ele foi **mantido sem alteração**, como registro histórico daquela execução (`docs/REGISTRO_CRONOLOGICO.md` §3).
