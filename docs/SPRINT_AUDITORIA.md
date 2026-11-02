# Auditoria do Sprint de Dengue 2024 e escolha das fontes do TCC

Investigação feita em 02/11/2026. Os números vêm dos scripts `20` a `28` e estão em
[`outputs/sprint/`](../outputs/sprint). **SINAN: snapshot de 05/10/2026. API do InfoDengue: snapshot de
02/11/2026.** O que não pude confirmar está marcado como **não verificado**.

## 1. Resumo executivo

1. **O `casos` do arquivo público do Zenodo muda de definição em 2020:** é notificação até 2019 e prováveis (`casprov`) de 2020 a 2023. O dicionário descreve tudo como prováveis.
2. **Por isso, a série de casos do TCC é o SINAN (prováveis) desde 2014.** O sprint fica para clima, flags e referência com o IMDC.
3. **A temporada 2024 do sprint termina na SE 23** e não tem definição estável. No Espírito Santo, SE 19–23 têm 0 casos no sprint contra 13.653 no SINAN.
4. **A temperatura certa é o ERA5 do sprint:** erro de 0,36 a 0,85 °C contra o INMET. A API do InfoDengue chega a 4,30 °C e muda de nível em 2016 e 2020.
5. **Município recomendado: Goiânia.** Com Brasília, é um dos dois únicos candidatos com sinal claro nas duas temporadas, e está num estado do IMDC. SJC, Ouro Preto e Recife falham em 2023.
6. **Moreira et al. fica só como checagem:** herda as notificações e a temperatura da API.
7. **Principais riscos:** 1,44 milhão de agentes no JADE (não testado); SINAN 19% abaixo de `casprov` em Goiânia 2024 (causa não verificada); o IMDC pontuou estados, não municípios.

## 2. O que a investigação anterior concluiu e o que muda

A investigação de 05/10/2026 ([`RELATORIO.md`](RELATORIO.md)) recomendou a extração própria (opção d), descartou Moreira como fonte e sugeriu SJC/2015.

| Tema | Antes | Agora |
|---|---|---|
| Casos | SINAN, prováveis | **Mantido**, agora desde 2014 para todos |
| Temperatura | `tempmed` da API como opção | **Trocada** pelo ERA5 do sprint (seção 5) |
| Município e temporada | SJC, 2015 (2024 como validação) | **Goiânia**, temporadas 2023 e 2024: o protocolo IMDC exige as duas |
| Moreira | Só checagem | **Mantido**, com um motivo a mais: a temperatura também herda a API |

**Correção de uma orientação minha.** Em conversa anterior, recomendei o InfoDengue como fonte principal da série semanal de casos e clima. Essa recomendação não vale mais: a coluna `casos` inclui descartados e `tempmed` tem quebras de nível.

## 3. Auditoria do sprint

Fonte: [Zenodo, DOI 10.5281/zenodo.13328231](https://doi.org/10.5281/zenodo.13328231), CC BY 4.0. MD5 conferido: `66ab6e5efe7566afca390f51a160310a`. Esquema completo em `esquema.csv`.

| Arquivo | Conteúdo real | Chave | Diferença em relação à documentação |
|---|---|---|---|
| `dengue.csv.gz` | 4.187.433 linhas, 5.561 municípios, 27 UFs, SE 201001–**202423** | `geocode`, `epiweek` | Dicionário diz até 202424; **sem `Rt` e `p_rt1`**; 9 municípios a menos que o clima |
| `climate.csv.gz` | 4.266.620 linhas, 5.570 municípios, SE 200952–**202424** | `geocode`, `date` (com duplicatas) | Dicionário diz até 202423: as datas de casos e clima estão invertidas |
| `enso`, `iod`, `pdo` | Séries semanais, 04/10/1992 a 09/06/2024 | `date` | Suplemento fala em índices mensais (`IMDC24`, p. 4) |
| `environ_vars.csv.gz` | Bioma, altitude, Köppen | `geocode` | Nomes corrompidos (`GOI¶NIA`); 7 municípios de casos ausentes |
| `IBGE_POPTCU.csv.gz` | População 1992–2021 | `MUNIC_RES`, `ANO` | Tabela S6 diz 2010–2021 |
| `regic2018.csv` | Hierarquia urbana | `geocode` | Separador `;` e codificação não UTF-8 |
| `episcanner/episcanner.duckdb` | 27 tabelas por UF: R0, pico, duração, para dengue, zika e chik | `geocode`, `year`, `disease` | Não estava na sua lista; citado no `IMDC24`, p. 4 |

Os arquivos se ligam por `geocode` e `epiweek`/`date`.

### Qualidade dos casos
Não há nulos, negativos, duplicatas, valores não inteiros nem semanas faltando; todos os 5.561 municípios têm as 753 semanas. Os problemas são de significado (seção 4), não de preenchimento.

### Flags

| Flag | Tabela S2 diz | O que marca de fato |
|---|---|---|
| `train_1` | Primeiro treino (pré-temporada 22/23) | SE 201001–202240 |
| `train_2` | **Primeira validação** (temporada 22/23) | SE 201001–202340: é o **segundo treino** |
| `target_1` | **Segundo treino** ("23/23") | SE 202241–**202339**: é a **primeira validação**, sem a SE 40 |
| `target_2` | Segunda validação (23/24) | SE 202341–202423 |

- **As descrições de `train_2` e `target_1` estão trocadas**, e "23/23" é erro de digitação: suspeitas confirmadas.
- **As flags de treino não param na SE 25.** O protocolo treina até a SE 25, mas as flags vão até a SE 40. Usá-las direto vazaria 15 semanas para o treino.
- `target_1` omite a SE 40/2023. As flags não variam entre municípios.

O conjunto final recria as janelas pelo protocolo e não usa essas flags.

### Clima
- **Duplicatas:** 11 semanas têm duas linhas com valores diferentes (61.270 linhas extras), e são exatamente as semanas que cruzam o ano civil na faixa com casos. Parecem fragmentos de um processamento por ano (causa **não verificada**). Contra o INMET, a média ponderada pelos dias erra menos: 0,74 °C, contra 0,80 °C e 1,24 °C das linhas isoladas, em 8 semanas. O conjunto final usa a ponderada.
- **Precipitação:** `precip_tot` é 8× `precip_med` na mediana, logo não é um total semanal. A [documentação da Mosqlimate](https://api.mosqlimate.org/docs/datastore/GET/climate/) registra um bug de ETL na precipitação antiga. **Não use a precipitação do arquivo sem revisar.** O modelo atual não precisa dela.
- **`rainy_days`:** chega a 10 em uma semana, só em 26/03/2023 (3.407 linhas).
- **Temperatura:** sem nulos; `temp_min ≤ temp_med ≤ temp_max` sempre.

### Células do ERA5
Só 196 de 5.570 municípios têm série idêntica a outro (grupos de até 3), porque a agregação por município não reproduz a grade. Por isso medi também a diferença absoluta média de `temp_med`: 3.677 municípios têm algum vizinho a menos de 0,05 °C.

| Candidato | Série idêntica | < 0,05 °C | < 0,25 °C | < 0,5 °C |
|---|---|---|---|---|
| Goiânia | 0 | 1 | 6 | 42 |
| Brasília | 0 | 0 | 8 | 10 |
| Ouro Preto | 0 | 1 | 7 | 75 |
| SJC | 0 | 1 | 7 | 66 |
| Recife | 0 | 5 | 34 | 148 |
| Resende | 0 | 0 | 2 | 40 |

Cada município tem **um único valor** de temperatura por semana, então o ambiente espacial não terá gradiente de temperatura interno. A grade de 0,25° que você citou é **não verificada**: a documentação da Mosqlimate aponta para ERA5-Land, e o paper cita Muñoz Sabater (2019), mas nenhuma das duas fontes informa a resolução.

## 4. Validação cruzada

### Quebra de definição em 2020
Semanas em que `casos` e `casprov` da API diferem. Evidência completa em [`DECISOES_SPRINT.md`](DECISOES_SPRINT.md).

| Período | Igual a `casos` | Igual a `casprov` | Nenhuma |
|---|---|---|---|
| 2014–2019 (320 municípios) | 100% | 0% | 0% |
| 2020–2023 (320 municípios) | 0% | 100% | 0% |
| 2024 até a SE 23 | 0,4% | 24,4% | 75,2% |

### Sprint contra o SINAN, por período

| Município | 2014–2019: razão (r) | 2020–2023: razão (r) | 2024 até SE 23: razão (r) |
|---|---|---|---|
| Goiânia | 1,15 (0,993) | 1,03 (0,992) | 0,95 (0,895) |
| Brasília | 1,36 (0,993) | 1,11 (0,989) | 1,04 (0,998) |
| Ouro Preto | 1,77 (0,939) | 0,63 (0,931) | 0,55 (0,919) |
| SJC | 4,27 (0,758) | 1,43 (0,908) | 1,08 (0,991) |
| Recife | 1,81 (0,977) | 1,48 (0,994) | 4,01 (0,905) |
| Resende | 1,84 (0,992) | 1,48 (0,935) | 1,12 (0,978) |

Razão = total do sprint ÷ total do SINAN; r = Pearson semanal.

- **Até 2019:** o sprint é igual à coluna `casos` da API em todas as semanas, e igual a Moreira nos 3 municípios dele. A diferença para o SINAN são os descartados.
- **2020 em diante:** o sprint é igual a `casprov`, mas `casprov` não é igual ao SINAN. A causa dessa diferença é **não verificada**.
- **Maiores divergências:** semana a semana em `validacao_maiores_divergencias.csv`; totais anuais em `validacao_anual.csv`.
- **Virada do ano:** há salto da SE 52 para a SE 01 em todas as fontes, inclusive no SINAN (Goiânia, SE 202152 → 202201: 452 → 1.419). Nas semanas finais do ano, a API e o sprint ficam abaixo do SINAN (SE 202251: 74 contra 354). Em SJC e Recife, não há concentração de sintomas em 1º de janeiro. Causa **não verificada**.
- **API entre 05/10 e 02/11/2026:** totais idênticos em todas as temporadas e municípios.

### Temporada 2024: sprint × dados atuais
Janela principal, SE 41/2023 a SE 23/2024.

| Município | Sprint | `casprov` atual | SINAN atual | Entradas líquidas | Saídas líquidas | Digitados após o corte* | Sem encerramento em 15/06** |
|---|---|---|---|---|---|---|---|
| Goiânia | 45.467 | 58.583 | 47.417 | 13.122 | 6 | 3.794–10.666 | 21,5% |
| Brasília | 282.966 | 288.696 | 268.054 | 6.869 | 1.139 | 1.934–9.949 | 11,5% |
| Ouro Preto | 1.991 | 3.100 | 3.615 | 1.109 | 0 | 538–1.044 | 11,1% |
| SJC | 98.141 | 95.003 | 90.719 | 2.048 | 5.186 | 26–6.561 | 9,6% |
| Recife | 6.820 | 4.158 | 1.845 | 113 | 2.775 | 42–283 | 39,7% |
| Resende | 10.703 | 12.154 | 9.552 | 1.451 | 0 | 972–1.253 | 9,3% |

Entradas e saídas: `casprov` atual contra o sprint, somando semana a semana em 2024. Os dois lados vêm do mesmo pipeline, o que elimina a diferença estrutural contra o SINAN. Como são líquidas por semana, são limites inferiores.
\* Prováveis do SINAN atual digitados depois de 15/08/2024 (menor valor) ou de 15/06/2024 (maior valor).
\*\* Prováveis atuais encerrados depois de 15/06/2024 ou sem data de encerramento.

**Atraso de notificação (verificado em parte).** `DT_DIGITA` mostra que há registros digitados depois do corte, e isso é uma medida direta. Em Goiânia, o déficit se concentra no fim da janela: em SE 19–23 o sprint tem 63% do SINAN. A **data exata do corte é não verificada**: tentei reconstruí-la pela digitação, e o melhor ajuste varia de maio a setembro conforme o município.

**Descartes ainda não processados (não verificado).** O SINAN público não tem descartados, então não dá para observá-los diretamente. As saídas líquidas de SJC e Recife são compatíveis com essa hipótese, assim como os 39,7% de Recife sem encerramento em 15/06. Em Recife, o portal municipal mostra 7.933 notificados e 1.858 prováveis nessa janela, e o sprint (6.820) fica entre os dois. São indícios, não prova.

**Interrupção de fluxo (não verificado).** Em Ouro Preto, SE 19–23 têm 0 no sprint e 344 no SINAN. Por UF (`temporada_2024_uf.csv`):

| UF | Sprint ÷ SINAN em SE 19–23 |
|---|---|
| ES | 0,00 (0 contra 13.653) |
| AP | 0,09 |
| AL | 0,37 |
| **MG** (IMDC) | 0,61 |
| **GO** (IMDC) | 0,77 |
| **PR** (IMDC) | 0,88 |
| **CE** (IMDC) | 1,27 |
| **AM** (IMDC) | 1,94 |

O déficit não é homogêneo. Em ES, AP e Ouro Preto, ele parece uma interrupção do fluxo, mais do que atraso comum.

### Extensão até a SE 40/2024

| Município | SINAN (snapshot 05/10/2026) | `casprov` atual | Sprint (só até SE 23) |
|---|---|---|---|
| Goiânia | 56.051 | 69.333 | 45.467 |
| Brasília | 272.620 | 293.629 | 282.966 |
| Ouro Preto | 3.703 | 3.173 | 1.991 |
| SJC | 98.233 | 102.803 | 98.141 |
| Recife | 2.606 | 5.779 | 6.820 |

## 5. Temperatura: comparação com o INMET

As estações automáticas ([dados históricos do INMET](https://portal.inmet.gov.br/dadoshistoricos)) dão uma terceira fonte independente. Ouro Preto e SJC ficaram de fora porque não há estação com o nome do município. A estação de Recife não está no zip de 2024 e, em 2023, não teve semanas suficientes.

| Estação | Ano | ERA5 do sprint: erro (viés) | API: erro (viés) |
|---|---|---|---|
| Goiânia A002 | 2015 | 0,38 (−0,19) | 2,11 (−2,11) |
| | 2018 | 0,39 (−0,30) | **4,30 (−4,30)** |
| | 2021 | 0,46 (−0,40) | 2,17 (−2,17) |
| | 2023 | 0,54 (−0,48) | 1,60 (−1,55) |
| | 2024 | 0,47 (−0,40) | 0,75 (−0,69) |
| Brasília A001 | 2015 | 0,80 (+0,80) | 0,60 (−0,38) |
| | 2018 | 0,85 (+0,85) | 2,55 (−2,54) |
| | 2021 | 0,63 (+0,63) | 0,70 (+0,60) |
| | 2023 | 0,42 (+0,39) | 0,65 (+0,61) |
| | 2024 | 0,36 (+0,33) | 0,50 (+0,48) |
| Recife A301 | 2015 | 0,72 (−0,71) | 0,96 (+0,93) |
| | 2018 | 0,56 (−0,55) | 0,58 (−0,25) |
| | 2021 | 0,56 (−0,56) | 0,60 (−0,34) |

Erro absoluto médio e viés em °C. O ERA5 só perde em Brasília 2015.

A diferença entre ERA5 e API por ano (`clima_vies_por_ano.csv`) mostra degraus em 2016 e 2020, em quase todos os municípios: em SJC, de −1,82 °C em 2015 para +2,08 °C em 2016 e de +2,01 °C em 2019 para −1,18 °C em 2020. Isso sugere mudança de fonte na API, mas a causa é **não verificada**. Como a temperatura de Moreira tem a mesma correlação com o ERA5 que a da API, ela herda o problema.

**A partir da SE 25/2024 o sprint não tem clima.** A extensão usa `tempmed` da API, marcada em `fonte_temp`; em 2024 ela está próxima do ERA5. A alternativa mais consistente é o ERA5-Land diário da Mosqlimate, que pede chave de API (decisão sua).

## 6. Matriz de adequação

| Fonte | Série semanal de prováveis, 2023 e 2024 completas | Definição do IMDC | Temperatura semanal | População abaixo do município | Casos abaixo do município |
|---|---|---|---|---|---|
| **SINAN** (FTP) | ✅ até SE 40/2024 | ⚠️ mesmo conceito, números diferentes | ❌ | ❌ | ❌ |
| **Sprint** | ⚠️ 2023 sim; 2024 só até SE 23; quebra em 2020 | ✅ é o arquivo público do desafio | ✅ até SE 24/2024 | ❌ | ❌ |
| **API InfoDengue** | ⚠️ `casprov` sim, mas difere do SINAN | ⚠️ igual ao sprint só em 2020–2023 | ⚠️ com quebras em 2016 e 2020 | ❌ | ❌ |
| **Moreira v2** | ❌ notificações | ❌ | ⚠️ herda a API | ❌ | ❌ |
| **Censo 2022** | ❌ | ❌ | ❌ | ✅ setor | ❌ |
| **Portal do Recife** | ✅ só Recife | ⚠️ com descartados identificáveis | ❌ | ❌ | ✅ bairro × semana |
| **INMET** | ❌ | ❌ | ✅ como checagem; nem todo município tem estação | ❌ | ❌ |

O IMDC define caso provável como confirmado por laboratório ou por critério clínico-epidemiológico, ou ainda em investigação (`IMDC24`, p. 4).

## 7. Escolha do município

Sinal claro: incidência acima de 300/100 mil e pico semanal de pelo menos 20, o mesmo critério da triagem nacional. Dados do SINAN.

| Critério | Goiânia | Brasília | Ouro Preto | SJC | Recife |
|---|---|---|---|---|---|
| População 2022 (agentes) | 1.437.366 | 2.817.381 | 74.821 | 697.054 | 1.488.920 |
| Semanas sem caso, 2014–2025 | 0% | 0% | 62,2% | 2,6% | 0% |
| **t2023:** prováveis; incidência; pico | 21.473; 1.494; 899 | 30.841; 1.095; 1.090 | 188; 251; 23 | 1.001; 144; 101 | 1.395; 94; 61 |
| **t2024 até SE 23:** idem | 47.417; 3.299; 2.850 | 268.054; 9.514; 22.140 | 3.615; 4.832; 321 | 90.719; 13.015; 8.375 | 1.845; 124; 153 |
| Sinal claro em 2023 / 2024 | ✅ / ✅ | ✅ / ✅ | ❌ / ✅ | ❌ / ✅ | ❌ / ❌ |
| UF no IMDC | ✅ GO | ❌ | ✅ MG | ❌ | ❌ |
| Setores; domicílios | 2.310; 655.531 | 5.418; 1.172.689 | 202; 37.581 | 1.554; 282.214 | 2.836; 644.213 |
| Divisão interna | 64 subdistritos; sem bairros | 33 RAs; sem malha de bairros | 13 subdistritos; sem bairros | 37 bairros (97,8% da pop.) | 95 bairros (100%) |
| Casos abaixo do município | ❌ | Só PDF | ❌ | ❌ | ✅ semanal |
| Estação INMET (checagem) | ✅ A002 | ✅ A001 | ❌ | ❌ | ✅ A301, até 2021 |

O CNEFE não foi baixado. Domicílios vêm dos agregados por setor do Censo 2022.

**Recomendação: Goiânia.** Tem sinal claro nas duas temporadas e está em um estado do IMDC. Tem metade dos agentes de Brasília, e a temperatura do sprint foi conferida contra estação local.

**Por que não os outros:**
- **Brasília:** a alternativa direta, mas com o dobro de agentes e fora dos estados do IMDC.
- **SJC:** 2023 tem só 144/100 mil, então a validação fora da amostra não testaria uma temporada com sinal claro. Entre os candidatos, tem menos da metade dos agentes de Goiânia.
- **Ouro Preto:** melhor em número de agentes, mas 2023 fica abaixo do limiar e 62% das semanas não têm caso.
- **Recife:** ver abaixo.

### Recife por bairro
Os dados por bairro existem nas duas temporadas e são consistentes com o SINAN (razão de 1,06 em 2023 e 1,01 em 2024). Mas o sinal é fraco:

| Temporada | Prováveis com bairro | Sem bairro | Mediana por bairro na temporada | Células bairro × semana com zero | Maior célula |
|---|---|---|---|---|---|
| 2023 | 1.469 | 0,5% | 5 | 81,6% | 10 |
| 2024 (SE 23) | 1.836 | 1,2% | 4 | 80,4% | 31 |

**Custo da malha de bairros:**
- os nomes já estão pareados: 94 de 166 grafias têm código, e as sem código somam só 527 de 110.126 notificações;
- os 95 bairros já têm população, e a malha está pronta (`outputs/final/malha_recife_bairros.gpkg`);
- o custo real é outro: a incidência fica abaixo do limiar, os arquivos do portal trazem dados sensíveis, e 80% de células zeradas limitam a validação espacial.

## 8. Recomendação

| Uso no TCC | Fonte |
|---|---|
| Casos (treino e validação) | SINAN, prováveis por SE de sintomas, snapshot de 05/10/2026, desde 2014 |
| Temperatura até SE 24/2024 | ERA5 do sprint, ponderando as semanas que cruzam o ano |
| Temperatura da extensão | `tempmed` da API, marcada; preferível trocar por ERA5-Land da Mosqlimate |
| Janelas | Protocolo IMDC, recriadas no conjunto final, sem usar as flags |
| Referência com o IMDC | `casos` do sprint, só a partir de 2020 |
| Ambiente espacial | Censo 2022 por setor: população e domicílios |
| Moreira et al. | **Só checagem e citação** como trabalho anterior |

O conjunto está em `outputs/sprint/final/`, com dicionário em [`DICIONARIO_SPRINT.md`](DICIONARIO_SPRINT.md). As decisões estão em [`DECISOES_SPRINT.md`](DECISOES_SPRINT.md).

### Riscos
1. **Número de agentes:** 1,44 milhão no JADE não foi testado. Pode exigir amostragem ou agentes que representem grupos.
2. **SINAN × `casprov` em Goiânia:** em 2024 (até SE 23), 47.417 contra 58.583. Em 2014, 18.623 contra 28.425, o que sugere um SINAN incompleto nesse ano. Causa **não verificada**. Recomendo rodar a pontuação também com `casprov`, como sensibilidade.
3. **TabNet:** a conferência de Goiânia falhou duas vezes por conexão recusada (script `28`). A extração só foi conferida no TabNet em SJC, então para Goiânia é **não verificada**.
4. **Comparação com o IMDC:** o desafio pontuou estados. Seus escores por município usam o mesmo protocolo, mas não são diretamente comparáveis aos dele.
5. **Virada do ano:** o salto da SE 52 para a SE 01 cai dentro das temporadas e pode distorcer a curva observada.
6. **Temperatura única por município:** não há gradiente interno.
7. **Snapshot:** os arquivos "FINAIS" do SINAN são republicados.

### Esforço (estimativa)
- **Já feito:** conjunto final, janelas e setores.
- **Até 1 dia:** chave da Mosqlimate e temperatura da extensão; repetir o TabNet quando voltar.
- **1 a 2 dias:** leitor do CSV em Java e script de pontuação ligado às janelas.
- **A definir:** escala de agentes no JADE, que depende de um teste de carga.

## 9. Como reproduzir

```
pip install -r requirements.txt
cd scripts
python 20_sprint_download.py        # download e MD5
python 21_sprint_teste_casos.py     # teste de casprov × casos
python 22_sprint_auditoria.py       # esquema, flags, clima
python 24_sinan_digitacao.py        # precisa de SINAN_TMP com espaço em disco
python 25_sprint_validacao.py       # validação cruzada
python 23_clima_inmet.py            # depende da saída do 25
python 26_sprint_candidatos.py      # candidatos e Censo
python 27_sprint_conjunto_final.py  # conjunto final
python 28_tabnet_goiania.py         # opcional; falhou em 02/11/2026
```

Não há pacote novo além do `requirements.txt` existente. Por padrão, o sprint fica em `D:/poc-dados-data/raw/sprint` (variável `SPRINT_DIR`).

**Fontes não usadas como evidência:** [Ganem et al.](https://arxiv.org/abs/2410.18945) e o [`sprint-template`](https://github.com/Mosqlimate-project/sprint-template): as páginas que li não tratam da definição de caso nem das janelas de validação. Li só o resumo de Ganem e o README do template. O IMDC foi consultado pelo preprint do medRxiv e pelo suplemento na sua pasta (doi:10.1101/2025.05.12.25327419), não pela versão da PNAS.
