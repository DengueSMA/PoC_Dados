# Respostas: recálculo a partir dos dados brutos

Gerado por `s_relatorio.py`. As tabelas são lidas dos CSVs da mesma pasta. Data de execução: 2026-11-02.

## Notas gerais de execução

**Colisão na pasta de trabalho.** Enquanto eu trabalhava, outro processo usou `D:\poc-dados-data\tmp\cego\` e `D:\poc-dados-data\revalidacao\cego\`: apareceram ali `dengue.parquet`, `comum.py`, `t1.py` e `__pycache__`, que não escrevi. Na minha primeira extração, `DENGBR15` e `DENGBR16` vieram com bytes de flag e `ID_AGRAVO` sem sentido (por exemplo, flag `"0"`–`"9"`, 28.546 registros em `DENGBR15`), e um arquivo de saída sumiu. Descartei essa rodada inteira e repeti tudo em `D:\poc-dados-data\tmp\cego\excl_b\`, onde nenhum registro apresentou o problema (flag 32 em todos, em todos os arquivos). Portanto, a corrupção veio da concorrência de escrita, não dos DBC. Nenhum número abaixo vem da primeira rodada. Abri `t1.py` uma vez para diagnosticar a colisão; ele só contém código, sem resultados. Não li `comum.py` nem `dengue.parquet`, nem usei nada deles.

**Erro meu corrigido.** A primeira versão de `s_q9b_inmet.py` trocou as colunas de temperatura e precipitação, por causa da ordem de `usecols`. O erro ficou visível num MAE de ~22 °C e foi corrigido antes de qualquer tabela abaixo.

**Fontes da API.** Snapshot de 2026-11-02 para os 6 municípios (Goiânia, Brasília, SJC, Ouro Preto, Recife, Resende) e `infodengue_grandes` para os outros 314, somando 320 municípios. São 320, e não 319, porque Ouro Preto não está em `infodengue_grandes` (3146107). Os arquivos nominais de 2026-10-05 não foram usados nas tabelas, pois os 4 municípios têm snapshot. Não há duplicatas de `SE` em nenhum arquivo. `data_iniSE` coincide com `date` do sprint em todas as 174.400 linhas comparadas. Até SE 202423, snapshot e arquivo anterior são idênticos nos 6 municípios:

| municipio | arq | n | dif_casos | dif_casprov | soma_casprov_o | soma_casprov_s | dif_temp |
|---|---|---|---|---|---|---|---|
| Goiânia | 5208707.csv | 545 | 0 | 0 | 428803 | 428803 | 0 |
| Brasília | 5300108.csv | 545 | 0 | 0 | 545228 | 545228 | 0 |
| São José dos Campos | 3549904.csv | 545 | 0 | 0 | 119618 | 119618 | 0 |
| Recife | 2611606.csv | 545 | 0 | 0 | 85321 | 85321 | 0 |
| Resende | 3304201.csv | 545 | 0 | 0 | 25218 | 25218 | 0 |
| Ouro Preto | ouro_preto_2026-10-05.csv | 545 | 0 | 0 | 3567 | 3567 | 0 |

**SINAN.** Foram usados os 13 arquivos `DENGBR14`…`DENGBR26`.

- **Registros apagados:** 0 em todos os arquivos. O número de registros no cabeçalho é igual ao físico.
- **`CLASSI_FIN = 5`:** não existe em nenhum arquivo (contagem 0). Os valores são vazio, `0`, `8`, `10`, `11`, `12`. Portanto, "prováveis" (`CLASSI_FIN` ≠ 5) é, nestes arquivos, o conjunto de todos os registros. Contagens por arquivo:

| arquivo | (vazio) | 0 | 10 | 11 | 12 | 8 |
|---|---|---|---|---|---|---|
| DENGBR14 | 861 | 0 | 446321 | 8605 | 786 | 87345 |
| DENGBR15 | 205 | 0 | 1291376 | 21886 | 1804 | 307901 |
| DENGBR16 | 1323 | 0 | 1034023 | 9397 | 1002 | 404339 |
| DENGBR17 | 458 | 0 | 161957 | 2803 | 325 | 73852 |
| DENGBR18 | 520 | 0 | 191568 | 4493 | 432 | 65598 |
| DENGBR19 | 2621 | 4 | 1283887 | 20270 | 1581 | 237889 |
| DENGBR20 | 1561 | 223 | 802804 | 9720 | 935 | 160599 |
| DENGBR21 | 902 | 232 | 450359 | 4909 | 450 | 83197 |
| DENGBR22 | 1482 | 330 | 1233766 | 18924 | 1548 | 149045 |
| DENGBR23 | 3384 | 8112 | 1401419 | 23668 | 1686 | 207687 |
| DENGBR24 | 7924 | 0 | 5904136 | 101392 | 8831 | 542641 |
| DENGBR25 | 1181 | 1646 | 1444481 | 35105 | 2687 | 158115 |
| DENGBR26 | 30185 | 4091 | 349185 | 11892 | 768 | 69202 |

- **Ano da SE:** cada arquivo contém somente registros com os 4 primeiros dígitos de `SEM_PRI` iguais ao seu ano (`sinan_anoSE_por_arquivo.csv`). Nenhuma semana aparece em arquivo de outro ano.
- **`SEM_PRI` × `DT_SIN_PRI`:** conferi com um calendário epidemiológico próprio (primeira semana contém ≥ 4 dias de janeiro). `DENGBR20` tem 27.283 registros (2,8%) com `SEM_PRI` uma semana **antes** da semana da data, e `DENGBR19` tem 750 (por exemplo, `SEM_PRI` 201952 para data em 202001). Nos demais, são poucas dezenas ou menos. Nenhuma pergunta usa 2020; as outras usam `SEM_PRI`, como pedido.

| arquivo | registros | data_invalida_ou_vazia | sem_igual_calendario | sem_diferente |
|---|---|---|---|---|
| DENGBR14 | 543918 | 2 | 543914 | 2 |
| DENGBR15 | 1623172 | 32 | 1623133 | 7 |
| DENGBR16 | 1450084 | 40 | 1450028 | 16 |
| DENGBR17 | 239395 | 2 | 239393 | 0 |
| DENGBR18 | 262611 | 8 | 262603 | 0 |
| DENGBR19 | 1546252 | 7 | 1545495 | 750 |
| DENGBR20 | 975842 | 0 | 948559 | 27283 |
| DENGBR21 | 540049 | 19 | 540030 | 0 |
| DENGBR22 | 1405095 | 51 | 1404984 | 60 |
| DENGBR23 | 1645956 | 0 | 1645953 | 3 |
| DENGBR24 | 6564924 | 0 | 6564922 | 2 |
| DENGBR25 | 1643215 | 0 | 1643215 | 0 |
| DENGBR26 | 465323 | 0 | 465323 | 0 |

- **`ID_AGRAVO` vazio:** 11.218 registros de `DENGBR22`, 11.175 deles com residência no ES (código 32). Foram mantidos, pois os demais campos estão íntegros.
- **`ID_MN_RESI` fora do sprint:** códigos `5399xx` não entram em 530010; veja Q6 e Q8.

---

## Q1. Sprint × API (`casos`, `casprov`)

**Método:** junção interna de `dengue.csv.gz` com a API por (`geocode`, `epiweek`=`SE`), de 201401 a 202423 (a API começa em 201401). Igualdade exata de inteiros. Script: `s_q1.py`, `s_q1b.py`.

**Todas as semanas:**

| ano | municipios | semanas | pct_eq_casos | pct_eq_casprov | pct_eq_ambas | pct_nenhuma | total_sprint | total_api_casos | total_api_casprov |
|---|---|---|---|---|---|---|---|---|---|
| 2014 | 320 | 16960 | 100 | 30.466 | 30.466 | 0 | 615701 | 615701 | 369915 |
| 2015 | 320 | 16640 | 100 | 22.788 | 22.788 | 0 | 1479485 | 1479485 | 1071046 |
| 2016 | 320 | 16640 | 100 | 27.452 | 27.452 | 0 | 1385379 | 1385379 | 937706 |
| 2017 | 320 | 16640 | 100 | 32.975 | 32.975 | 0 | 339554 | 339554 | 161838 |
| 2018 | 320 | 16640 | 100 | 35.865 | 35.865 | 0 | 306032 | 306032 | 166576 |
| 2019 | 320 | 16640 | 100 | 24.519 | 24.519 | 0 | 1424187 | 1424187 | 994890 |
| 2020 | 320 | 16960 | 31.716 | 100 | 31.716 | 0 | 472619 | 784554 | 472619 |
| 2021 | 320 | 16640 | 38.353 | 100 | 38.353 | 0 | 306854 | 577302 | 306854 |
| 2022 | 320 | 16640 | 20.174 | 100 | 20.174 | 0 | 705289 | 1254864 | 705289 |
| 2023 | 320 | 16640 | 15.409 | 100 | 15.409 | 0 | 1022049 | 1824421 | 1022049 |
| 2024 | 320 | 7360 | 2.908 | 26.073 | 2.5 | 73.519 | 3552992 | 5858222 | 4009420 |
| total | 320 | 174400 | 67.693 | 56.113 | 26.908 | 3.103 | 11610141 | 15849701 | 10218202 |

**Só semanas com `casos` ≠ `casprov` na API:**

| ano | municipios | semanas | pct_eq_casos | pct_eq_casprov | pct_eq_ambas | pct_nenhuma | total_sprint | total_api_casos | total_api_casprov |
|---|---|---|---|---|---|---|---|---|---|
| 2014 | 316 | 11793 | 100 | 0 | 0 | 0 | 608005 | 608005 | 362219 |
| 2015 | 319 | 12848 | 100 | 0 | 0 | 0 | 1461781 | 1461781 | 1053342 |
| 2016 | 319 | 12072 | 100 | 0 | 0 | 0 | 1364176 | 1364176 | 916503 |
| 2017 | 315 | 11153 | 100 | 0 | 0 | 0 | 330456 | 330456 | 152740 |
| 2018 | 313 | 10672 | 100 | 0 | 0 | 0 | 296537 | 296537 | 157081 |
| 2019 | 320 | 12560 | 100 | 0 | 0 | 0 | 1409006 | 1409006 | 979709 |
| 2020 | 317 | 11581 | 0 | 100 | 0 | 0 | 461392 | 773327 | 461392 |
| 2021 | 316 | 10258 | 0 | 100 | 0 | 0 | 298274 | 568722 | 298274 |
| 2022 | 319 | 13283 | 0 | 100 | 0 | 0 | 699329 | 1248904 | 699329 |
| 2023 | 320 | 14076 | 0 | 100 | 0 | 0 | 1011468 | 1813840 | 1011468 |
| 2024 | 319 | 7103 | 0.422 | 24.426 | 0 | 75.151 | 3545498 | 5848940 | 4000138 |
| total | 320 | 127399 | 55.831 | 39.979 | 0 | 4.19 | 11485922 | 15723694 | 10092195 |

**Há mudança no tempo? Sim, duas.**

1. **Entre SE 201952 e 202001.** Até 201952, o sprint é igual a `casos` em todas as 100.160 semanas comparadas (0 exceções nos 320 municípios). De 202001 a 202401, é igual a `casprov` em todas as 67.200 semanas (0 exceções). A mudança é simultânea: nenhum município tem semana "só `casprov`" antes de 202001 (`n_so_casprov_ate_2019` = 0 nos 320), e nenhum tem semana "só `casos`" de 202001 a 202401. A variação aparente de `prim_so_casprov` entre municípios (202001 em 231; até 202113 no extremo) só reflete a primeira semana em que as duas colunas diferem naquele município.
2. **A partir de SE 202402.** O sprint deixa de coincidir com `casprov`. Em 202401, o acordo é de 100%; em 202402, de 57,8%; em 202423, de 5,0%. Mas o sprint também não vira `casos`: 73,5% das semanas de 2024 não são iguais a nenhuma das duas. Em totais, sprint/`casprov` fica em 1,01–1,02 até 202405, cai para 0,80 em 202418 e para 0,21 em 202423.

| SE | n | pct_casos | pct_casprov | pct_nenhuma | sprint | casos | casprov | sprint_sobre_casprov |
|---|---|---|---|---|---|---|---|---|
| 202350 | 320 | 37.188 | 100 | 0 | 13003 | 18271 | 13003 | 1 |
| 202351 | 320 | 40.938 | 100 | 0 | 11570 | 14923 | 11570 | 1 |
| 202352 | 320 | 20.938 | 100 | 0 | 13442 | 19057 | 13442 | 1 |
| 202401 | 320 | 8.75 | 100 | 0 | 33018 | 53328 | 33018 | 1 |
| 202402 | 320 | 6.25 | 57.812 | 41.562 | 40055 | 63727 | 39546 | 1.013 |
| 202403 | 320 | 5 | 51.562 | 48.125 | 58927 | 91137 | 58408 | 1.009 |
| 202404 | 320 | 5.312 | 48.75 | 50.938 | 88428 | 129943 | 87173 | 1.014 |
| 202405 | 320 | 4.062 | 39.688 | 59.688 | 116632 | 177449 | 114498 | 1.019 |
| 202406 | 320 | 3.438 | 35.938 | 63.75 | 140602 | 214728 | 141401 | 0.994 |
| 202407 | 320 | 0.938 | 32.188 | 67.188 | 170601 | 259024 | 172763 | 0.987 |
| 202408 | 320 | 0.625 | 27.5 | 72.5 | 210833 | 317544 | 213554 | 0.987 |
| 202409 | 320 | 2.188 | 25.312 | 74.062 | 230818 | 343091 | 232068 | 0.995 |
| 202410 | 320 | 1.562 | 23.438 | 75.938 | 236131 | 353145 | 242404 | 0.974 |
| 202411 | 320 | 1.25 | 21.25 | 78.75 | 247817 | 370370 | 254359 | 0.974 |
| 202412 | 320 | 1.25 | 18.125 | 81.562 | 265449 | 393387 | 280088 | 0.948 |
| 202413 | 320 | 1.875 | 18.438 | 81.25 | 222836 | 335242 | 239547 | 0.93 |
| 202414 | 320 | 2.188 | 14.375 | 85.312 | 244480 | 381177 | 265015 | 0.923 |
| 202415 | 320 | 1.875 | 14.375 | 85.625 | 239958 | 375528 | 267544 | 0.897 |
| 202416 | 320 | 2.812 | 12.812 | 86.562 | 214293 | 351140 | 245521 | 0.873 |
| 202417 | 320 | 2.188 | 12.812 | 86.875 | 186185 | 315580 | 217682 | 0.855 |
| 202418 | 320 | 3.125 | 10.938 | 88.438 | 169859 | 301599 | 211162 | 0.804 |
| 202419 | 320 | 2.188 | 9.688 | 90 | 161783 | 303728 | 212468 | 0.761 |
| 202420 | 320 | 3.438 | 7.5 | 91.25 | 134113 | 276031 | 191840 | 0.699 |
| 202421 | 320 | 3.125 | 5.938 | 93.125 | 84642 | 208016 | 138730 | 0.61 |
| 202422 | 320 | 2.188 | 6.25 | 93.438 | 42612 | 135616 | 88858 | 0.48 |
| 202423 | 320 | 1.25 | 5 | 95 | 12920 | 107692 | 61773 | 0.209 |

**Variação entre municípios na segunda mudança:** a primeira SE com sprint ≠ `casprov` é 202402 em 135 municípios, 202403 em 45, 202404 em 26, 202405 em 29, e se espalha até 202423 (3 municípios) (`q1_viradas_por_municipio.csv`). Nos 6 municípios: 202402, exceto Ouro Preto (202404). Em 2024, a mediana por município de igualdade com `casprov` é 17,4% (máx. 95,7%); a razão sprint/`casprov` varia de 0,07 a 6,36 (mediana 0,96). Há 30 casos isolados de 2024 em que o sprint é igual só a `casos` (lista em `s_q1b.py`). Isso é consistente com o sprint ser uma extração anterior de `casprov`, que depois foi revisada, mas os dados não permitem provar essa causa.

**Limites:** só 320 dos 5.561 municípios do sprint estão na API local. A API reflete a data do download (outubro/novembro de 2026). Antes de 2014, não há comparação.

---

## Q2. Totais sprint × SINAN

**Filtro:** primeiros 4 dígitos de `epiweek`/`SEM_PRI` = ano; `CLASSI_FIN` ≠ 5; `ID_MN_RESI` = 6 dígitos. Script: `s_q2_q8.py`.

| municipio | ano | semanas_sprint | sprint | sinan_provaveis | dif_sprint_menos_sinan | razao_sprint_sobre_sinan | api_casos | api_casprov | arquivos_sinan |
|---|---|---|---|---|---|---|---|---|---|
| São José dos Campos | 2018 | 52 | 6022 | 192 | 5830 | 31.365 | 6022 | 245 | {'DENGBR18': 192} |
| São José dos Campos | 2016 | 52 | 19955 | 1729 | 18226 | 11.541 | 19955 | 1907 | {'DENGBR16': 1729} |
| Brasília | 2014 | 53 | 20004 | 11631 | 8373 | 1.720 | 20004 | 13216 | {'DENGBR14': 11631} |
| Recife | 2019 | 52 | 10335 | 4669 | 5666 | 2.214 | 10335 | 7173 | {'DENGBR19': 4669} |

Contexto de 2014 a 2024 nos 6 municípios: `q2_contexto_6municipios_anual.csv`. Nos quatro casos, sprint = API `casos`, coerente com a Q1 (anos anteriores a 2020).

O dicionário define `casos` como "Number of cases per week, classified as probable dengue cases" e "Probable cases = Suspected cases - discarded cases". Nestes anos, porém, o sprint excede muito os prováveis do SINAN: **31,4 vezes em SJC 2018** e 11,5 vezes em SJC 2016. Em Brasília 2014, o total usa só `ID_MN_RESI` = 530010 (11631); os códigos `5399xx` somam 18 registros no país nesse ano e não mudam o quadro.

---

## Q3. Períodos

| arquivo | primeira_SE | ultima_SE | primeira_data | ultima_data | n_linhas | n_geocode | n_SE | n_datas |
|---|---|---|---|---|---|---|---|---|
| dengue.csv.gz | 201001 | 202423 | 2010-01-03 | 2024-06-02 | 4187433 | 5561 | 753 | 753 |
| climate.csv.gz | 200952 | 202424 | 2009-12-27 | 2024-06-09 | 4266620 | 5570 | 755 | 755 |

**Dicionário, p. 1 (Disease data):** "Period: epiweek 201001 to epiweek 202424", com nota 1: "Note that the last weeks are subject to update as cases are still being reported".
**Dicionário, p. 2 (Climate):** "It covers the period from 201001 to 202423." e "Period: epiweek 201001 to epiweek 202423".

| arquivo | dicionário | dados | diferença |
|---|---|---|---|
| `dengue.csv.gz` | 201001–202424 | 201001–202423 | termina **uma semana antes** do declarado |
| `climate.csv.gz` | 201001–202423 | 200952–202424 | começa uma semana antes e termina uma semana depois |

Em `climate.csv.gz`, 200952 e 202424 têm dados nos 5.570 municípios, sem temperatura nula, mas `rainy_days` chega no máximo a 2 e 1, respectivamente, o que sugere semanas parciais (inferência minha, no mesmo sentido das semanas duplicadas da Q9). `dengue.csv.gz` tem 5.561 municípios; 9 de `climate` não estão nele (2201919, 2201988, 2202251, 2611533, 3117836, 3152131, 4305871, 5203939, 5203962). Nas duas tabelas, as datas avançam de 7 em 7 dias, sem lacunas. O suplemento (p. 23) repete os mesmos períodos do dicionário.

---

## Q4. Flags

**Conteúdo** (`s_q3_q4_q11.py`):

| flag | linhas_true | primeira_SE | ultima_SE | primeira_data | ultima_data | n_semanas_distintas | contiguo | municipios_com_true | municipios_total | variantes_min | variantes_max | variantes_count | casos_true |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| train_1 | 3703626 | 201001 | 202240 | 2010-01-03 | 2022-10-02 | 666 | True | 5561 | 5561 | 1 | 1 | 1 | 17185208 |
| train_2 | 3992798 | 201001 | 202340 | 2010-01-03 | 2023-10-01 | 718 | True | 5561 | 5561 | 1 | 1 | 1 | 18805226 |
| target_1 | 283611 | 202241 | 202339 | 2022-10-09 | 2023-09-24 | 51 | True | 5561 | 5561 | 1 | 1 | 1 | 1613220 |
| target_2 | 194635 | 202341 | 202423 | 2023-10-08 | 2024-06-02 | 35 | True | 5561 | 5561 | 1 | 1 | 1 | 5892885 |

**Sobreposições:**

| a | b | linhas | n_SE | primeira | ultima |
|---|---|---|---|---|---|
| train_1 | train_2 | 3703626 | 666 | 201001 | 202240 |
| train_1 | target_1 | 0 | 0 |  |  |
| train_1 | target_2 | 0 | 0 |  |  |
| train_2 | target_1 | 283611 | 51 | 202241 | 202339 |
| train_2 | target_2 | 0 | 0 |  |  |
| target_1 | target_2 | 0 | 0 |  |  |

Nenhum flag varia entre municípios (uma única primeira SE, última SE e contagem nos 5.561; nenhuma SE parcial). Todos são contíguos. Combinações por SE (`train_1,train_2,target_1,target_2`): 201001–202240 `1100`; 202241–202339 `0110`; **202340 `0100`**; 202341–202423 `0001`. Logo, `target_1` tem 51 semanas, e a 202340 fica em `train_2` mas em nenhum `target`.

**Descrições literais:**

| flag | Dicionário, p. 1 (Tabela 1) | Tabela S2, suplemento p. 23 |
|---|---|---|
| `train_1` | "data for the first training (pre season 22/23)" | "Data for the first training (pre-season 22/23)" |
| `train_2` | "data for the first validation (season 22/23)" | "Data for the first validation (season 22/23)" |
| `target_1` | "data for the second training (pre season 23/23)" | "Data for the second training (pre-season 23/23)" |
| `target_2` | "data for the second validation (season 23/24)" | "Data for the second validation (season 23/24)" |

**Legenda da Fig. S1 (suplemento, p. 1):** "Time series of probable dengue cases (black curve) and average temperature (orange curve) across the five target states from 2010 to 2024. The dashed vertical lines indicate the end of the training periods. The shaded regions denote the testing periods. The blue-shaded region corresponds to the first challenge: training up to week 25 of 2022 and forecasting from weeks 41 of 2022 to 40 of 2023. The green-shaded region corresponds to the second challenge: training up to week 25 of 2023 and forecasting from weeks 41 of 2023 to 23 of 2024."

**Texto do suplemento, p. 8 (seção sobre o modelo CNN-LSTM, não sobre o sprint em geral):** "The first task, validation test 1, focuses on predicting the weekly number of dengue cases by state for the 2022-2023 season [EW 41 2022−EW 40 2023], utilizing historical data from EW 01 2010 to EW 25 2022 . The second task, validation test 2 , predicts dengue cases for 2023-2024 season from EW 41 2023 to EW 40 2024, based on data from EW 01 2010 to EW 25 2023".

**Avaliação: descrição e conteúdo não combinam em `train_2` e `target_1`.**

| flag | conteúdo real | o que a descrição diz | combina? |
|---|---|---|---|
| `train_1` | 201001–202240 | primeiro treino | sim quanto ao papel; termina em 202240, não em 202225 como na Fig. S1 |
| `train_2` | 201001–202340 (718 semanas) | "first validation (season 22/23)" | **não**: é um treino longo, de 2010 até 202340, que contém `train_1` e `target_1` inteiros |
| `target_1` | 202241–202339 (51 semanas) | "second training (pre season 23/23)" | **não**: o conteúdo é a temporada 22/23 do primeiro desafio |
| `target_2` | 202341–202423 | "second validation (season 23/24)" | sim |

Lendo os flags pelo nome (treino/alvo), os dados formam exatamente dois desafios: `train_1`→`target_1` e `train_2`→`target_2`. As descrições de `train_2` e `target_1` parecem trocadas entre si, e "23/23" parece erro de digitação, mas isso é inferência minha, não algo que os documentos afirmem.

Divergências de limite em relação à Fig. S1, mesmo com essa leitura:
- O treino pela legenda termina na semana 25, enquanto os flags de treino vão até a semana 40 (15 semanas a mais, em ambos).
- `target_1` termina em 202339, não em 202340.
- `target_2` termina em 202423, igual à legenda, mas o texto da p. 8 diz EW 40 2024, que ultrapassa os dados do sprint.

---

## Q5. Goiânia

| municipio | janela | sprint | api_casprov | api_casos | sinan_provaveis | sinan_sem_classif | sprint_sobre_sinan | casprov_sobre_sinan | casos_sobre_sinan |
|---|---|---|---|---|---|---|---|---|---|
| Goiânia | a_202401_202423 | 42678.0000 | 55794 | 61768 | 44693 | 24 | 0.9549 | 1.2484 | 1.3821 |
| Goiânia | b_202341_202423 | 45467.0000 | 58583 | 65014 | 47417 | 25 | 0.9589 | 1.2355 | 1.3711 |
| Goiânia | c_202341_202440 |  | 69333 | 76644 | 56051 | 26 |  | 1.2370 | 1.3674 |

A janela (c), pedida na Q6, está na mesma tabela; o sprint não tem dados nela. Na janela (a), o sprint fica **abaixo** do SINAN (0,955) e `casprov` e `casos` da API ficam acima (1,248 e 1,382).

## Q6. Brasília, SJC, Ouro Preto, Recife

| municipio | janela | sprint | api_casprov | api_casos | sinan_provaveis | sinan_sem_classif | sprint_sobre_sinan | casprov_sobre_sinan | casos_sobre_sinan |
|---|---|---|---|---|---|---|---|---|---|
| Brasília | a_202401_202423 | 267769.0000 | 273499 | 308888 | 256322 | 648 | 1.0447 | 1.0670 | 1.2051 |
| Brasília | b_202341_202423 | 282966.0000 | 288696 | 325964 | 268054 | 695 | 1.0556 | 1.0770 | 1.2160 |
| Brasília | c_202341_202440 |  | 293629 | 333045 | 272620 | 698 |  | 1.0771 | 1.2216 |
| São José dos Campos | a_202401_202423 | 97466.0000 | 94328 | 142798 | 90601 | 0 | 1.0758 | 1.0411 | 1.5761 |
| São José dos Campos | b_202341_202423 | 98141.0000 | 95003 | 145217 | 90719 | 0 | 1.0818 | 1.0472 | 1.6007 |
| São José dos Campos | c_202341_202440 |  | 102803 | 159254 | 98233 | 0 |  | 1.0465 | 1.6212 |
| Ouro Preto | a_202401_202423 | 1988.0000 | 3097 | 5752 | 3590 | 3 | 0.5538 | 0.8627 | 1.6022 |
| Ouro Preto | b_202341_202423 | 1991.0000 | 3100 | 5771 | 3615 | 3 | 0.5508 | 0.8575 | 1.5964 |
| Ouro Preto | c_202341_202440 |  | 3173 | 5958 | 3703 | 3 |  | 0.8569 | 1.6090 |
| Recife | a_202401_202423 | 6300.0000 | 3638 | 10506 | 1570 | 0 | 4.0127 | 2.3172 | 6.6917 |
| Recife | b_202341_202423 | 6820.0000 | 4158 | 11184 | 1845 | 0 | 3.6965 | 2.2537 | 6.0618 |
| Recife | c_202341_202440 |  | 5779 | 14502 | 2606 | 0 |  | 2.2176 | 5.5649 |

`sinan_sem_classif` é a parte de `sinan_provaveis` com `CLASSI_FIN` vazio (já incluída). A janela (c) fica sem sprint porque `dengue.csv.gz` termina em 202423.

**Brasília e códigos `5399xx`:** a tabela usa só `ID_MN_RESI` = 530010. Há registros com códigos `5399xx`, que não estão em nenhum `geocode` do sprint: 13371 na janela (a), 15133 na (b), 15325 na (c). Somá-los elevaria o SINAN de Brasília de 256322 para 269693 na janela (a). Não confirmei se esses códigos são de fato do DF; o prefixo 53 é só um indício.

**Recife** é o caso mais distante: sprint 4,0 vezes e `casprov` 2,3 vezes o SINAN na janela (a).

---

## Q7. Goiânia 2014–2016

| ano | sinan_provaveis | api_casprov | api_casos | sprint | arquivos | classi |
|---|---|---|---|---|---|---|
| 2014 | 18623 | 28425 | 30795 | 30795 | {'DENGBR14': 18623} | {'': 13, '10': 3534, '11': 183, '12': 38, '8': 14855} |
| 2015 | 77381 | 82902 | 84853 | 84853 | {'DENGBR15': 77381} | {'': 37, '10': 17294, '11': 2744, '12': 193, '8': 57113} |
| 2016 | 58479 | 61358 | 64544 | 64544 | {'DENGBR16': 58479} | {'': 17, '10': 11028, '11': 1777, '12': 79, '8': 45578} |

Os registros de 2014 estão **somente em `DENGBR14`** (18.623 em Goiânia; 543.918 no país, sem registro de 2014 em outro arquivo). Em 2014, `casprov` da API é 1,53 vez o SINAN (28.425 × 18.623), e a distância é bem menor em 2015 (1,07) e 2016 (1,05). O sprint nesses anos é igual a `casos` da API.

---

## Q8. Por UF

**Mapeamento:** `geocode`//10 → `uf` a partir do sprint (único para os 5.561). Registros do SINAN fora do mapeamento (excluídos da tabela): 646 em 202419–23, 8.808 em 202401–10 e 5.127 em 202411–18, a maior parte com códigos `5399xx` (520, 8223 e 4628, respectivamente). Script: `s_q2_q8.py`; tabela completa com diferenças em `q8_uf.csv`.

| uf | sprint_19_23 | sinan_19_23 | razao_19_23 | sprint_01_10 | sinan_01_10 | razao_01_10 | sprint_11_18 | sinan_11_18 | razao_11_18 |
|---|---|---|---|---|---|---|---|---|---|
| AC | 349 | 174 | 2.006 | 3802 | 2936 | 1.295 | 1293 | 666 | 1.941 |
| AL | 1034 | 2777 | 0.372 | 2477 | 2329 | 1.063 | 3858 | 4117 | 0.937 |
| AM | 696 | 358 | 1.944 | 6045 | 4535 | 1.333 | 2221 | 1443 | 1.539 |
| AP | 79 | 880 | 0.090 | 4287 | 3819 | 1.123 | 1992 | 2468 | 0.807 |
| BA | 19472 | 29632 | 0.657 | 60143 | 55984 | 1.074 | 136856 | 129218 | 1.059 |
| CE | 2613 | 2056 | 1.271 | 2343 | 2073 | 1.130 | 6235 | 5030 | 1.240 |
| DF | 9685 | 12218 | 0.793 | 178719 | 169035 | 1.057 | 79365 | 75069 | 1.057 |
| **ES** | 0 | 13653 | 0.000 | 34270 | 48043 | 0.713 | 20950 | 55873 | 0.375 |
| GO | 35319 | 46147 | 0.765 | 118633 | 112750 | 1.052 | 139996 | 137045 | 1.022 |
| MA | 817 | 1063 | 0.769 | 3319 | 3261 | 1.018 | 6783 | 6040 | 1.123 |
| MG | 78290 | 128510 | 0.609 | 800623 | 742845 | 1.078 | 687994 | 736796 | 0.934 |
| MS | 2538 | 2915 | 0.871 | 6100 | 5829 | 1.046 | 11409 | 8446 | 1.351 |
| MT | 6961 | 7287 | 0.955 | 12960 | 12747 | 1.017 | 17133 | 14701 | 1.165 |
| PA | 1750 | 1893 | 0.924 | 7412 | 6913 | 1.072 | 8004 | 7156 | 1.119 |
| PB | 1475 | 1471 | 1.003 | 3637 | 3295 | 1.104 | 5539 | 5450 | 1.016 |
| PE | 4834 | 3391 | 1.425 | 6559 | 3855 | 1.701 | 15503 | 8222 | 1.886 |
| PI | 1789 | 2895 | 0.618 | 3686 | 3666 | 1.006 | 5907 | 5836 | 1.012 |
| PR | 100193 | 113892 | 0.880 | 171137 | 165020 | 1.037 | 336105 | 331215 | 1.015 |
| RJ | 14960 | 23426 | 0.639 | 159705 | 154090 | 1.036 | 100862 | 106916 | 0.943 |
| RN | 2023 | 1707 | 1.185 | 4790 | 4117 | 1.163 | 9092 | 7081 | 1.284 |
| RO | 207 | 213 | 0.972 | 2935 | 2882 | 1.018 | 1750 | 1673 | 1.046 |
| RR | 139 | 138 | 1.007 | 86 | 103 | 0.835 | 76 | 83 | 0.916 |
| RS | 30333 | 39058 | 0.777 | 33720 | 35178 | 0.959 | 120282 | 138590 | 0.868 |
| SC | 53410 | 63607 | 0.840 | 65220 | 52987 | 1.231 | 222890 | 202379 | 1.101 |
| SE | 712 | 262 | 2.718 | 562 | 447 | 1.257 | 1540 | 575 | 2.678 |
| SP | 351061 | 524966 | 0.669 | 368793 | 354138 | 1.041 | 997040 | 1076373 | 0.926 |
| TO | 1622 | 695 | 2.334 | 1484 | 1089 | 1.363 | 3362 | 2020 | 1.664 |
| BRASIL | 722361 | 1025284 | 0.705 | 2063447 | 1953966 | 1.056 | 2944037 | 3070481 | 0.959 |

**Espírito Santo.** O sprint tem **0 casos nos 78 municípios** em 202419–202423, contra 13.653 prováveis no SINAN. A razão também cai nas janelas anteriores: 0,713 (01–10) e 0,375 (11–18). O sprint fica zerado no ES de 202416 a 202423 (8 semanas): a última semana com caso é 202415 (25 municípios, 82 casos), e em 202401 só há 29 casos (10 municípios).

Comparação por SE em 2024:

| SE | sprint | sinan |
|---|---|---|
| 202401 | 29 | 1118 |
| 202402 | 1282 | 1388 |
| 202403 | 1724 | 1946 |
| 202404 | 1742 | 2388 |
| 202405 | 3046 | 3311 |
| 202406 | 1874 | 4143 |
| 202407 | 4641 | 5797 |
| 202408 | 4121 | 8090 |
| 202409 | 8453 | 9814 |
| 202410 | 7358 | 10048 |
| 202411 | 10690 | 10578 |
| 202412 | 1639 | 9485 |
| 202413 | 1810 | 7398 |
| 202414 | 6729 | 7834 |
| 202415 | 82 | 6595 |
| 202416 | 0 | 5652 |
| 202417 | 0 | 4506 |
| 202418 | 0 | 3825 |
| 202419 | 0 | 3816 |
| 202420 | 0 | 3365 |
| 202421 | 0 | 2700 |
| 202422 | 0 | 1863 |
| 202423 | 0 | 1909 |

Nos 9 municípios do ES disponíveis na API, em 202419–23: sprint 0, `casprov` 11.176, `casos` 15.216, SINAN 9.721. Portanto, o zero é do sprint, não da fonte de origem atual. O mesmo acontece em outros anos: **2021 tem 0 casos no sprint (SINAN: 8.737) e 2022 tem 481 (SINAN: 11.241)**.

| ano | sprint | sinan |
|---|---|---|
| 2010 | 42291 |  |
| 2011 | 55271 |  |
| 2012 | 24392 |  |
| 2013 | 84089 |  |
| 2014 | 25336 | 15218 |
| 2015 | 45911 | 34419 |
| 2016 | 53868 | 40373 |
| 2017 | 12234 | 6732 |
| 2018 | 17707 | 10153 |
| 2019 | 81621 | 65055 |
| 2020 | 34727 | 34473 |
| 2021 | 0 | 8737 |
| 2022 | 481 | 11241 |
| 2023 | 139511 | 136925 |
| 2024 | 55220 | 138123 |
| 2025 |  | 34075 |
| 2026 |  | 19660 |

**Brasil em 202419–23:** razão de 0,705 (722.361 × 1.025.284), o que combina com a queda vista no fim da série na Q1. Ressalva: AL e AP também têm 1 e 2 SEs zeradas em 2024, respectivamente.

---

## Q9. Temperatura

### Estações encontradas

| codigo | estacao | uf | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A001 | BRASILIA | DF | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| A002 | GOIANIA | GO | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| A045 | AGUAS EMENDADAS | DF | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| A301 | RECIFE | PE | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 0 |
| A510 | VICOSA | MG | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| A513 | OURO BRANCO | MG | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| A521 | BELO HORIZONTE (PAMPULHA) | MG | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 1 | 1 |
| A609 | RESENDE | RJ | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| A635 | ITATIAIA | RJ | 0 | 0 | 0 | 1 | 1 | 1 | 1 | 1 | 0 | 0 | 0 |
| A706 | CAMPOS DO JORDAO | SP | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| A728 | TAUBATE | SP | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| A769 | CACHOEIRA PAULISTA | SP | 0 | 0 | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| A829 | SAO JOSE DOS AUSENTES | RS | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| A942 | SAO JOSE DO XINGU | MT | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 1 | 1 | 1 | 1 |
| F501 | BELO HORIZONTE - CERCADINHO | MG | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |

Lista completa de arquivos em `q9_inventario_estacoes_arquivos.csv`.

- **Goiânia:** A002, todos os anos. **Brasília:** A001, todos os anos. **Resende:** A609, todos os anos.
- **Recife:** A301. Não há arquivo em 2024; os arquivos de 2022 e 2023 existem, mas têm **0 horas válidas** (`q9_arquivos_lidos.csv`). Só há dados até 2021, com última semana válida em 2021-11-07.
- **São José dos Campos e Ouro Preto:** **não há estação com esse nome** nos zips. Usei, só como **referência auxiliar**, A728 Taubaté (para SJC) e A513 Ouro Branco (para Ouro Preto), que são outros municípios. Não trate esses números como validação local. A728 tem só 1.362 horas válidas em 2021.

### Método (`s_q9b_inmet.py`, `s_q9c_quebras.py`)

- **Fuso:** o cabeçalho declara hora UTC (`HORA (UTC)`/`Hora UTC`). Converti para hora local com **UTC−3 fixo em todas as estações, sem horário de verão**, e formei semanas de domingo a sábado pela data local.
- **Sensibilidade:** sem conversão, o resultado muda no máximo 0,01 °C de MAE (ao final desta seção).
- **Filtros:** bulbo seco horário; descartei -9999 e vazios; exigi ≥ 120 horas válidas na semana. Sem duplicatas de hora.
- **Ano:** dos 4 primeiros dígitos da SE. Comparação por (`geocode`, data do domingo).

### Unicidade da chave em `climate.csv.gz`

**Não é única**, nem (`geocode`,`date`) nem (`geocode`,`epiweek`). Há 61.270 linhas excedentes: 11 semanas, cada uma com **duas linhas por município** nos 5.570 (nenhuma linha idêntica à sua par). São exatamente as semanas que cruzam a virada do ano:

| date | epiweek | mun | rd0_max | rd1_max | dif_temp_abs_med | idem_temp | ptot0_media | ptot1_media |
|---|---|---|---|---|---|---|---|---|
| 2010-12-26 | 201052 | 5570 | 6.000 | 1.000 | 0.848 | 0.000 | 2.302 | 2.065 |
| 2012-12-30 | 201301 | 5570 | 2.000 | 5.000 | 0.820 | 0.000 | 1.581 | 1.413 |
| 2013-12-29 | 201401 | 5570 | 3.000 | 4.000 | 1.133 | 0.000 | 1.704 | 1.673 |
| 2014-12-28 | 201453 | 5570 | 4.000 | 3.000 | 0.615 | 0.000 | 1.443 | 1.555 |
| 2015-12-27 | 201552 | 5570 | 5.000 | 2.000 | 1.284 | 0.000 | 2.192 | 1.998 |
| 2017-12-31 | 201801 | 5570 | 1.000 | 6.000 | 0.854 | 0.000 | 2.059 | 2.152 |
| 2018-12-30 | 201901 | 5570 | 2.000 | 5.000 | 0.798 | 0.000 | 1.523 | 1.540 |
| 2019-12-29 | 202001 | 5570 | 3.000 | 4.000 | 1.589 | 0.000 | 1.141 | 2.897 |
| 2020-12-27 | 202053 | 5570 | 5.000 | 2.000 | 0.761 | 0.000 | 1.443 | 1.314 |
| 2021-12-26 | 202152 | 5570 | 6.000 | 1.000 | 0.943 | 0.000 | 2.305 | 2.286 |
| 2023-12-31 | 202401 | 5570 | 1.000 | 6.000 | 1.016 | 0.000 | 1.838 | 2.371 |

`rd0_max` e `rd1_max` são o máximo de `rainy_days` em cada ocorrência, e somam 7 em todas as semanas. Isso indica que cada linha agrega só os dias daquele ano civil (por exemplo, 1 + 6 dias em 2023-12-31). As colunas de precipitação também diferem entre as duas linhas. **Excluí essas 11 semanas** de todas as comparações abaixo, sem tentar recombinar as linhas.

### Erro contra o INMET, período inteiro

`comum_*` usa só as semanas com sprint e API presentes, para comparar as duas fontes no mesmo conjunto.

| codigo | municipio | tipo | sprint_n | sprint_MAE | sprint_vies | sprint_r | api_n | api_MAE | api_vies | api_r | comum_n | comum_sprint_MAE | comum_sprint_vies | comum_sprint_r | comum_api_MAE | comum_api_vies | comum_api_r |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A001 | Brasília | propria | 537 | 0.757 | 0.752 | 0.981 | 555 | 1.423 | -0.454 | 0.663 | 519 | 0.755 | 0.750 | 0.980 | 1.468 | -0.519 | 0.649 |
| A002 | Goiânia | propria | 535 | 0.428 | -0.272 | 0.975 | 550 | 2.945 | -2.920 | 0.725 | 515 | 0.428 | -0.270 | 0.975 | 3.062 | -3.054 | 0.737 |
| A301 | Recife | propria | 393 | 0.603 | -0.594 | 0.959 | 373 | 0.652 | 0.242 | 0.848 | 368 | 0.589 | -0.579 | 0.962 | 0.655 | 0.245 | 0.848 |
| A513 | Ouro Preto | auxiliar_OuroBranco | 464 | 0.853 | 0.729 | 0.967 | 486 | 2.202 | 1.368 | 0.702 | 450 | 0.856 | 0.734 | 0.967 | 2.275 | 1.524 | 0.716 |
| A609 | Resende | propria | 503 | 1.848 | -1.848 | 0.981 | 525 | 2.261 | -0.600 | 0.744 | 489 | 1.842 | -1.842 | 0.981 | 2.287 | -0.520 | 0.742 |
| A728 | São José dos Campos | auxiliar_Taubate | 466 | 0.691 | -0.625 | 0.986 | 470 | 1.670 | -0.819 | 0.843 | 453 | 0.691 | -0.623 | 0.986 | 1.675 | -0.805 | 0.843 |

### Erro contra o INMET, por estação e ano

| codigo | municipio | ano | sprint_n | sprint_MAE | sprint_vies | sprint_r | api_n | api_MAE | api_vies | api_r |
|---|---|---|---|---|---|---|---|---|---|---|
| A001 | Brasília | 2014 | 51 | 1.152 | 1.152 | 0.985 | 52 | 1.688 | 1.688 | 0.976 |
| A001 | Brasília | 2015 | 51 | 0.798 | 0.798 | 0.993 | 52 | 0.627 | -0.414 | 0.907 |
| A001 | Brasília | 2016 | 52 | 0.927 | 0.927 | 0.983 | 52 | 2.972 | -2.952 | 0.531 |
| A001 | Brasília | 2017 | 52 | 0.948 | 0.948 | 0.990 | 41 | 2.688 | -2.661 | 0.754 |
| A001 | Brasília | 2018 | 51 | 0.845 | 0.845 | 0.986 | 49 | 2.521 | -2.512 | 0.573 |
| A001 | Brasília | 2019 | 51 | 0.895 | 0.890 | 0.985 | 52 | 1.716 | -1.628 | 0.791 |
| A001 | Brasília | 2020 | 51 | 0.575 | 0.575 | 0.992 | 49 | 1.119 | 1.011 | 0.930 |
| A001 | Brasília | 2021 | 51 | 0.630 | 0.629 | 0.991 | 52 | 0.718 | 0.607 | 0.963 |
| A001 | Brasília | 2022 | 52 | 0.562 | 0.562 | 0.990 | 52 | 0.696 | 0.195 | 0.896 |
| A001 | Brasília | 2023 | 52 | 0.427 | 0.389 | 0.988 | 52 | 0.652 | 0.611 | 0.976 |
| A001 | Brasília | 2024 | 23 | 0.357 | 0.335 | 0.983 | 52 | 0.574 | 0.561 | 0.972 |
| A002 | Goiânia | 2014 | 51 | 0.366 | 0.167 | 0.972 | 52 | 1.905 | -1.905 | 0.903 |
| A002 | Goiânia | 2015 | 51 | 0.377 | -0.191 | 0.982 | 52 | 2.154 | -2.154 | 0.913 |
| A002 | Goiânia | 2016 | 52 | 0.321 | -0.071 | 0.970 | 51 | 4.264 | -4.264 | 0.831 |
| A002 | Goiânia | 2017 | 52 | 0.334 | -0.123 | 0.980 | 40 | 5.134 | -5.134 | 0.891 |
| A002 | Goiânia | 2018 | 51 | 0.391 | -0.305 | 0.976 | 49 | 4.306 | -4.306 | 0.600 |
| A002 | Goiânia | 2019 | 51 | 0.428 | -0.223 | 0.973 | 52 | 5.330 | -5.330 | 0.916 |
| A002 | Goiânia | 2020 | 51 | 0.444 | -0.429 | 0.992 | 49 | 2.612 | -2.612 | 0.932 |
| A002 | Goiânia | 2021 | 49 | 0.453 | -0.404 | 0.988 | 50 | 2.178 | -2.178 | 0.965 |
| A002 | Goiânia | 2022 | 52 | 0.618 | -0.603 | 0.987 | 52 | 2.769 | -2.769 | 0.906 |
| A002 | Goiânia | 2023 | 52 | 0.529 | -0.485 | 0.984 | 52 | 1.596 | -1.549 | 0.906 |
| A002 | Goiânia | 2024 | 23 | 0.471 | -0.395 | 0.960 | 51 | 0.660 | -0.439 | 0.923 |
| A301 | Recife | 2014 | 49 | 0.468 | -0.463 | 0.954 | 50 | 1.005 | 1.005 | 0.966 |
| A301 | Recife | 2015 | 50 | 0.715 | -0.713 | 0.950 | 51 | 0.941 | 0.908 | 0.927 |
| A301 | Recife | 2016 | 50 | 0.650 | -0.632 | 0.962 | 50 | 0.399 | -0.006 | 0.918 |
| A301 | Recife | 2017 | 48 | 0.648 | -0.637 | 0.972 | 39 | 0.326 | -0.135 | 0.962 |
| A301 | Recife | 2018 | 49 | 0.557 | -0.545 | 0.971 | 46 | 0.580 | -0.249 | 0.885 |
| A301 | Recife | 2019 | 51 | 0.502 | -0.476 | 0.958 | 52 | 0.414 | -0.314 | 0.950 |
| A301 | Recife | 2020 | 51 | 0.723 | -0.722 | 0.969 | 49 | 0.866 | 0.804 | 0.932 |
| A301 | Recife | 2021 | 45 | 0.557 | -0.557 | 0.972 | 36 | 0.603 | -0.345 | 0.913 |
| A513 | Ouro Preto | 2014 | 51 | 0.844 | 0.814 | 0.977 | 52 | 3.702 | 3.702 | 0.968 |
| A513 | Ouro Preto | 2015 | 51 | 0.971 | 0.790 | 0.955 | 52 | 3.538 | 3.459 | 0.860 |
| A513 | Ouro Preto | 2016 | 52 | 0.872 | 0.839 | 0.981 | 51 | 0.958 | -0.406 | 0.896 |
| A513 | Ouro Preto | 2017 | 52 | 0.918 | 0.838 | 0.972 | 43 | 1.399 | -0.680 | 0.903 |
| A513 | Ouro Preto | 2018 | 51 | 1.001 | 0.981 | 0.984 | 52 | 1.330 | 0.280 | 0.704 |
| A513 | Ouro Preto | 2019 | 51 | 0.792 | 0.709 | 0.976 | 52 | 1.248 | -0.672 | 0.897 |
| A513 | Ouro Preto | 2020 | 51 | 0.793 | 0.650 | 0.968 | 49 | 3.063 | 3.040 | 0.892 |
| A513 | Ouro Preto | 2021 | 51 | 0.670 | 0.610 | 0.981 | 52 | 3.236 | 3.236 | 0.935 |
| A513 | Ouro Preto | 2022 | 31 | 0.770 | 0.680 | 0.957 | 31 | 2.562 | 2.562 | 0.872 |
| A513 | Ouro Preto | 2023 | 13 | 0.877 | 0.321 | 0.983 | 13 | 0.874 | 0.554 | 0.947 |
| A513 | Ouro Preto | 2024 | 10 | 0.904 | -0.638 | 0.903 | 39 | 1.062 | -1.060 | 0.958 |
| A609 | Resende | 2014 | 38 | 1.875 | -1.875 | 0.985 | 39 | 1.811 | 1.811 | 0.960 |
| A609 | Resende | 2015 | 45 | 1.549 | -1.549 | 0.984 | 46 | 1.586 | 1.179 | 0.887 |
| A609 | Resende | 2016 | 50 | 1.714 | -1.714 | 0.988 | 49 | 2.909 | -2.825 | 0.932 |
| A609 | Resende | 2017 | 52 | 1.768 | -1.768 | 0.981 | 43 | 3.455 | -3.202 | 0.913 |
| A609 | Resende | 2018 | 51 | 1.583 | -1.583 | 0.985 | 52 | 2.930 | -2.236 | 0.764 |
| A609 | Resende | 2019 | 47 | 1.649 | -1.649 | 0.987 | 48 | 3.308 | -3.151 | 0.923 |
| A609 | Resende | 2020 | 51 | 2.005 | -2.005 | 0.977 | 49 | 2.066 | 1.663 | 0.846 |
| A609 | Resende | 2021 | 51 | 2.176 | -2.176 | 0.986 | 52 | 1.875 | 1.873 | 0.966 |
| A609 | Resende | 2022 | 43 | 2.098 | -2.098 | 0.981 | 43 | 1.246 | 0.950 | 0.941 |
| A609 | Resende | 2023 | 52 | 1.946 | -1.946 | 0.986 | 52 | 1.691 | -0.287 | 0.810 |
| A609 | Resende | 2024 | 23 | 2.090 | -2.090 | 0.987 | 52 | 1.940 | -1.940 | 0.976 |
| A728 | São José dos Campos | 2014 | 51 | 0.574 | -0.448 | 0.990 | 52 | 1.570 | 1.467 | 0.954 |
| A728 | São José dos Campos | 2015 | 41 | 0.551 | -0.456 | 0.987 | 42 | 1.702 | 1.170 | 0.851 |
| A728 | São José dos Campos | 2016 | 52 | 0.478 | -0.421 | 0.992 | 52 | 2.545 | -2.505 | 0.965 |
| A728 | São José dos Campos | 2017 | 43 | 0.485 | -0.342 | 0.989 | 34 | 2.544 | -2.544 | 0.974 |
| A728 | São José dos Campos | 2018 | 51 | 0.545 | -0.435 | 0.988 | 52 | 2.049 | -1.909 | 0.884 |
| A728 | São José dos Campos | 2019 | 51 | 0.636 | -0.562 | 0.987 | 52 | 2.606 | -2.590 | 0.958 |
| A728 | São José dos Campos | 2020 | 51 | 0.866 | -0.833 | 0.986 | 49 | 0.994 | 0.312 | 0.898 |
| A728 | São José dos Campos | 2021 | 8 | 0.788 | -0.788 | 0.973 | 8 | 0.429 | 0.410 | 0.980 |
| A728 | São José dos Campos | 2022 | 46 | 1.013 | -1.010 | 0.991 | 46 | 0.614 | 0.049 | 0.961 |
| A728 | São José dos Campos | 2023 | 52 | 0.880 | -0.880 | 0.994 | 52 | 0.967 | -0.776 | 0.964 |
| A728 | São José dos Campos | 2024 | 20 | 1.071 | -1.071 | 0.984 | 31 | 1.295 | -1.290 | 0.963 |

### Viés médio de `temp_med` do sprint menos `tempmed` da API (°C)

| ano | Brasília | Goiânia | Ouro Preto | Recife | Resende | São José dos Campos |
|---|---|---|---|---|---|---|
| 2014 | -0.528 | 2.076 | -2.883 | -1.470 | -3.592 | -1.900 |
| 2015 | 1.178 | 1.918 | -2.743 | -1.644 | -2.900 | -1.818 |
| 2016 | 3.879 | 4.186 | 1.253 | -0.644 | 1.069 | 2.085 |
| 2017 | 3.584 | 5.078 | 1.594 | -0.429 | 1.516 | 2.155 |
| 2018 | 3.396 | 4.004 | 0.674 | -0.269 | 0.643 | 1.450 |
| 2019 | 2.520 | 5.087 | 1.337 | -0.171 | 1.474 | 2.014 |
| 2020 | -0.435 | 2.143 | -2.416 | -1.502 | -3.747 | -1.182 |
| 2021 | 0.034 | 1.762 | -2.630 | -0.443 | -4.053 | -0.846 |
| 2022 | 0.367 | 2.167 | -2.057 | -1.300 | -3.199 | -1.029 |
| 2023 | -0.222 | 1.064 | -0.302 | -0.659 | -1.659 | -0.105 |
| 2024 | -0.150 | 0.295 | 1.041 | 0.195 | -0.194 | 0.290 |

Contagem de semanas em `q9_vies_sprint_menos_api_n.csv`.

### Há mudança de nível? Sim, em `tempmed` da API, não no sprint

Viés contra o INMET por ano, **sprint**:

| ano | Brasília | Goiânia | Ouro Preto | Recife | Resende | São José dos Campos |
|---|---|---|---|---|---|---|
| 2014 | 1.15 | 0.17 | 0.81 | -0.46 | -1.88 | -0.45 |
| 2015 | 0.8 | -0.19 | 0.79 | -0.71 | -1.55 | -0.46 |
| 2016 | 0.93 | -0.07 | 0.84 | -0.63 | -1.71 | -0.42 |
| 2017 | 0.95 | -0.12 | 0.84 | -0.64 | -1.77 | -0.34 |
| 2018 | 0.84 | -0.3 | 0.98 | -0.55 | -1.58 | -0.44 |
| 2019 | 0.89 | -0.22 | 0.71 | -0.48 | -1.65 | -0.56 |
| 2020 | 0.57 | -0.43 | 0.65 | -0.72 | -2 | -0.83 |
| 2021 | 0.63 | -0.4 | 0.61 | -0.56 | -2.18 | -0.79 |
| 2022 | 0.56 | -0.6 | 0.68 |  | -2.1 | -1.01 |
| 2023 | 0.39 | -0.48 | 0.32 |  | -1.95 | -0.88 |
| 2024 | 0.34 | -0.4 | -0.64 |  | -2.09 | -1.07 |

Viés contra o INMET por ano, **API**:

| ano | Brasília | Goiânia | Ouro Preto | Recife | Resende | São José dos Campos |
|---|---|---|---|---|---|---|
| 2014 | 1.69 | -1.9 | 3.7 | 1 | 1.81 | 1.47 |
| 2015 | -0.41 | -2.15 | 3.46 | 0.91 | 1.18 | 1.17 |
| 2016 | -2.95 | -4.26 | -0.41 | -0.01 | -2.82 | -2.5 |
| 2017 | -2.66 | -5.13 | -0.68 | -0.14 | -3.2 | -2.54 |
| 2018 | -2.51 | -4.31 | 0.28 | -0.25 | -2.24 | -1.91 |
| 2019 | -1.63 | -5.33 | -0.67 | -0.31 | -3.15 | -2.59 |
| 2020 | 1.01 | -2.61 | 3.04 | 0.8 | 1.66 | 0.31 |
| 2021 | 0.61 | -2.18 | 3.24 | -0.34 | 1.87 | 0.41 |
| 2022 | 0.2 | -2.77 | 2.56 |  | 0.95 | 0.05 |
| 2023 | 0.61 | -1.55 | 0.55 |  | -0.29 | -0.78 |
| 2024 | 0.56 | -0.44 | -1.06 |  | -1.94 | -1.29 |

Por regime:

| codigo | reg | n | e_sprint | e_api | MAE_sprint | MAE_api |
|---|---|---|---|---|---|---|
| A001 | 2014-2015 | 102 | 0.975 | 0.650 | 0.975 | 1.139 |
| A001 | 2016-2019 | 192 | 0.899 | -2.435 | 0.900 | 2.472 |
| A001 | 2020-2022 | 150 | 0.595 | 0.592 | 0.595 | 0.840 |
| A001 | 202301-202339 | 39 | 0.416 | 0.621 | 0.449 | 0.665 |
| A001 | 202340-202423 | 35 | 0.331 | 0.521 | 0.366 | 0.542 |
| A002 | 2014-2015 | 102 | -0.012 | -2.009 | 0.372 | 2.009 |
| A002 | 2016-2019 | 190 | -0.167 | -4.737 | 0.362 | 4.737 |
| A002 | 2020-2022 | 148 | -0.484 | -2.510 | 0.510 | 2.510 |
| A002 | 202301-202339 | 39 | -0.420 | -1.871 | 0.477 | 1.923 |
| A002 | 202340-202423 | 35 | -0.535 | -0.670 | 0.540 | 0.718 |
| A301 | 2014-2015 | 99 | -0.589 | 0.969 | 0.593 | 0.982 |
| A301 | 2016-2019 | 186 | -0.547 | -0.175 | 0.565 | 0.431 |
| A301 | 2020-2022 | 83 | -0.640 | 0.324 | 0.641 | 0.765 |
| A513 | 2014-2015 | 102 | 0.802 | 3.615 | 0.908 | 3.649 |
| A513 | 2016-2019 | 196 | 0.861 | -0.338 | 0.904 | 1.220 |
| A513 | 2020-2022 | 129 | 0.636 | 3.008 | 0.738 | 3.017 |
| A513 | 202301-202339 | 11 | 0.286 | 0.701 | 0.942 | 0.927 |
| A513 | 202340-202423 | 11 | -0.350 | -0.956 | 0.780 | 1.016 |
| A609 | 2014-2015 | 83 | -1.699 | 1.513 | 1.699 | 1.673 |
| A609 | 2016-2019 | 190 | -1.655 | -2.837 | 1.655 | 3.146 |
| A609 | 2020-2022 | 141 | -2.099 | 1.546 | 2.099 | 1.774 |
| A609 | 202301-202339 | 39 | -1.932 | 0.262 | 1.932 | 1.609 |
| A609 | 202340-202423 | 35 | -2.080 | -1.936 | 2.080 | 1.936 |
| A728 | 2014-2015 | 92 | -0.451 | 1.360 | 0.563 | 1.619 |
| A728 | 2016-2019 | 188 | -0.433 | -2.363 | 0.532 | 2.417 |
| A728 | 2020-2022 | 101 | -0.913 | 0.214 | 0.931 | 0.772 |
| A728 | 202301-202339 | 39 | -0.780 | -0.611 | 0.780 | 0.866 |
| A728 | 202340-202423 | 33 | -1.115 | -1.316 | 1.115 | 1.316 |

- **2014–2015 → 2016–2019:** `tempmed` da API cai em relação ao sprint. Mediana de sprint − API nos 320 municípios: −0,42 em 2014–15 e +1,71 em 2016–19. No varrimento (média de 16 semanas antes e depois), o salto fica em **SE 201549** em 5 dos 6 municípios (em Brasília, o máximo é 201640, mas a série semanal também salta em 201549). Em 201605–06, há um retorno breve ao nível antigo.
- **2019 → 2020:** a API volta ao nível anterior por volta de **SE 202002** (salto de 2,01 na mediana). A semana 202001 está entre as excluídas por duplicidade. A transição não é limpa: 202006–202010 têm valores intermediários, e o ponto de máximo varia entre municípios (`q9_saltos_6municipios.csv`). Mediana em 2020–22: −0,53.
- **2023:** em **SE 202323–202324 e 202328–202346, `tempmed` é numericamente igual a `temp_med` do sprint nos 320 municípios** (fração 1,000, tolerância de 0,00015 °C). Fora dessas semanas, a igualdade é só coincidência pontual. A partir de 202347, a diferença absoluta média fica em ~0,5 °C (`q9_tempmed_igualdade_por_SE.csv`). Em Goiânia, um único `versao_modelo` (2023-08-20) cobre de 201402 a 202048, atravessando as viradas de 2015 e 2020, de modo que essa coluna não as explica.

**Conferência com o INMET:** nos anos dos regimes, o viés do sprint fica estável por estação, com variação pequena (A002: −0,01 a −0,54; A001: +0,98 a +0,33; A609: −1,66 a −2,10), enquanto o da API muda até ~2,7 °C em Goiânia (−2,0 → −4,7 → −2,5) e até 4,4 °C em Resende (+1,5 → −2,8 → +1,5). Logo, a mudança é da API. Em Taubaté e Ouro Branco (auxiliares), o padrão é o mesmo. O viés do sprint tem uma tendência lenta, de cerca de −0,3 a −0,6 °C após 2020, em Brasília, Goiânia e Taubaté. Resende mantém viés próprio de ~−2 °C no sprint em todos os anos, que pode refletir a estação ou a grade; os dados não separam as duas coisas.

Há ainda oscilações em 2017 (saltos em torno de 201736–201746) que tratei como variação dentro do regime; série semanal em `q9_dif_sprint_menos_api_semanal_6mun.csv`.

**`tempmed` ausente nos 6 municípios:** 0–1 semana em 2016, 9–12 em 2017, 0–3 em 2018, 4 em 2020, e 9 em Recife em 2021.

**Sensibilidade ao fuso (UTC sem conversão):**
A001 sprint MAE 0,757, API 1,468; A002 0,430, 3,062; A301 0,604, 0,656; A513 0,849, 2,274; A609 1,851, 2,289; A728 0,694, 1,676. A diferença é de no máximo ~0,01 °C.

---

## Q10. `precip_tot`

**Dicionário, p. 2 (Tabela 2):** "precip_tot float (mm) Total precipitation". "precip_min float (mm/h) Minimum precipitation rate"; "precip_med float (mm/h) Average precipitation rate"; "precip_max float (mm/h) Maximum precipitation rate". `rainy_days`: "Number of days in the week which `precip_tot > 0.03`." Agregação: "temperature, humidity and precipitation, originally by hour, was first aggregated by day (min, max, mean), and these daily measures were aggregated by epidemiological week (mean)." A Tabela S3 (suplemento, p. 24) repete essas descrições.

**Resposta: os dados não sustentam `precip_tot` como total semanal em mm.**

**Relação com as outras colunas (`s_q10.py`, `s_q10b.py`):** `precip_tot` é **8 × `precip_med`**, com arredondamento. Em 3.663.598 das 3.663.611 linhas com `precip_med` > 0,001 fora das semanas duplicadas, a razão arredonda para 8 (faixa de 7 a 9 nas demais). |`precip_tot` − 8×`precip_med`| ≤ 0,0008 em todas as linhas com `precip_med` > 0 fora das semanas duplicadas, o que é compatível com arredondamento a 4 casas. A correlação é 1,0. As razões extremas de 3 a 13 do `q10_relacao_colunas.csv` são só efeito de arredondamento em valores muito pequenos. `precip_tot` é ≤ `precip_max` em 7,5% das linhas (a coluna `precip_max` é taxa em mm/h; comparar as duas só faz sentido numericamente). `precip_min` ≤ `precip_med` ≤ `precip_max` em 100%.

| medida | unicas | duplicadas |
|---|---|---|
| conjunto | semanas_unicas | semanas_duplicadas |
| linhas | 4144080 | 122540 |
| med_zero | 258505 | 3200 |
| razao_min | 3 | 4 |
| p001 | 4 | 5 |
| p50 | 8 | 8 |
| p999 | 11 | 10.22033 |
| razao_max | 13 | 14 |
| frac_entre_7_9 | 0.76709 | 0.81976 |
| corr_tot_med | 1 | 1 |
| tot_le_max | 0.07534 | 0.03638 |
| med_le_max | 1 | 1 |
| min_le_med | 1 | 1 |
| tot_medio | 1.15395 | 1.85431 |
| tot_p50 | 0.5746 | 1.0207 |
| tot_p99 | 6.45852 | 10.132 |
| tot_max | 36.679 | 73.8114 |
| med_medio | 0.14424 | 0.23179 |
| max_medio | 0.56128 | 0.91243 |
| rainy_mean | 4.431 | 2.87997 |

**Contra o INMET** (soma das horas válidas na semana local; exigi ≥ 120 horas de precipitação; sem preenchimento de faltas; excluídas as 11 semanas duplicadas):

| codigo | municipio | tipo | n | inmet_media_semana | precip_tot_media | razao_inmet_sobre_tot | r_tot | MAE_tot | vies_tot | MAE_tot_x7 | vies_tot_x7 | razao_inmet_sobre_tot_x7 | MAE_med_x168 | vies_med_x168 | razao_inmet_sobre_med_x168 | fator_MQO_origem_tot |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A001 | Brasília | propria | 537.000 | 26.609 | 1.146 | 23.228 | 0.773 | 25.485 | -25.464 | 19.177 | -18.590 | 3.318 | 13.017 | -2.552 | 1.106 | 20.842 |
| A002 | Goiânia | propria | 516.000 | 25.188 | 0.964 | 26.132 | 0.771 | 24.238 | -24.224 | 18.970 | -18.441 | 3.733 | 12.898 | -4.947 | 1.244 | 22.829 |
| A301 | Recife | propria | 393.000 | 37.800 | 0.929 | 40.692 | 0.686 | 36.886 | -36.871 | 31.690 | -31.297 | 5.813 | 22.677 | -18.292 | 1.938 | 40.204 |
| A513 | Ouro Preto | auxiliar_OuroBranco | 432.000 | 27.803 | 1.351 | 20.583 | 0.778 | 26.543 | -26.452 | 19.698 | -18.348 | 2.940 | 14.875 | 0.563 | 0.980 | 18.242 |
| A609 | Resende | propria | 503.000 | 26.565 | 1.797 | 14.779 | 0.742 | 24.842 | -24.767 | 16.402 | -13.982 | 2.111 | 18.541 | 11.182 | 0.704 | 14.374 |
| A728 | SJC | auxiliar_Taubate | 466.000 | 24.897 | 1.296 | 19.214 | 0.793 | 23.647 | -23.601 | 16.975 | -15.826 | 2.745 | 12.489 | 2.314 | 0.915 | 19.347 |

A média semanal do INMET é de 25–38 mm, e a de `precip_tot` é de 0,9–1,8. A razão INMET/`precip_tot` é de **14,8 a 40,7 vezes** nas estações, com Pearson de 0,69 a 0,79. Em Goiânia, por exemplo, nas semanas retidas de 2023, a soma de `precip_tot` é 36, contra 1.316 mm do INMET. Multiplicar por 7 ainda não fecha (razão de 2,1 a 5,8). Por outro lado, `precip_med` × 168 fica em ordem de grandeza compatível (razão de 0,70 a 1,94). Isso é só descritivo: uma estação pontual não equivale à média de ERA5 no município, e eu não sei como a coluna foi calculada. Restringir a semanas com 168 h de precipitação não muda o quadro (por exemplo, A002, razão 26,4).

Por ano em `q10_contra_inmet_por_ano.csv`.

**Outro achado:** `rainy_days` passa de 7 em uma única semana, **SE 202313 (2023-03-26)**: 3.407 linhas, com valores de 8, 9 e 10 (`q10_rainy_days_acima_de_7.csv`). Isso é impossível pela definição do dicionário.

---

## Q11. Colunas de `dengue.csv.gz`

Colunas presentes (14): `date`, `year`, `epiweek`, `casos`, `geocode`, `regional`, `regional_geocode`, `macroregional`, `macroregional_geocode`, `uf`, `train_1`, `train_2`, `target_1`, `target_2`.

**`Rt` e `p_rt1` não estão presentes**, embora o dicionário (p. 1, Tabela 1) as liste: "Rt float Point estimate of the reproductive number of dengue, provided by Infodengue" e "p_rt1 float Probability (Rt > 1), provided by Infodengue". A Tabela S2 do suplemento (p. 23) também as lista. As duas são as únicas colunas descritas que faltam. Existem na API (`Rt`, `p_rt1`), mas não no arquivo do sprint.

---

## Limites

- Os arquivos do SINAN têm data de 05/10/2026, a API foi baixada em 2026, e o sprint termina em 2024. Diferenças podem refletir data de extração. Nenhum dado aqui prova a causa.
- A Q1 cobre só 320 dos 5.561 municípios do sprint (pasta `infodengue_grandes` mais Ouro Preto), e isso não é amostra aleatória.
- Estações pontuais não medem a mesma coisa que uma grade ou uma média municipal; a comparação serve para medir diferença e estabilidade, não para definir "verdade".
- Sem estação em SJC e Ouro Preto, os números desses municípios contra o INMET são auxiliares.
- Temporários: os parquets intermediários ficaram em `D:\poc-dados-data\tmp\cego\excl_b\` (sem `.dbf`), e os scripts dependem deles ou os recriam.
