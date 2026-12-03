# RESULTADOS — Movimento pendular (deslocamento casa-trabalho) como insumo da simulação

**Contexto para quem lê sem acesso à sessão original**: o TCC propõe um simulador multiagente de dengue em que cada
pessoa tem uma residência e um **lugar de atividade**, onde passa uma fração `φ` do tempo, sorteado até `d` células da
residência (Proposta do TCC, seção de arquitetura do ambiente; `φ` e `d` ainda são `[A PREENCHER]`). Os municípios
do estudo são **São José dos Campos/SP (3549904), Ouro Preto/MG (3146107) e Resende/RJ (3304201)** (ver
`../infodengue/RESULTADOS-infodengue.md`). Esta investigação levanta bases de dados sobre o **movimento pendular**
(deslocamento regular entre residência e trabalho ou estudo) que possam dar valores a `φ`, a `d` e à escolha do
lugar de atividade, e confere os números que seriam citados no TCC.

**Ambiente**: worktree `mobilidade`, branch `poc-dados/mobilidade`, criada a partir de `main` com
`git worktree add mobilidade -b poc-dados/mobilidade main`, executado de dentro de `POC-dados`; a linha `mobilidade/`
foi acrescentada a `.git/info/exclude`, como nas worktrees `geo`, `infodengue` e `sinan`.

Todas as fontes baixadas estão em `raw/fontes/` e as consultas ao SIDRA em `raw/sidra/` (reproduzíveis com
`python raw/sidra/consultar_sidra.py`). Data da investigação: 16/11/2026.

---

## 1. Resumo

| Base | Escala | Cobre os municípios do estudo? | Situação |
|---|---|---|---|
| Censo 2022 — Deslocamentos para trabalho e para estudo (IBGE) | Entre municípios; tempo de deslocamento | **Sim** (tabelas SIDRA 10329 e 10331) | Números nacionais conferidos no PDF; valores dos 3 municípios extraídos da API |
| PDAD 2021 (IPEDF/Codeplan) | Entre regiões administrativas do DF | Não (só DF) | Gráfico do local de trabalho conferido no PDF; serve de exemplo de método |
| Pesquisa Origem-Destino 2023 (Metrô SP) | Entre zonas OD da RMSP | Não (só RMSP) | Não baixada; descrita por fontes secundárias |
| Pesquisa OD de São José dos Campos (2011; nova em coleta em 2026) | Entre zonas do município | **Sim, só SJC** | Existência confirmada no portal da prefeitura; dados não baixados |

**Conclusão**: para os três municípios, o Censo 2022 dá a fração de ocupados que trabalha **em casa**, **no próprio
município** e **em outro município**, a frequência de retorno e a distribuição do **tempo de deslocamento**. Ele
**não** dá fluxos dentro do município (de um bairro para outro). Só São José dos Campos tem uma pesquisa OD própria
com zonas; para Ouro Preto e Resende não foi encontrada fonte de fluxos internos.

---

## 2. Censo 2022 — números nacionais (conferidos no PDF)

Fonte: IBGE. *Censo Demográfico 2022: Deslocamentos para trabalho e para estudo — Resultados preliminares da
amostra*. Rio de Janeiro: IBGE, 2025. Arquivo `raw/fontes/ibge2025censo_deslocamentos.pdf` (105 p.), baixado de
`https://biblioteca.ibge.gov.br/visualizacao/livros/liv102210.pdf`.

| Afirmação | Valor | Onde (página do PDF) |
|---|---|---|
| Ocupados que trabalham no próprio município de residência | 76,6 milhões (88,4%): 71,4% fora do domicílio e 16,9% no domicílio | p. 37 |
| Ocupados que trabalham em outro município | 9,3 milhões (10,7%) | p. 38 |
| Desses, retornam do trabalho para casa 3 dias ou mais na semana | 7,9 milhões (85,8%) | p. 38 |
| No estado de SP, pessoas que trabalham em outro município | 2,8 milhões | divulgação, p. 6 (`ibge2025censo_deslocamentos_divulgacao.pdf`) |
| Brasília/DF: uso de ônibus no deslocamento para o trabalho | 35,8% | p. 69–70 |

Observações:
- São **resultados preliminares da amostra**, estimados por áreas de ponderação.
- O Censo 2022 manteve as perguntas de 2010 (pendularidade e tempo habitual) e acrescentou o meio de transporte em
  que se passa mais tempo e a frequência de retorno ao domicílio.
- No SIDRA, os resultados saem por Brasil, Grandes Regiões, UF, Concentrações Urbanas, Regiões Geográficas e
  municípios. **Não foi localizada** uma tabela pública de **município de residência × município de trabalho**
  (a matriz de fluxos entre pares de municípios); as tabelas usadas abaixo dão só "outro município", sem destino.

---

## 3. Censo 2022 — os três municípios do estudo (SIDRA)

Consulta: `raw/sidra/consultar_sidra.py` → `raw/sidra/t10329_local_retorno.json`, `raw/sidra/t10331_tempo.json`,
`raw/sidra/resumo.csv`. Códigos de classificação conferidos nos metadados (`raw/sidra/meta_10329.json`,
`raw/sidra/meta_10331.json`): c469 = local de exercício do trabalho principal; c2087 = retornam 3 dias ou mais;
c537 = tempo habitual de deslocamento.

### 3.1 Local de exercício do trabalho principal (Tabela 10329, % dos ocupados de 10 anos ou mais)

| Local | São José dos Campos | Ouro Preto | Resende |
|---|---|---|---|
| Ocupados (pessoas) | 331.602 | 36.975 | 62.000 |
| No município de residência | 91,00% | 87,37% | 88,80% |
| — no próprio domicílio | 15,86% | 11,20% | 13,20% |
| — fora do domicílio | 75,15% | 76,17% | 75,59% |
| Em outro município | 5,94% | 10,78% | 9,21% |
| País estrangeiro | 0,03% | – | 0,04% |
| Mais de um município ou país | 0,65% | 0,64% | 0,39% |

### 3.2 Quem trabalha em outro município: retorno 3 dias ou mais por semana (Tabela 10329, pessoas)

| | São José dos Campos | Ouro Preto | Resende |
|---|---|---|---|
| Total em outro município | 19.693 | 3.986 | 5.710 |
| Retornam 3+ dias/semana (pendulares) | 16.027 (81%) | 3.439 (86%) | 4.967 (87%) |
| Não retornam 3+ dias | 3.648 | 548 | 732 |

(As somas Sim + Não diferem do total em até 18 pessoas, para mais ou para menos, por arredondamento da expansão
da amostra.)

### 3.3 Tempo habitual de deslocamento casa-trabalho (Tabela 10331, %)

Universo da tabela: ocupados de 10 anos ou mais que, no trabalho principal, trabalhavam fora do domicílio (título
da tabela em `meta_10331.json`).

| Tempo | São José dos Campos | Ouro Preto | Resende |
|---|---|---|---|
| Até 5 min | 5,47 | 7,77 | 8,25 |
| 6 a 15 min | 22,89 | 21,99 | 24,58 |
| Mais de 15 min a 30 min | 34,95 | 32,90 | 37,40 |
| Mais de 30 min a 1 h | 25,15 | 25,24 | 23,16 |
| Mais de 1 h a 2 h | 9,55 | 10,01 | 4,77 |
| Mais de 2 h a 4 h | 0,74 | 0,75 | 0,86 |
| Mais de 4 h | 0,28 | 0,39 | 0,40 |

Até meia hora: 63,3% (SJC), 62,7% (Ouro Preto), 70,2% (Resende).

### 3.4 Disponibilidade para outras escalas (UFs e qualquer município)

A mesma tabela 10329 responde para as 27 UFs (`n3/all`) e para qualquer município (`n6/<código>`); a consulta por
UF está salva em `raw/sidra/t10329_ufs.json` (classificação c469, categorias 12167 e 12188, sem filtro de retorno —
com o filtro c2087/79176 os percentuais vêm como "..."). Exemplos (% dos ocupados):

| UF | No município de residência | Em outro município | Pessoas em outro município |
|---|---|---|---|
| Goiás | 83,64% | 13,42% | 456.179 |
| Minas Gerais | 87,99% | 9,56% | 915.129 |
| Paraná | 86,01% | 10,79% | 610.693 |
| São Paulo | 82,66% | 13,26% | 2.822.021 |
| Rio de Janeiro | 83,81% | 12,08% | 823.524 |
| Distrito Federal | 95,98% | 1,69% | 23.473 |

O valor de São Paulo confere com os "2,8 milhões" da divulgação do IBGE (seção 2). Se o estudo passar a usar os
estados do IMDC, os dados de "quem sai do município" existem para todos os municípios desses estados; o que
**continua faltando** é o **destino** (matriz município de residência × município de trabalho), necessário para
simular fluxos entre municípios.

---

## 4. PDAD 2021 — Distrito Federal (exemplo de fluxo dentro de uma cidade)

Fonte: IPEDF/Codeplan. *PDAD 2021 — Distrito Federal* (apresentação, publicada em 13/05/2022), arquivo
`raw/fontes/ipedf2022pdad_apresentacao.pdf`, slide 21 ("PDAD 2018 vs PDAD 2021: Moradores", gráfico "Local do
trabalho principal"), conferido visualmente:

| Local do trabalho principal (moradores do DF) | 2018 | 2021 |
|---|---|---|
| Plano Piloto | 41,1% | 40,7% |
| Outra RA | 33,9% | 26,8% |
| Própria RA | 25,0% | 32,5% |

- O valor de 40,7% noticiado pela imprensa (Metrópoles) **confere**. O número "94,6%" que aparece na mesma notícia
  **não foi encontrado** em nenhuma das duas apresentações baixadas (DF e UPT Central) e não deve ser citado sem
  outra fonte.
- O slide não explicita o denominador; pela notícia, é a população economicamente ativa (14 anos ou mais). Conferir
  nos microdados (`pdad2021.codeplan.df.gov.br`) antes de citar.
- A PDAD não cobre os municípios do estudo; serve como exemplo do tipo de dado que permitiria sortear o lugar de
  atividade a partir de uma matriz origem-destino.

---

## 5. Pesquisas Origem-Destino

- **RMSP (Metrô SP, OD 2023)**: coleta de agosto de 2023 a maio de 2024, 38 municípios, cerca de 79 mil pessoas, em
  torno de 35 milhões de viagens diárias, resultados divulgados em fevereiro de 2025 (fontes secundárias: Diário do
  Transporte, Brasil de Fato). Não baixada nem conferida; não confirmado se os microdados de 2023 estão no portal de
  transparência do Metrô. Não cobre os municípios do estudo.
- **São José dos Campos**: OD domiciliar de 2011 (IPPLAN, cerca de 4 mil domicílios, abril a setembro de 2011) e uma
  nova OD domiciliar em coleta desde agosto de 2026 (cerca de 7 mil famílias), segundo o portal da prefeitura
  (`sjc.sp.gov.br`, notícias de 15/06/2026 e 03/08/2026; página de arquivos do projeto do transporte público). **Não
  baixada**: é a única fonte encontrada de fluxos **dentro** de um dos municípios do estudo.
- **Ouro Preto e Resende**: nenhuma pesquisa OD encontrada nesta investigação (busca não exaustiva).

---

## 6. Implicações para a parametrização do simulador

1. **Quem tem lugar de atividade.** Os ocupados que trabalham no próprio domicílio (15,9% em SJC, 11,2% em Ouro
   Preto, 13,2% em Resende) não têm um segundo lugar de exposição por trabalho: para eles, `φ = 0` no trabalho. É um
   valor medido, utilizável já.
2. **Saída do domínio simulado.** A grade cobre um município. Quem trabalha em outro município (5,9% a 10,8%) passa
   parte do tempo fora da grade, onde a exposição não é simulada. Opções: (a) ignorar, como hipótese registrada;
   (b) tratar esse tempo como exposição a uma força de infecção externa, fixa ou tirada da série do município de
   destino; (c) testar (a) × (b) na análise de sensibilidade.
3. **Distância `d`.** O Censo dá **tempo**, não distância. Converter tempo em células exige supor velocidade e meio
   de transporte (hipótese a registrar). A distribuição de tempos pode, no mínimo, servir de checagem: com o `d`
   escolhido, a distribuição de distâncias simuladas deve ser compatível com a maioria dos deslocamentos de até
   meia hora.
4. **Escolha do lugar de atividade.** Sem matriz origem-destino interna, o sorteio uniforme até `d` células continua
   sendo hipótese. Em SJC, a OD de 2011 (ou a de 2026, quando publicada) permitiria sortear o destino pela matriz de
   zonas, como no exemplo da PDAD para o DF.
5. **Escopo do Censo.** Os dados cobrem **trabalho**. Estudo tem pergunta própria no Censo (município do local de
   estudo, tabela SIDRA diferente, não consultada aqui), e crianças e não ocupados ficam fora destas tabelas.

---

## 7. Pendências

- [ ] Verificar no SIDRA se existe tabela pública de **município de residência × município de trabalho** (fluxo por
      par de municípios) para o Censo 2022.
- [ ] Consultar a tabela de **deslocamento para estudo** por município (Censo 2022) para os três municípios.
- [ ] Obter os dados da OD 2011 de São José dos Campos (página de arquivos do projeto do transporte público) e
      acompanhar a publicação da OD 2026.
- [ ] Confirmar o denominador do gráfico da PDAD nos microdados, se o exemplo do DF for citado.
- [ ] Decidir, no TCC, entre as opções do item 6.2 e registrar a hipótese de conversão tempo → distância (item 6.3).

## 8. Arquivos

| Caminho | Conteúdo |
|---|---|
| `raw/fontes/ibge2025censo_deslocamentos.pdf` | Livro do IBGE (2025), 105 p. |
| `raw/fontes/ibge2025censo_deslocamentos_divulgacao.pdf` | Apresentação de divulgação do IBGE, 36 p. |
| `raw/fontes/ipedf2022pdad_apresentacao.pdf` | PDAD 2021 — DF, 23 p. |
| `raw/fontes/ipedf2022pdad_central.pdf` | PDAD 2021 — UPT Central, 23 p. |
| `raw/sidra/consultar_sidra.py` | Consulta reproduzível das tabelas 10329 e 10331 |
| `raw/sidra/t10329_local_retorno.json`, `raw/sidra/t10331_tempo.json` | Respostas brutas da API do SIDRA |
| `raw/sidra/meta_10329.json`, `raw/sidra/meta_10331.json` | Metadados das tabelas (códigos das classificações) |
| `raw/sidra/resumo.csv` | Resumo tabular usado nas seções 3.1 a 3.3 |
