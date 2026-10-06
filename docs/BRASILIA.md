# Brasília (DF): serve para o simulador?

Avaliação pedida à parte. Brasília foi analisada **com exatamente os mesmos critérios e fontes** da
triagem nacional (relatório, seção 5.1), sem critério adicional, e os indicadores complementares são
os mesmos calculados para SJC. Dados: `outputs/triagem/triagem.csv`,
`outputs/triagem/temporadas_grandes.csv`, `outputs/brasilia/indicadores_anuais.csv` (scripts `16` e
`18`).

## Veredito

**Sim, é boa para usar.** Passa em todos os critérios da triagem (C1–C4) e está no grupo de
melhor concordância entre fontes. Dos 165 municípios aprovados, ficou em 8º.

Nesse quesito, ela é **tecnicamente equivalente a SJC**, não superior. A troca envolve três pontos:

| Aspecto | Brasília | SJC |
|---|---|---|
| Agentes a simular | 2,8 mi (4× mais) | 697 mil |
| Divisão intramunicipal | 33 RAs com nome, que coincidem com a forma de reportar da SES-DF | "setores socioeconômicos" |
| Estações INMET automáticas | 5 | nenhuma encontrada |

## Critérios da triagem

| Critério | Resultado em Brasília | Referência: SJC |
|---|---|---|
| C1 Completude (SINAN 12 de 12 anos; InfoDengue 627 de 627 semanas) | ✅ | ✅ |
| C2 Temporada epidêmica clara | ✅ 10 de 12 anos | ✅ 3 anos |
| C3 Concordância SINAN × InfoDengue `casprov` | ✅ razão mediana 0,93; mínima 0,87; Pearson semanal 0,9993 | ✅ 0,83; 0,55; 0,9998 |
| C4 Divisão intramunicipal com população (IBGE 2022) | ✅ 5.418 setores; **33 subdistritos = Regiões Administrativas**, 100% da população; 0 bairros | ✅ 1.554 setores; 35 "setores socioeconômicos" |
| C5 Casos abaixo do município em dados abertos | ⚠️ **parcial**: casos por RA só em boletins PDF da SES-DF (acumulados no ano ou incidência mensal por região de saúde; ex.: [Informativo nº 27/2019](https://www.saude.df.gov.br/documents/37101/901899/Informativo-n%C2%BA27-2019.pdf)). Sem série semanal por RA em formato aberto; o portal de dados do DF não respondeu à API CKAN | ❌ nenhum |

## Série de casos prováveis (SINAN público, residência, SE de início de sintomas)

| Ano | Prováveis | Incidência/100 mil | Pico semanal (SE) | % lab. entre confirmados | % autóctones* | % inconclusivos |
|---|---|---|---|---|---|---|
| 2014 | 11.631 | 413 | 875 (2014-19) | 98,5 | 83,1 | 5,3 |
| 2015 | 9.854 | 350 | 822 (2015-18) | 75,4 | 75,3 | 9,0 |
| 2016 | 17.663 | 627 | 1.261 (2016-06) | 73,5 | 64,5 | 20,2 |
| 2017 | 3.946 | 140 | 232 (2017-21) | 83,6 | 49,3 | 31,2 |
| 2018 | 2.411 | 86 | 104 (2018-51) | 71,4 | 34,2 | 45,0 |
| 2019 | 38.381 | 1.362 | 3.382 (2019-22) | 48,9 | 48,2 | 27,2 |
| 2020 | 47.062 | 1.670 | 2.988 (2020-15) | 82,4 | 35,1 | 13,8 |
| 2021 | 16.034 | 569 | 719 (2021-19) | 78,8 | 25,4 | 20,1 |
| 2022 | 64.704 | 2.297 | 4.307 (2022-16) | 80,3 | 22,8 | 17,3 |
| 2023 | 37.554 | 1.333 | 2.757 (2023-51) | 79,3 | 18,4 | 32,3 |
| 2024 | 264.312 | 9.381 | 22.140 (2024-08) | 29,4 | 24,6 | 25,7 |
| 2025 | 10.806 | 384 | 402 (2025-06) | 57,5 | 14,2 | 51,2 |

\* `TPAUTOCTO = 1` sobre o total de prováveis. A queda a partir de 2017 indica campo cada vez menos
preenchido como "sim". Se por "não", "indeterminado" ou vazio, **não verificado**.

Temporada sugerida, se Brasília for escolhida: **2022**.
- 64.704 prováveis; pico na SE 2022-16; 80% de confirmação laboratorial entre os confirmados.
- Começa e termina dentro do ano-calendário.
- 2014–2021 já estão extraídos para o canal endêmico.
- A de 2024 é a maior da série, mas tem só 29% de confirmação laboratorial e começa ainda em 2023
  (pico de 2.757 na SE 2023-51). Cortar por ano-calendário a dividiria em duas.

## Pontos de atenção (os mesmos verificados nos outros candidatos)

1. **Escala:** 2,8 milhões de habitantes. Se cada humano for um agente JADE, são 4× os de SJC. O
   tamanho da população não foi critério da triagem, mas pesa no custo de simulação para qualquer
   cidade grande; amostragem ou agentes representando grupos resolveriam.
2. **RAs × Censo:** o IBGE tem 33 subdistritos; o DF tem hoje 35 RAs (Arapoanga e Água Quente são
   posteriores). Em que subdistritos estavam essas duas no Censo 2022 está **não verificado**. Os
   boletins da SES-DF podem usar a divisão nova, o que exige um mapeamento.
3. **Autoctonia:** pouco preenchida desde 2017 (ver tabela). Em SJC 2024 o mesmo indicador foi
   99,7%. Não afeta a série de prováveis, mas impede separar casos importados.
4. **Inconclusivos altos em anos recentes** (32% em 2023, 51% em 2025). Eles entram em "prováveis"
   pela definição oficial, igual aos outros municípios.
5. **Notificação fora do DF:** 1,0% a 4,4% dos prováveis por ano foram notificados em outro
   município. Isso não muda a contagem por residência.
6. **Clima:** 18 semanas com temperatura nula no InfoDengue (2010–2026). Há 5 estações automáticas
   do INMET no DF (A001 Brasília desde 2000, A045, A042, A046, A047; [lista](https://apitempo.inmet.gov.br/estacoes/T)).
   SJC não tem nenhuma com o nome do município.

## Em resumo

| Pergunta | Resposta |
|---|---|
| Atende os requisitos obrigatórios? | Sim (série semanal completa, distinção de classificação e data de referência, população por setor e por RA) |
| Atende os desejáveis? | Em parte: malha e população por RA, sim; casos por RA, só em PDF; temperatura, sim (InfoDengue e INMET) |
| É melhor que SJC? | Equivalente na qualidade da série; melhor em divisão intramunicipal com nome e em clima; pior em escala de simulação |
| Recomendação | Pode substituir SJC sem perda de qualidade de dados, se você aceitar o custo de escala. A escolha é sua (pergunta 1 em `PERGUNTAS_EM_ABERTO.md`). |
