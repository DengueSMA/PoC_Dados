# A09 — Triagem nacional (319 municípios) e avaliação de Brasília

| Campo | Valor |
|---|---|
| Etapa (Gil) | 4. Seleção e organização |
| Data | 06/10/2026 (commit). O RELATORIO §5.1 não traz data própria. |
| Origem | Commit `a083c27` (06/10/2026 14:13 −03): "Caminho percorrido, triagem nacional (319 municípios) e avaliação de Brasília" |
| Pergunta | Sem depender da escolha de Moreira nem da sorte da busca, quais municípios com 100 mil habitantes ou mais atendem a critérios fixos? E Brasília, avaliada a pedido? |
| Fontes e ferramentas | SINAN público 2014–2025 (18.440.513 registros conferidos); InfoDengue `casprov`; IBGE Censo 2022; portais CKAN, busca na web e TabNet municipais (C5) |
| Scripts | [`14_sinan_nacional.py`](../../../scripts/14_sinan_nacional.py), [`15_infodengue_grandes.py`](../../../scripts/15_infodengue_grandes.py), [`16_triagem.py`](../../../scripts/16_triagem.py), [`17_c5_portais.py`](../../../scripts/17_c5_portais.py), [`18_brasilia.py`](../../../scripts/18_brasilia.py) |
| Saídas | [`outputs/triagem/`](../../../outputs/triagem) (`universo.csv`, `triagem.csv`, `c5_portais.csv`) e [`outputs/brasilia/`](../../../outputs/brasilia) |
| Relatórios | [`docs/RELATORIO.md`](../../../docs/RELATORIO.md) §5.1–5.2 e [`docs/BRASILIA.md`](../../../docs/BRASILIA.md) |

## Resultado (citações do relatório)

**Aprovados em cada critério:**

| Critério | Tipo | Aprovados |
|---|---|---|
| C1 Completude | eliminatório | 295 |
| C2 Temporada epidêmica clara | eliminatório | 283 |
| C1 e C2 juntos | — | 266 |
| C3 Concordância | alerta | 219 dos 266 |
| C4 Divisão intramunicipal com população | desejável | **165** dos 219 |

**Posições na lista de 165.** Goiânia ficou em 1º, Brasília em 8º, SJC em 106º e Recife em 237º.

O relatório adverte: "a posição dentro dos 165 não mede qualidade". Isso porque a ordenação premia municípios
endêmicos, com muitos anos epidêmicos, e não a existência de uma temporada clara.

**C5 (casos abaixo do município em dados abertos):**
- Recife tem série semanal por bairro.
- O Rio de Janeiro tem bairro × mês no TabNet municipal.
- Outros municípios têm só boletins em PDF.

**Brasília.** "Sim, é boa para usar": passa em C1–C4 e é "tecnicamente equivalente a SJC". A troca teria custo: 2,8
milhões de agentes contra 697 mil.

## Status: triagem mantida; município escolhido em A13 (Cascavel, 29/11/2026)

**Revalidação (A11):**
- **P17a ✅:** as contagens 295/283/266/219/165 foram reproduzidas. Restringindo aos estados do IMDC, o funil vai de 82 municípios para 76/77/71/56/43.
- **P17b 🟡:** a triagem só reproduz se C4 exigir mais de um subdistrito, o que o texto não diz. Com 2 subdistritos já se passa em C4, um critério fraco.
- **P17c ❔:** não dá para verificar se os critérios foram "fixados antes", porque critérios e resultados entraram no mesmo commit (`a083c27`).
- **P6 🟡:** os números de Brasília conferem, mas há registros com código `5399xx` que mudam a leitura da comparação com o SINAN.

**Sequência da escolha:**
- Em 02/11, a A10 recomendou Goiânia.
- Depois da revalidação, "nenhum município foi escolhido": 43 passam nos estados do IMDC, e Goiânia passa em todos ([decisão atual](../decisao-atual.md)).
