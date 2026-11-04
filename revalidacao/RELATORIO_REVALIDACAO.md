# Revalidação das investigações de dados

Feita em 02/11/2026, na branch `revalidacao`. Só esta pasta foi alterada. Dados de referência: SINAN com snapshot de 05/10/2026; API do InfoDengue com snapshot de 02/11/2026 (6 municípios) e de 05–06/10/2026 (os demais).

**Escopo atualizado a seu pedido:** a única fonte de dados do TCC é o sprint (Zenodo 13328231). SINAN e API são apenas referências para auditá-lo.

## 1. Resumo executivo

1. **P1 confirmada, com 0 exceções:** o `casos` do sprint é igual a notificações até a SE 201952 e igual a `casprov` de SE 202001 a 202401. **O sprint não pode ser usado inteiro como série de prováveis; só a partir de 2020.**
2. **2024 é um retrato parcial:** a partir da SE 202402, o sprint vai se afastando de `casprov`, até 0,21 na SE 202423 (320 municípios).
3. Dos 45 itens classificados: **28 confirmados, 8 parciais, 1 refutado, 2 não verificáveis e 6 não priorizados**. Isso não inclui os itens fora do escopo nem os demais I não priorizados, nem a afirmação "Recife é o único".
4. **Todos os números pedidos em P2 a P8 foram reproduzidos** pelo agente às cegas, de forma exata.
5. **P9 é parcial:** a faixa de erro de 0,36 a 0,85 °C e o máximo de 4,30 °C vieram de só 5 anos. Com todos os anos: ERA5 de 0,32 a 1,15 °C; API até 5,33 °C. O ERA5 continua melhor na maior parte, mas não sempre.
6. **Refutada:** a frase "o ERA5 só perde em Brasília 2015". A API também é melhor em Recife 2016, 2017 e 2019.
7. **P12 é parcial:** as ferramentas são idênticas, mas o Pearson de 0,9999 só vale para SJC (na verdade, 0,99984), com mediana de 0,9946 nos 319 municípios.
8. **Achados novos:** Espírito Santo com 0 casos no sprint em 2021 e 481 em 2022; registros do SINAN com códigos `5399xx` fora de `530010`.
9. **O conjunto final da investigação 2 não atende mais ao escopo:** ele usa o SINAN como série principal.

## 2. Método e limites

- **P1–P11:** agente novo, às cegas, sem valores esperados, relatórios, saídas ou scripts antigos. Resultados em [`cego/RESPOSTAS.md`](cego/RESPOSTAS.md). Só comparei depois de ele terminar.
- **Demais itens:** scripts novos `r01` a `r12`, sem importar os antigos. **Não são às cegas:** fui eu que escrevi as investigações e conhecia os valores.
- **SINAN lido duas vezes:** pelo agente e por um leitor novo meu (`r03`), com o mesmo resultado em todas as contagens comparadas.
- **Limites do agente:**
  - a primeira rodada dele teve corrupção por colisão de arquivos temporários e foi descartada;
  - houve dois erros dele, corrigidos antes das tabelas finais;
  - ele abriu um script `t1.py` de outro processo na mesma pasta, que só tinha código, para diagnosticar a colisão. A causa provável é a instância dele anterior ao travamento (**não verificado**).
- **Só 320 dos 5.561 municípios** têm API local. Para o restante, a evidência é por UF, contra o SINAN.
- **Integridade:** todos os arquivos que constam no manifesto batem em MD5 e tamanho, e o zip do sprint tem o MD5 esperado (`saidas/integridade_brutos.csv`).

## 3. Afirmações

Legenda: ✅ CONFIRMADA · 🟡 PARCIAL · ❌ REFUTADA · ❔ NÃO VERIFICÁVEL · ⏸ não priorizado · 🚫 fora do escopo.

### Prioritárias

| Nº | Afirmação | Class. | Original | Recomputado | Evidência |
|---|---|---|---|---|---|
| P1 | `casos` = notificações até 2019 e = `casprov` em 2020–2023 | ✅ | 100%/0% e 0%/100% | Idem; 0 exceções em 100.160 e 67.200 semanas. Troca simultânea em 201952→202001; vale até 202401. Em 2010–2013, igual a `casos` em 646 de 646 semanas informativas (4 municípios) | `cego/q1_*.csv`; `s_q1c_exato.py`; `saidas/p1_2010_2013.csv` |
| P2 | Sprint × SINAN: SJC 2018, SJC 2016, Brasília 2014, Recife 2019 | ✅ | 6.022×192; 19.955×1.729; 20.004×11.631; 10.335×4.669 | Idem | `cego/q2_totais.csv` |
| P3 | Casos até SE 23/2024; clima até SE 24/2024 | ✅ | 202423; 202424 | Idem; o dicionário diz o inverso. O clima começa em 200952 | `cego/q3_periodos.csv` |
| P4 | Flags: descrições trocadas; treinos até a SE 40; `target_1` sem 202340 | ✅ | — | `train_1` 201001–202240; `train_2` 201001–202340; `target_1` 202241–202339; `target_2` 202341–202423. A troca é inferência a partir do conteúdo | `cego/q4_flags.csv` |
| P5 | Goiânia: dois pares de números | ✅ | 42.678×55.794; 45.467×58.583 | **Os dois estão certos; as janelas diferem:** SE 202401–23 e SE 202341–23 | `cego/q5_goiania.csv`; ver seção 4 |
| P6 | Tabela 2024 sprint × `casprov` × SINAN | 🟡 | Tabela da seção 4 de `SPRINT_AUDITORIA.md` | Todos os números iguais; mas Brasília exclui códigos `5399xx`, o que muda a leitura | `cego/q6_municipios_janelas.csv` |
| P7 | Goiânia 2014 | ✅ | 18.623×28.425 | Idem. A inferência "SINAN incompleto" segue **não verificada**: 14.855 dos 18.623 são `CLASSI_FIN=8` | `cego/q7_goiania_2014_2016.csv` |
| P8 | ES, SE 19–23: 0×13.653 | ✅ | 0×13.653 | Idem; e o zero vai de SE 16 a SE 23 | `cego/q8_*.csv` |
| P9 | Temperatura: faixas e mudanças de nível | 🟡 | 0,36–0,85 °C; até 4,30 °C; 2016 e 2020 | Estações A001, A002, A301; métrica: erro absoluto médio semanal. Todos os anos: ERA5 0,32–1,15 °C; API até 5,33 °C; saltos perto de SE 201549 e SE 202002 | `cego/q9_*.csv`; ver seção 4 |
| P10 | `precip_tot` não é total semanal | ✅ | 8×`precip_med` | Idem; INMET é 14,8 a 40,7× maior | `cego/q10_*.csv` |
| P11 | Sem `Rt` e `p_rt1` | ✅ | Ausentes | 14 colunas, sem as duas | `cego/q11_colunas_dengue.csv` |
| P12 | Ferramentas idênticas; TabNet 100%; Pearson 0,9999 | 🟡 | — | Ferramentas: idênticas em 23 contagens. TabNet: 104 de 104 semanas (2015, 2024) e total de 127.544, em HTML guardado. Anual por notificação: não recomputado. Pearson: 0,99984 em SJC; mediana 0,9946; mínimo 0,474 | `saidas/p12_*.csv` |
| P13 | Moreira | 🚫 | | | Removido a seu pedido |
| P14 | Recife por bairro | 🚫 | | | Removido a seu pedido |
| P15a | Brazil Data Commons sem dengue | ❔ | 1.334 variáveis, nenhuma de dengue | Site com erro HTTP 522 nas duas tentativas de 02/11/2026 | `saidas/web_consultas.json` |
| P15b | Base dos Dados exige login | 🟡 | Exige | O BigQuery exige conta Google e projeto ([documentação](https://basedosdados.org/docs/access_data_bq)). Outras vias de acesso: **não verificadas** | `saidas/web_consultas.json` |
| P16 | Grade do IBGE publicada; 200 m urbano, 1 km rural | ✅ | — | [Diretório oficial](https://geoftp.ibge.gov.br/recortes_para_fins_estatisticos/grade_estatistica/censo_2022/) (nota de 12/06/2025) e [Notas metodológicas 01/2025](https://biblioteca.ibge.gov.br/visualizacao/livros/liv102184.pdf), p. 6 | `saidas/web_consultas.json` |
| P17a | 165 na triagem; contagens por etapa | ✅ | 295/283/266/219/165 | Idem. **Estados do IMDC: 82 → 76/77/71/56/43** | `saidas/i17_*.csv` |
| P17b | Critério documentado e reprodutível | 🟡 | — | Reproduz só se C4 exigir mais de um subdistrito, o que o texto não diz. Com 2 subdistritos já se passa em C4, um critério fraco | `r11_i17_triagem.py` |
| P17c | Critérios "fixados antes" | ❔ | — | Critérios e resultados entraram no mesmo commit (`a083c27`) | Git |
| P18 | Goiânia e DF | ✅ | 1,44 mi e 2.310; 2,82 mi e 5.418 | 1.437.366 e 2.310; 2.817.381 e 5.418 | `saidas/p18_censo.csv` |
| P18 | Ouro Preto | 🚫 | | | Removido; ver falhas |

### Externas

| Nº | Afirmação | Class. | Resultado |
|---|---|---|---|
| X1 | IMDC avaliou 2024 até a SE 23 ou a SE 40? | ✅ inconsistência documentada | **O artigo é inconsistente.** Texto, p. 3 e p. 4: SE 41/2023 a **SE 40/2024**. Legenda da Fig. S1 (suplemento, p. 1): "weeks 41 of 2023 to **23 of 2024**". Fig. 2 (p. 8): o último rótulo do eixo é "May 2024", e a curva termina logo depois. Suplemento, p. 8 (modelo CNN-LSTM): EW 40 2024. Relatório técnico, p. 4: "52 semanas seguintes". O dado disponível acaba na SE 23, o que favorece a SE 23 como avaliação de fato (inferência) |
| X2 | Tabela S2 descreve `casos` como prováveis em todo o período? | ✅ | Sim, sem separar períodos: Dicionário, p. 1; Tabela S2, p. 23; artigo, p. 4; relatório técnico, p. 3. **Atenção:** Ganem et al., p. 9, usa `casos` = notificados e `casos_prov` = prováveis para os dados do InfoDengue |
| X2b | Fonte do clima | 🟡 divergência | Ganem, p. 4: ERA5, **0,25°**, citando Hersbach. Artigo do IMDC, p. 4: "ERA5", citando Muñoz Sabater (2019). Documentação da Mosqlimate: aponta para ERA5-Land. Relatório técnico, p. 3: "Copernicus ERA5". Minha marca "0,25° não verificado" estava errada: Ganem confirma. Os dois relatórios `Infodengue_Report` são idênticos |

### I e S

| Nº | Afirmação | Class. | Resultado e evidência |
|---|---|---|---|
| I1–I7 | Moreira | 🚫 | Fora do escopo |
| I8 | SINAN: 121 colunas; sem bairro; sem `CLASSI_FIN=5`; 30.185 (6,5%) em 2026; 213 linhas idênticas | ✅ | Tudo reproduzido (`saidas/i8_*`). Ressalva: cada arquivo só tem `SEM_PRI` do próprio ano, logo o arquivo é por ano de **sintomas**, não "≈ ano de notificação" como dizia E6 do relatório 1 |
| I13, I19, I20 | Recife; candidatos; Brasília | 🚫 | Fora do escopo |
| I9–I12, I14–I16, I18 | Demais | ⏸ | Não priorizados. I9 foi reproduzido de passagem: 1.623.172 e 18.440.513 |
| I17 | Triagem | ✅ | Ver P17a |
| S1 | 10 arquivos no zip | ✅ | `saidas/complementos.json` |
| S2 | Casos: 4.187.433; 5.561; 27; 753 | ✅ | `saidas/s2_s3.csv` |
| S3 | Clima: 4.266.620; 5.570; desde 200952 | ✅ | `saidas/s2_s3.csv` |
| S4 | 9 sem casos; 7 sem `environ` | ✅ | `cego/RESPOSTAS.md`, Q3; `saidas/complementos.json` |
| S5 | População, índices, nomes corrompidos | ⏸ | Não priorizado |
| S6 | Episcanner: 27 tabelas | ✅ | `saidas/complementos.json` |
| S7 | 61.270 duplicadas; 11 semanas na virada | ✅ | Q9; `rainy_days` das duas linhas soma 7, o que reforça a hipótese de semanas fragmentadas |
| S8 | Ponderada 0,74×0,80×1,24 °C | ⏸ | Não priorizado; o agente excluiu essas semanas |
| S9 | `rainy_days` > 7: 3.407 linhas em 26/03/2023 | ✅ | Q10 |
| S10 | Células ERA5 | ⏸ | Não priorizado |
| S11 | Razão e Pearson por período | ✅ | `saidas/s11_periodos.csv`: todos iguais |
| S12 | Salto SE 52→SE 01 | ⏸ | Não priorizado. Agente: `SEM_PRI` uma semana antes da data em 27.283 registros de 2020 e 750 de 2019; relação com o salto **não verificada** |
| S13 | Decomposição de 2024 | 🟡 | Totais confirmados; entradas, saídas e digitação não recomputados |
| S14 | Tabela por UF | ✅ | Q8 reproduz todos os valores |
| S15 | Extensão até SE 40/2024 | ✅ | Q5 e Q6 |
| S16 | API sem mudança entre 05/10 e 02/11 | 🟡 | Confirmado só até SE 202423 |
| S17 | 13 estação-anos; "ERA5 só perde em Brasília 2015" | ❌ | Valores amostrados conferem nas semanas comuns, mas a conclusão é falsa com todos os anos |
| S18 | Tabela de candidatos | ✅ | `saidas/s18_candidatos.csv`. Candidatos fora do IMDC saíram do escopo |
| S19 | Recife por bairro | ⏸ | Depende do portal retirado com P14 |
| S20 | Conjunto final: 3.135 e 12.318 | ✅ | Íntegro (`saidas/s20_final.csv`), mas superado pelo novo escopo |
| S21 | Detalhes da grade | ✅ | Nota do IBGE: `TOTAL`, `TOTAL_DOM`, 0,028% e 0,019% |
| S22 | Temperatura de Moreira | ⏸ | Depende de Moreira |

### Registradas como NÃO VERIFICÁVEL, conforme combinado
- Critérios "fixados antes" (P17c).
- Tempos de execução e datas antigas de lançamento das ferramentas.
- "Recife é o único": a busca cobriu só alguns portais.

## 4. Refutadas e parciais: causas

**P5: não houve erro de cálculo, mas de rótulo.** Na mensagem em que avisei da quebra, escrevi "2024 (até a SE 24)" para a janela de SE 202401–23. Depois usei a temporada desde a SE 202341, sem deixar clara a mudança.

| Janela | Sprint | `casprov` | SINAN |
|---|---|---|---|
| SE 202401–23 | 42.678 | 55.794 | 44.693 |
| SE 202341–23 | 45.467 | 58.583 | 47.417 |

**P6: Brasília.** Há registros com `ID_MN_RESI` `5399xx` no SINAN, que não estão em nenhum `geocode` do sprint: 13.371 na janela SE 202401–23. Somados, o SINAN iria de 256.322 para 269.693, perto do sprint (267.769). **Se forem do DF** (**não verificado**), o meu "SINAN abaixo" estaria errado. Esses códigos crescem em anos recentes: 5.528 em 2022 e 13.565 em 2024.

**P9 e S17: amostra de anos.** O script `23` baixou só 2015, 2018, 2021, 2023 e 2024, e informei o resultado como se fosse geral.

| Medida | Relatado | Com 2014–2024 |
|---|---|---|
| ERA5, faixa de erro (A001, A002, A301) | 0,36–0,85 °C | 0,32–1,15 °C (máximo em Brasília 2014) |
| API, erro máximo | 4,30 °C | 5,33 °C (Goiânia 2019) |
| Mudanças de nível | "2016 e 2020" | Perto de SE 201549 e SE 202002; a transição de 2020 não é limpa |

- **ERA5 × API:** o erro da API é menor em Recife 2016, 2017 e 2019, além de Brasília 2015.
- **Resende (A609, fora dos candidatos):** o ERA5 tem viés próprio de cerca de −2 °C, e a API é melhor em 2021–2024. Goiânia não tem esse problema.
- **Divergência de 2024 na API:** 0,75 °C no relatório contra 0,66 °C do agente em Goiânia. O relatório usou só as 23 semanas com sprint; o agente, o ano inteiro.
- **Novo:** em SE 202323–24 e 202328–46, `tempmed` da API é numericamente igual ao `temp_med` do sprint, o que sugere troca de fonte (**não verificado**).

**P12: generalização.** O 0,9999 vinha de SJC, e com arredondamento generoso. A distribuição real nos 319 municípios (`saidas/p12_pearson.csv`): mediana 0,9946; 63,9% com r ≥ 0,99; mínimo 0,474. Goiânia: 0,98948.

**P15b, P16–P17b, S13, S16:** ver tabelas acima.

### Falhas das investigações anteriores
1. **Manifesto incompleto:** não cobre sprint, `infodengue_grandes`, snapshots da API, PySUS nem TabNet.
2. **Fig. 2:** citei em `DECISOES_SPRINT.md` repetindo seu texto, sem ter olhado. Agora conferida: é compatível.
3. **Suplemento × artigo:** atribuí os "índices mensais" ao suplemento; o trecho está no artigo, p. 4.
4. **Pearson:** generalizado a partir de SJC (P12).
5. **202 × 201 setores:** a malha de Ouro Preto tem 202 linhas para 201 setores (`314610705000046` repetido). O relatório 1 somou a população em duplicidade (74.847 contra 74.821); Recife repete o padrão.
6. **Rótulo "Evidência nacional"** em `DECISOES_SPRINT.md`: eram 320 municípios, não o país.
7. **Ganem et al.:** escrevi que não servia como evidência depois de ler só o resumo. O PDF responde à resolução do clima.
8. **Orientação errada a você:** recomendei o InfoDengue como fonte principal de clima. Já estava corrigido, e agora tem mais evidência.

## 5. O que muda nas decisões

### Fonte de casos (consequência direta de P1)
**O sprint só serve como prováveis a partir de 2020.** Por UF, sprint ÷ SINAN:

| Período | Todas as UFs | AM | CE | GO | MG | PR |
|---|---|---|---|---|---|---|
| 2014–2019 | 1,22 a 4,02 | 2,01 | 1,95 | 1,26 | 1,40 | 2,60 |
| 2020–2023 | 0,91 a 1,11 | 1,00 | 1,01 | 0,96 | 1,03 | 1,03 |
| 2024 até SE 23 | 0,47 a 2,19 | 1,41 | 1,22 | 0,99 | 0,97 | 1,00 |

- **Não há fator de correção simples para antes de 2020:** a razão varia muito entre UF e ano (PR: 2,6 no período, 12,4 em 2017 e 13,0 em 2018; `saidas/lacunas_uf_ano.csv`).
- **Estados do IMDC:** nenhuma semana zerada por UF em 2014–2024. A lacuna do ES em 2021–2022 não os afeta.
- **Consequência:** com o sprint como única fonte, o histórico válido encurta muito. Para a temporada 2023, o treino tem cerca de 2,5 anos (SE 202001 a 202225). Para a 2024, cerca de 3,5 anos. Antes, partia de 2014; o IMDC treina desde 2010.
- **N0 (baseline sazonal)** é o nível mais afetado, com poucas temporadas para estimar sazonalidade.

### Protocolo
- **Temporada 2023:** alvo em SE 202241–202340; a flag `target_1` omite a 202340, então recrie a janela.
- **Temporada 2024:** avaliação até a SE 23, com três cuidados:
  - o alvo é o retrato parcial, que cai para 0,21 de `casprov` na última semana, nos 320 municípios;
  - a queda varia por estado (SE 19–23: GO 0,77; MG 0,61; PR 0,88);
  - o alvo do sprint difere do valor atual.
- **Extensão até a SE 40/2024:** **não cabe no novo escopo.** Ela dependia do SINAN como alvo, e o sprint não tem casos nem clima depois da SE 23/24.
- **Flags:** não use `train_*` diretamente; elas vão até a SE 40.

### Clima
A temperatura do sprint fica. É coerente com a decisão e mais estável que a API. As 11 semanas duplicadas precisam de tratamento.

### Recorte espacial
- **Triagem:** 43 municípios passam nos estados do IMDC (AM 1, CE 6, GO 7, MG 18, PR 11). Nenhum município foi escolhido aqui, como você pediu.
- **Critérios usam SINAN e API:** C1–C3 foram calculados com referências, não com o sprint.
- **Goiânia** passa em tudo, mas não fiz nova escolha. SJC, Ouro Preto, Resende e Recife saíram.
- **Abaixo do município:** o sprint não tem esse dado. O Censo continua necessário para o ambiente espacial.

### Artefatos a revisar depois (não alterados)
- `outputs/sprint/final/` e `DICIONARIO_SPRINT.md`: usam o SINAN como série principal.
- `SPRINT_AUDITORIA.md`, seção 8; `DECISOES_SPRINT.md`.

### Perguntas que precisam de você
1. **Histórico:** aceitar só 2020 em diante? É a única opção coerente com "só o sprint" e com uma definição única de caso.
2. **Censo:** "única fonte" vale para casos e clima, com o Censo continuando no ambiente espacial?
3. **Extensão até a SE 40/2024:** descartar, ou manter como referência fora do modelo?
4. **Comunicar o achado de P1** ao orientador e aos autores do dataset?

## 6. Reprodução

```
pip install -r revalidacao/requirements.txt
python revalidacao/r01_inmet_download.py
python revalidacao/r02_integridade.py
python revalidacao/r03_sinan_agregado.py     # retomável
python revalidacao/r05_censo.py
python revalidacao/r07_web.py
python revalidacao/r08_figuras.py            # pymupdf em D:/poc-dados-data/revalidacao/pylib
python revalidacao/r09_sprint_itens.py
python revalidacao/r11_i17_triagem.py
Rscript revalidacao/r10b_microdatasus.R
python revalidacao/r10_p12_ferramentas.py
python revalidacao/r12_complementos.py
```

Scripts do agente às cegas em `cego/` (`s_*.py`, `b_*.py`), com caminhos de trabalho em `D:\poc-dados-data\revalidacao\cego` e `D:\poc-dados-data\tmp\cego\excl_b`. Não há script `r04` nem `r06`: Moreira e Recife saíram do escopo.

## 7. Teste adicional com o portal do Recife (04/11/2026)

Pergunta: "até 2019, o `casos` do sprint é mesmo notificação, com descartados?" Scripts `r13` (portal do Recife, com descartados identificados) e `r14` (SINAN por município de notificação e de residência).

**1. Os descartados batem.** No portal, só residentes de Recife:

| Ano | Descartados no portal | API `casos` − `casprov` |
|---|---|---|
| 2015 | 7.872 | 8.565 |
| 2016 | 4.911 | 6.893 |
| 2017 | 1.490 | 1.968 |
| 2018 | 1.469 | 1.862 |
| 2019 | 2.603 | 3.162 |
| 2020 | 1.952 | 1.951 |
| 2021 | 3.540 | 3.472 |
| 2022 | 1.500 | 1.297 |
| 2023 | 2.008 | 1.912 |

A diferença entre as duas colunas da API tem o tamanho dos descartados de uma fonte independente. Isso confirma que `casos` inclui descartados. Como o sprint é igual a `casos` até 2019, o sprint também inclui.

**2. Contagem pelo município de notificação.** O sprint até 2019 fica 20–54% acima de todas as notificações de residentes no portal (2015–2019), logo não é contagem por residência. No SINAN, `casprov` da API bate com os prováveis contados pelo **município de notificação** (`ID_MUNICIP`), não pelo de residência (`ID_MN_RESI`):

| Razão `casprov` ÷ SINAN, 2015–2020 | Brasília | Goiânia | Recife | Resende | SJC |
|---|---|---|---|---|---|
| Por notificação | 1,00–1,04 | 1,00–1,01 | 1,00–1,04 | 1,00–1,06 | 1,00–1,01 |
| Por residência | 1,03–1,08 | 0,97–1,07 | 1,23–1,93 | 1,08–2,83 | 1,04–1,31 |

Fonte: `saidas/r14_casprov_x_municipio.csv`.

Em 2021–2023 a concordância piora (SJC 2023: 1,49; Goiânia 2021: 0,85), e 2014 também diverge (Goiânia e Recife: 1,4). Causa **não verificada**. É uma comparação anual, não semanal.

**Conclusão.** A hipótese mais provável, sustentada pelos dois testes, é:
- até 2019, o sprint traz notificações com descartados;
- de 2020 a 2023, traz prováveis;
- nos dois períodos, **pelo município onde o caso foi notificado**, não onde a pessoa mora.

O dicionário não informa isso. Não é prova completa: a documentação do InfoDengue sobre o município usado não foi verificada.

**Consequência para o TCC:** em municípios que atendem gente de fora, como capitais e polos regionais, o sprint conta casos de não residentes. A população do Censo é de residentes, então a incidência calculada com o sprint fica inflada nesses municípios. Recife é o caso extremo: 1,2 a 1,9× em 2015–2020. Em Goiânia, o efeito é pequeno nesses anos.

## 8. Metadados do SINAN, código do InfoDengue e CNES (04/11/2026)

**Documentação oficial do SINAN.** FTP do DATASUS, `/dissemin/publicos/SINAN/DOCS/Docs_TAB_SINAN.zip`; MD5 em `saidas/docs_datasus.jsonl`.
- O dicionário de dengue (`DENGON_DIC_DADOS.pdf`, rev. 21/10/2015) e a ficha definem `CLASSI_FIN` = 5 como "Descartado".
- O manual de normas e rotinas (2ª ed.) diz que a notificação "deverá ser realizada sempre pelo **município notificante**, independentemente do local de residência do paciente". O registro vai ao município de residência pelo "fluxo de retorno". A chave do registro inclui o "município notificante".
- **Nenhum documento do pacote diz que o arquivo público exclui os descartados.** O procedimento de acesso aos microdados (`POP_I_Acesso_a_Microdados_5.pdf`) fala só em anonimização. A ausência de `CLASSI_FIN = 5` segue sendo uma constatação nos dados, sem documento que a explique.
- A atualização de 04/11/2026 da pasta FINAIS não alterou os arquivos de dengue: datas e tamanhos iguais aos do snapshot.

**Código do InfoDengue** ([AlertaDengue/AlertaDengue](https://github.com/AlertaDengue/AlertaDengue), consultado em 04/11/2026):
- `AlertaDengue/ingestion/sinan_specs.py`: `"ID_MUNICIP": "municipio_geocodigo"`. `ID_MN_RESI` só aparece como sinônimo, para quando `ID_MUNICIP` falta.
- `containers/postgres/sql_history/public_municipio_notificacao/README.md`: a tabela se chama `municipio_notificacao`, com chave `(NU_NOTIFIC, DT_NOTIFIC, ID_AGRAVO, ID_MUNICIP)`.
- **Ressalva:** esse código é de 2026 (criado em 30/01/2026), posterior ao sprint (2024). Ele mostra o funcionamento atual. Que o pipeline de 2024 fosse igual é **não verificado**, embora os números da seção 7 sejam compatíveis com isso.
- Há um comando que preenche `casprov` retroativamente a partir de arquivo externo (`backfill_casprov.py`, abril de 2026). Ele pode ter alterado os valores de `casprov` da API em anos antigos; efeito **não verificado**.

**CNES** (`r15`). Cruzei `ID_UNIDADE` (código CNES da unidade notificadora) com o município da unidade nos arquivos ST de dezembro de 2019 e 2023 (PE e GO):

| Ano | Município | Notificados ali | Unidade no mesmo município que `ID_MUNICIP` | Não residentes entre os notificados | Residentes notificados em outro município |
|---|---|---|---|---|---|
| 2019 | Recife | 7.157 | 99,76% | 2.774 (38,8%) | 286 |
| 2019 | Goiânia | 33.570 | 100% | 2.571 (7,7%) | 2.460 |
| 2023 | Recife | 2.435 | 100% | 1.048 (43,0%) | 50 |
| 2023 | Goiânia | 20.797 | 100% | 2.425 (11,7%) | 1.860 |

Prováveis do SINAN público. De 95% a 100% das unidades foram encontradas no CNES.

**Conclusão.**
- `ID_MUNICIP` é o município da unidade notificadora.
- O InfoDengue conta por esse campo.
- Em Recife, cerca de 40% dos casos notificados são de não residentes.
- Em Goiânia, as entradas (não residentes notificados na cidade) e as saídas (residentes notificados fora) quase se compensam: efeito líquido de +0,3% em 2019 e +2,8% em 2023.
