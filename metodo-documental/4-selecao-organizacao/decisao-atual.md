# Decisão atual sobre as bases (16/11/2026; atualizada em 29/11/2026)

> **Atualização de 29/11/2026 ([A13](A13_2026-11-29_cascavel-sinan-clima-populacao/README.md)):**
> - **Município:** Cascavel (PR).
> - **Casos:** SINAN público, casos prováveis por residência, de 2014 a 2026; a base do IMDC passa a ser só
>   conferência a partir de 2020.
> - **Clima:** API da Mosqlimate, série diária de 2014 a outubro de 2026, já baixada.
> - **População:** por ano, pelo IBGE.
>
> Onde o texto abaixo disser o contrário, vale esta atualização. O `docs/PERCURSO.md` foi atualizado em 03/12/2026.

Fonte: [`docs/PERCURSO.md`](../../docs/PERCURSO.md), seções "Decisão atual", §4 e §6. Esta página repete esse conteúdo
para fechar a etapa 4 do método. Se houver diferença, vale o PERCURSO.

## Decisão

- **Casos e clima:** Mosqlimate, base do IMDC, com as definições e o protocolo do IMDC. Os casos entram só a partir
  de 2020, para manter uma única definição de caso (A10, A11 P1).
- **População, setores e deslocamento:** IBGE, Censo 2022, ligados pelo código do município (A08, A12).
- **SINAN e InfoDengue:** só referência, para conferência (A01, A02, A06).
- **Moreira et al. (2025):** só trabalho relacionado; não é fonte (A05).

Origem da decisão, nas palavras da autora citadas no PERCURSO:
- **02/11:** "a única fonte de dados do TCC passa a ser o dataset do sprint… SINAN e API do InfoDengue ficam apenas
  como referência".
- **04/11:** "posso não me comprometer a usar exatamente o mesmo dado da sprint, mas usar a metodologia".

## Papel de cada dado no simulador (PERCURSO §4)

Tabela de 16/11, **substituída** pela de 29/11 no `docs/PERCURSO.md` §4 (casos do SINAN desde 2014):

| Dado | Fonte adotada | Papel |
|---|---|---|
| Casos prováveis por SE de início dos sintomas | Mosqlimate, base do IMDC, desde 2020 | Alvo da calibração e da avaliação |
| Temperatura semanal | Mosqlimate, ERA5-Land | Parâmetro do vetor |
| Precipitação semanal | Mosqlimate | Análise de sensibilidade |
| População por setor | IBGE, Censo 2022 | Residência dos agentes |
| Deslocamento casa-trabalho | IBGE, Censo 2022 | Parâmetro de mobilidade |
| SINAN e InfoDengue | DATASUS e InfoDengue | Conferência |

## O que falta para fechar a PoC (PERCURSO §6, em aberto em 25/11/2026)

- [ ] Responder às perguntas da revalidação (A11 §5).
- [x] Obter a série de clima até a SE 40/2026 pela API da Mosqlimate e criar a chave (A13). Os casos vêm do SINAN;
      falta o `DENGBR26`.
- [ ] Decidir entre ERA5 e ERA5-Land e registrar a correção da precipitação.
- [ ] Refazer o conjunto final com a decisão atual. **Ele ainda não existe**: os dois conjuntos versionados estão
      superados ([artefatos superados](../5-artefatos-superados.md)).
- [ ] Conferir a série adotada contra o SINAN no município escolhido, incluindo o efeito do município de notificação.
- [x] Escolher o município: Cascavel (PR), da trilha municipal do IMDC 2026 (A13).
- [ ] Versionar o `data/raw/manifest.jsonl` e registrar nele o download da base do IMDC.
- [ ] Integrar os ramos na `main`. Hoje a organização está só na branch de trabalho `registro-docker`.
- [ ] Atualizar a coluna "Situação na PoC" da tabela do Método Documental no TCC.

**Observação sobre o TCC.** A cópia `introducao-referencial` do TCC1, de 14 a 18/11, se contradiz: o texto adota o
Mosqlimate, mas a tabela "Situação na PoC" diz "SINAN, conferido com a base do IMDC". Ver
`docs/REGISTRO_CRONOLOGICO.md` §2.
