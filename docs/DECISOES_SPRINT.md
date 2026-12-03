# Decisões sobre o uso do sprint

Parte 1: o que você já decidiu. Parte 2: a evidência da quebra de definição. Parte 3: o que ainda depende de você.

## 1. Decisões tomadas

| Decisão | Registro |
|---|---|
| Série de casos | SINAN (prováveis) desde 2014, para todos os candidatos. 2010–2013 não será baixado |
| Papel do sprint | Clima, flags e referência de comparação com o IMDC |
| Temporada 2024, avaliação principal | SE 41/2023 a SE 23/2024, como o IMDC fez na prática (Fig. S1 e Fig. 2) |
| Temporada 2024, extensão | Até a SE 40/2024, com o snapshot do SINAN de 05/10/2026 |
| CNEFE | **Não baixado.** O ambiente espacial usa os agregados do Censo 2022 por setor (população e domicílios) |
| Posição dentro do setor | **Trabalho futuro** |

### Grade estatística do IBGE (verificada só por documentação, sem download)

**Já foi publicada** com dados do Censo 2022 ([Notas metodológicas 01/2025](https://biblioteca.ibge.gov.br/visualizacao/livros/liv102184.pdf); [diretório no IBGE](https://geoftp.ibge.gov.br/recortes_para_fins_estatisticos/grade_estatistica/censo_2022/)).

- **Resolução original:** células de 200 m × 200 m em áreas urbanas e 1 km × 1 km em áreas rurais.
- **Outras dimensões:** 5, 10, 50, 100 e 500 km.
- **Variáveis:** `TOTAL` (população na célula) e `TOTAL_DOM` (domicílios ocupados na célula).
- **Formato:** shapefile.
- **Ressalva:** os totais diferem um pouco do Censo. Domicílios com coordenada de baixa qualidade ficaram de fora (0,028% da população e 0,019% dos domicílios do Brasil).

É uma alternativa agregada para o trabalho futuro: dá posição mais fina que o setor, sem usar endereços individuais.

## 2. Quebra de definição em 2020 no arquivo público do Zenodo

**Achado.** No arquivo público do Zenodo ([DOI 10.5281/zenodo.13328231](https://doi.org/10.5281/zenodo.13328231)), a coluna `casos` de `dengue.csv.gz` coincide com as **notificações** do InfoDengue (com descartados) até 2019 e com os **prováveis** (`casprov`) de 2020 a 2023. O dicionário do arquivo e a Tabela S2 descrevem a coluna como prováveis em todo o período.

**Alcance.** Isso descreve o arquivo público. **Não afirma o que os modelos do sprint usaram.** A causa da troca é **não verificada**.

**Método.** Comparação semana a semana com a API do InfoDengue, só nas semanas em que `casos` e `casprov` da API diferem (`scripts/21_sprint_teste_casos.py`). Snapshot da API: 05/10/2026.

### Evidência nacional

| Ano | Municípios | Semanas comparadas | Igual a `casos` | Igual a `casprov` | Nenhuma | Total no arquivo | `casos` | `casprov` |
|---|---|---|---|---|---|---|---|---|
| 2010 | 4 | 157 | 100% | 0% | 0% | 20.901 | 20.901 | 13.535 |
| 2011 | 4 | 157 | 100% | 0% | 0% | 20.915 | 20.915 | 11.059 |
| 2012 | 4 | 162 | 100% | 0% | 0% | 23.089 | 23.089 | 12.705 |
| 2013 | 4 | 170 | 100% | 0% | 0% | 14.568 | 14.568 | 4.500 |
| 2014 | 320 | 11.793 | 100% | 0% | 0% | 615.701 | 615.701 | 369.915 |
| 2015 | 320 | 12.848 | 100% | 0% | 0% | 1.479.485 | 1.479.485 | 1.071.046 |
| 2016 | 320 | 12.072 | 100% | 0% | 0% | 1.385.379 | 1.385.379 | 937.706 |
| 2017 | 320 | 11.153 | 100% | 0% | 0% | 339.554 | 339.554 | 161.838 |
| 2018 | 320 | 10.672 | 100% | 0% | 0% | 306.032 | 306.032 | 166.576 |
| 2019 | 320 | 12.560 | 100% | 0% | 0% | 1.424.187 | 1.424.187 | 994.890 |
| 2020 | 320 | 11.581 | 0% | 100% | 0% | 472.619 | 784.554 | 472.619 |
| 2021 | 320 | 10.258 | 0% | 100% | 0% | 306.854 | 577.302 | 306.854 |
| 2022 | 320 | 13.283 | 0% | 100% | 0% | 705.289 | 1.254.864 | 705.289 |
| 2023 | 320 | 14.076 | 0% | 100% | 0% | 1.022.049 | 1.824.421 | 1.022.049 |
| 2024 (até SE 23) | 320 | 7.103 | 0,4% | 24,4% | 75,2% | 3.552.992 | 5.858.222 | 4.009.420 |

### Evidência independente: SINAN público (snapshot de 05/10/2026)

| Município | Ano | Arquivo do Zenodo | SINAN, prováveis |
|---|---|---|---|
| SJC | 2016 | 19.955 | 1.729 |
| SJC | 2018 | 6.022 | 192 |
| Brasília | 2014 | 20.004 | 11.631 |
| Recife | 2019 | 10.335 | 4.669 |

### Semana da troca
A última semana igual a `casos` é, no caso mais frequente, a 201952 (191 municípios). A primeira igual a `casprov` é a 202001 (231 municípios). Os demais têm poucos casos, então as semanas informativas são raras. Dados: `teste_casos_transicao.csv`.

### Limites
- A API foi lida em 2026. Ela pode ter sido reprocessada depois de 2024, embora a igualdade exata em todas as semanas torne isso improvável como explicação.
- 2010–2013 só tem a API como evidência, em 4 municípios.

## 3. Decisões que dependem de você

1. **Município.** Recomendo **Goiânia**. A alternativa é Brasília, com o dobro de agentes e fora dos estados do IMDC.
2. **Número de agentes no JADE.** Qual o limite prático? Goiânia tem 1.437.366 habitantes. Recomendo um teste de carga antes de fechar a escala, e decidir entre 1 agente por pessoa, amostragem ou agentes que representem grupos.
3. **Temperatura da extensão (SE 25–40/2024).** Criar uma chave de API na Mosqlimate para usar o ERA5-Land, ou aceitar `tempmed` da API, já marcada no conjunto? Recomendo a chave, se a extensão entrar no texto do TCC.
4. **SINAN × `casprov` em Goiânia.** Em 2024, são 47.417 contra 58.583. Recomendo o SINAN como principal e `casprov` como análise de sensibilidade.
5. **Início do histórico em Goiânia.** Em 2014, o SINAN tem 18.623 contra 28.425 em `casprov`, o que sugere ano incompleto. Manter 2014 no treino ou começar em 2015? Você decidiu começar em 2014 antes de ver esse número. Recomendo reavaliar.
6. **Comparação com o IMDC.** O desafio pontuou estados. Comparar seus escores só de forma qualitativa, ou agregar também para GO?
7. **Comunicar o achado.** Avisar seu orientador e, se fizer sentido, os autores do dataset sobre a quebra em 2020? Recomendo falar primeiro com seu orientador.
8. **Validação espacial.** Se ela for objetivo do TCC, Goiânia não tem casos abaixo do município. A única opção com série semanal é Recife, que não tem sinal claro em 2023 nem em 2024.
