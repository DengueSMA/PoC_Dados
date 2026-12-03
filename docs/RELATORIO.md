# POC de dados — Simulação multiagente da dengue (TCC, Engenharia de Software/UnB)

Investigação feita em 05/10/2026. Todos os números deste relatório foram produzidos pelos scripts em
[`scripts/`](../scripts) e estão salvos em [`outputs/`](../outputs). Cada afirmação traz o link da
fonte. O que não foi possível confirmar está marcado como **não verificado**.

---

## Caminho percorrido

Ordem real do trabalho, o que cada passo respondeu e onde está a evidência.

1. **Ponto de partida.** A tarefa trazia três municípios (SJC, Ouro Preto e Resende), que vêm do
   dataset de Moreira et al. Eles **não foram escolhidos por mim**; foram o objeto da auditoria.
2. **Auditoria de Moreira** (`01`, `02`). Baixei v1 e v2 do Zenodo e chequei esquema, lacunas e
   duplicatas. Primeira descoberta: a v2 corrige a v1, e as séries semanal e anual têm definições de
   caso diferentes.
3. **De onde vêm os números de Moreira?** (`03`, `04`, `07`)
   - Baixei o InfoDengue e extraí o SINAN direto do FTP do DATASUS para os 3 municípios.
   - A série semanal R1 bateu 100% com `casos` do InfoDengue (notificações).
   - Os anuais bateram com contagens do SINAN.
   - O SINAN público não tem descartados, então é a série de prováveis.

   Conclusão: Moreira não acrescenta dado próprio e usa, na série semanal, a definição de caso
   inadequada para o SIR (seção 2).
4. **As ferramentas concordam?** (`05`, `06`, `08`) Extraí o mesmo recorte (SJC/2015) com PySUS e
   microdatasus e consultei o TabNet. Tudo idêntico, então a extração própria é confiável (seção 3.2).
5. **Outras bases prontas** (seção 3.1). Brazil Data Commons, Base dos Dados e datasets publicados:
   nenhuma resolvia melhor. Isso fecha a escolha das opções (seção 0).
6. **Comparação dos 3 municípios** (`11`). Com SINAN, InfoDengue e IBGE: SJC tem a série mais
   coerente; Ouro Preto tem séries pequenas; Resende tem SINAN incompleto.
7. **Busca por casos abaixo do município.** Nenhum dos 3 tem bairro no SINAN público.
   - Procurei, via API CKAN, em 8 portais municipais de dados abertos.
   - Só **Recife** publica casos por bairro. Fortaleza, São Paulo e Porto Alegre não tinham conjunto
     de dengue; Belo Horizonte, dados.gov.br, Curitiba e Natal não responderam à API.
   - Recife entrou como 4º candidato **por esse motivo**, não por indicação de artigo, e passou pela
     mesma análise (`10`, `11`).
8. **Limite da comparação inicial.** Ela cobria só 4 municípios. Para não depender da escolha de
   Moreira nem da sorte da busca, fiz depois uma **triagem nacional** de todos os municípios com
   100 mil habitantes ou mais, com critérios fixados antes de ver os resultados (seção 5.1).
9. **Brasília**, a pedido, foi avaliada **com os mesmos critérios** da triagem, sem critério extra.
   O resultado está em documento separado: [`BRASILIA.md`](BRASILIA.md).

---

## 0. Opções avaliadas

A pergunta da POC era escolher, com evidência, entre quatro opções. Cada uma foi testada assim:

| Opção | O que significa | O que foi testado | Evidência principal | Veredito |
|---|---|---|---|---|
| **(a)** Usar Moreira et al. como está | Consumir os CSVs do Zenodo direto no simulador | Download das versões v1 e v2 com checksum; auditoria de esquema, lacunas, nulos, duplicatas e saltos; validação cruzada com InfoDengue, SINAN e TabNet (seções 2.3–2.5) | R1 é a série de **notificações com descartados** (até 31× os prováveis em anos não epidêmicos); definição de caso e data de referência não documentadas; `epi_weeks` sem ano; ausências espúrias em R21; v1 com separador de milhar errado | **Descartada.** Definição de caso inadequada para calibrar um SIR. |
| **(b)** Moreira et al. com correções e validação cruzada | Manter o dataset, corrigir problemas e trocar o que for inadequado | Reprodução de R1 a partir da API do InfoDengue e de R21–R23 a partir do SINAN (seção 2.5); levantamento de quanto precisaria mudar | Para corrigir, seria preciso **trocar R1 inteira** pela série de prováveis do SINAN e reconstruir o ano/SE. Isso equivale a refazer a extração (opção d), mas presa a um snapshot congelado e a só 3 municípios. | **Descartada.** Mesmo esforço de (d), com menos controle. |
| **(c)** Substituir por outra base pronta | Usar um dataset já tratado por terceiros | InfoDengue (API), Brazil Data Commons (API), Base dos Dados (catálogo), datasets publicados (Sci Data 2022, arXiv 2601.16994) — seção 3.1 | InfoDengue é bom, mas é a mesma fonte de R1 e não traz confirmados (`casconf` sempre nulo). Brazil Data Commons: **nenhuma variável de dengue**. Base dos Dados: exige login (BigQuery) e é o mesmo SINAN. Datasets publicados param em 2020–2021. | **Descartada como fonte principal.** O InfoDengue entra como complemento (clima e nowcasting). |
| **(d)** Extração própria das fontes oficiais | Baixar o SINAN do FTP do DATASUS, IBGE e, se preciso, o portal do Recife, com scripts próprios | Extração completa 2014–2026; mesmo recorte (SJC/2015) extraído com PySUS e microdatasus; conferência com TabNet; protótipo do conjunto final (seções 3, 4 e 6) | Três ferramentas deram contagens **idênticas**; o TabNet bate **100%** em 13 anos; a série de prováveis coincide com o `casprov` do InfoDengue (Pearson 0,9999); o pipeline roda de ponta a ponta | **Recomendada.** |

Detalhes da justificativa, riscos e esforço na seção 6.

---

## 1. Resumo executivo

**Recomendação: opção (d), extração própria a partir das fontes oficiais** (comparação das quatro
opções na seção 0). Moreira et al. fica só
como referência de validação cruzada. O pipeline já está pronto e testado neste repositório; o
esforço restante é **baixo a médio**.

Por quê, em cinco achados:

1. **Moreira et al. não acrescenta dado próprio.** Os quatro arquivos se reproduzem integralmente a
   partir das fontes públicas:
   - A série semanal (R1) da versão 2 é **idêntica, semana a semana**, à coluna `casos` da API do
     InfoDengue hoje (0 diferenças em 574 semanas × 3 municípios).
   - Os totais anuais (R21–R23) são contagens do SINAN público, por município de residência.
     Diferem dos dados atuais em no máximo poucos casos por ano, salvo exceções pontuais (seção 2.5).
2. **A série semanal de Moreira é de notificações (inclui descartados).** Isso não está documentado
   no Zenodo, e não é o que um modelo SIR deve reproduzir. Em São José dos Campos (SJC):
   - 2018: 6.022 notificados contra 192 casos prováveis (31×);
   - 2024: 163.681 contra 98.230.

   Para calibrar e validar o simulador, a série certa é a de **casos prováveis por semana de início
   de sintomas**. Ela está no microdado público do SINAN e coincide com a coluna `casprov` do
   InfoDengue (Pearson 0,9999 em SJC).
3. **A extração é reprodutível e as ferramentas concordam.** No recorte SJC/2015, extração própria do
   FTP, PySUS 2.11.6 e microdatasus 3.0.0 deram contagens **idênticas**: 1.623.172 registros no
   Brasil, 14.563 por residência e todas as tabelas de frequência. O TabNet/DATASUS bate **100%**
   com a extração própria nos 13 anos de SJC (127.544 casos prováveis).
4. **Abaixo do município, só há caso público em Recife.** O microdado público do SINAN não tem
   bairro, CEP nem endereço. Dos municípios avaliados, apenas **Recife** publica casos por bairro, no
   portal municipal de dados abertos, e isso é consistente com o SINAN (±5% em 2015–2024). Esse
   portal, porém, publica também logradouro, CEP e data de nascimento (risco de LGPD; ver 4.3).
5. **População e malha por setor censitário e por bairro existem para todos os candidatos** (IBGE,
   Censo 2022). Em SJC, os "bairros" do IBGE são "Setores Socioeconômicos", não bairros.

**Município sugerido: São José dos Campos, temporada 2015** (ou 2024 como segunda validação). É a
série mais limpa e coerente entre fontes e cumpre todos os requisitos obrigatórios. Se a validação
espacial por bairro virar objetivo do TCC, a alternativa é **Recife, temporada 2021**. Recife 2015 e
2016 devem ser evitados por causa da co-circulação de Zika e chikungunya (seção 5). Essa escolha é
sua; ver [`PERGUNTAS_EM_ABERTO.md`](PERGUNTAS_EM_ABERTO.md).

---

## 2. Auditoria de Moreira et al. (2025)

### 2.1 Identificação

| Item | Valor |
|---|---|
| Artigo | Quintão Moreira, L. F.; Yoneyama, T. *Data Science Approaches for Building Dengue Epidemiological Datasets*. 2025 12th ISCMI, Rio de Janeiro, 21–23/11/2025, pp. 498–503. DOI [10.1109/iscmi67495.2025.11358547](https://doi.org/10.1109/iscmi67495.2025.11358547) (metadados via Crossref; **texto completo não lido**, acesso pago no IEEE Xplore) |
| Zenodo v1 | DOI [10.5281/zenodo.17228633](https://zenodo.org/records/17228633), publicado em 2025-09-29, 2014–2024, `datasets.zip` (md5 `de0f0fe1…`) |
| Zenodo v2 | DOI [10.5281/zenodo.18377700](https://zenodo.org/records/18377700), publicado em 2026-01-26, **2014–2025** (2025 até a SE 50), `datasets.zip` (md5 `58fcdfac…`) |
| DOI-conceito | 10.5281/zenodo.17228632 (sempre aponta para a última versão) |
| Licença | CC BY 4.0 (as duas versões) |
| Autor no Zenodo | Lucas Ferreira Quintão Moreira (ITA) |
| Campo "versão" | vazio nas duas versões |

O checksum publicado foi conferido nas duas versões (`01_moreira_download.py`). **Usar a v2:** a
própria descrição da v1 admite que "integer-valued data were incorrectly stored as floating-point
values" e que houve problemas no R23 de Resende.

### 2.2 Esquema

Quatro relações por município (`datasets/<Cidade>/R*_<Cidade>.csv`):

| Relação | Colunas (v2) | Granularidade | Linhas por município (v2) |
|---|---|---|---|
| R1 | `epi_weeks`, `cases`, `avg_temp` (°C), `avg_humid` (%) | semanal × município | 624 (SE 2014-01 a 2025-50) |
| R21 | `year`, `cases_autoc`, `cases_clinical`, `cases_laboratory` | anual × município | 12 |
| R22 | `year`, `hospitalization` (1/0), `quantity` | anual × município | 24 |
| R23 | `year`, `status` (1 = recuperado, 0 = óbito), `quantity` | anual × município | 24 |

Granularidade espacial: **município** apenas (SJC, Ouro Preto, Resende).

Processo de normalização descrito pelos autores (só a descrição do Zenodo; o artigo não foi lido):
coleta do InfoDengue e do SINAN, "structured data principles and data handling operations". Não há
descrição de filtros, data de referência nem data de extração. **Não verificado** além disso.

### 2.3 Problemas de esquema e documentação

| # | Problema | Evidência |
|---|---|---|
| E1 | `epi_weeks` é um **índice contínuo 1…N sem ano**, embora a descrição da v2 diga "year + week". O ano/SE precisa ser reconstruído pelo calendário epidemiológico (2014 e 2020 têm 53 semanas). | 624 linhas = 574 semanas (2014–2024) + 50 (2025). Reconstrução validada: o pico de SJC cai na SE 2024-14 nas duas fontes. |
| E2 | A v1 grava contagens com **ponto como separador de milhar** (`13.983` = 13 983). Um leitor ingênuo lê 13,983. | 9 células em R21 de SJC; corrigido na v2. |
| E3 | Os nomes das colunas mudaram entre versões (`casos`/`tempmed`/`umidmed` → `cases`/`avg_temp`/`avg_humid`), assim como o nome de arquivos e pastas e o uso de aspas (Resende R23 v2 é todo entre aspas). | `02_moreira_audit.py` |
| E4 | O significado de `status=0` em R23 **mudou**: "Other" na v1, "Deceased" na v2. Os valores batem com `EVOLUCAO=2` (óbito por dengue) do SINAN e **excluem** óbito por outras causas e em investigação. | Tabela anual em `outputs/comparacao/anual_todas_fontes.csv` |
| E5 | **Definição de caso não documentada.** R1 é notificação (inclui descartados); R21 é contagem do SINAN de residentes por `TPAUTOCTO`/`CRITERIO`. Nada disso está no Zenodo. | Seção 2.5 |
| E6 | **Data de referência não documentada.** R1 usa a SE do InfoDengue (início de sintomas); R21–R23 usam o ano do arquivo do SINAN (≈ ano de notificação). | Seção 2.5 |
| E7 | R21 tem **ausências espúrias**: SJC e Resende não têm `cases_autoc` em 2021–2022, mas o SINAN tem 555 e 1.544 casos (SJC). `cases_clinical` vazio em vários anos quando o SINAN tem 0 (vazio ≠ zero). | Tabela anual |

### 2.4 Qualidade da série semanal (R1, v2)

| Verificação | SJC | Ouro Preto | Resende |
|---|---|---|---|
| Semanas faltantes (2014-01 a 2025-50) | 0 | 0 | 0 |
| SE duplicadas | 0 | 0 | 0 |
| Casos nulos / negativos / não inteiros | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| Semanas com 0 casos | 1 | 332 | 12 |
| Temperatura e umidade nulas | 13 semanas | 14 | 14 |
| Saltos ×3 entre semanas consecutivas (base ≥ 20) | 3 | 0 | 8 |
| Pico | SE 2024-14 (12.123) | SE 2024-09 (467) | SE 2024-09 (1.607) |

Achados pontuais:

- **Clima nulo nas mesmas semanas nos três municípios** (SE 2017-37 a 2017-45 e 2020-49 a 2020-52;
  mais 2016-16 em OP/Resende). Isso indica falha na fonte climática do InfoDengue, não em Moreira.
  As "linhas duplicadas" apontadas pela auditoria são coincidências: 0 casos com clima nulo.
- **Umidade relativa de 107,6%** em SJC na SE 2019-48 (fisicamente impossível).
- **SJC, SE 2022-51: 0 notificados**, cercada por 69 e 33. Na mesma semana o InfoDengue informa
  `casprov` = 9 e o SINAN tem 4 casos prováveis. Prováveis > notificados é logicamente impossível,
  então é falha de carga na fonte.
- **Ouro Preto: 44 semanas em que o SINAN (residência) supera os notificados do InfoDengue**. No ano,
  o SINAN fica 16% a 58% acima do `casprov`. A hipótese é que o InfoDengue atribua o município de
  forma diferente, por exemplo pelo de notificação — **não verificado**.
  Lista completa em `outputs/comparacao/semanas_provaveis_maior_que_notificados.csv`.
- **v1 × v2:** apenas 2 semanas diferem (SJC SE 2024-39 e 2024-44, ±1 caso). O clima é idêntico.

### 2.5 Validação cruzada (fonte independente)

**(a) R1 × API do InfoDengue** (`03_infodengue.py`, `07_comparacao.py`; consulta de 05/10/2026):

| Município | Semanas comparadas (2014–2024) | Semanas diferentes | MAE | Pearson |
|---|---|---|---|---|
| SJC | 574 | 0 | 0 | 1,0000 |
| Ouro Preto | 574 | 0 | 0 | 1,0000 |
| Resende | 574 | 0 | 0 | 1,0000 |

R1 é exatamente `casos` do InfoDengue. Em 2025, que tem 53 semanas epidemiológicas, o InfoDengue
soma 44.867 casos em SJC, contra 43.502 em Moreira (que vai só até a SE 50). Pela [documentação oficial da
API](https://api.mosqlimate.org/docs/datastore/GET/infodengue/), `casos` é o "Number of notified
cases per week (values are retrospectively updated every week)" e `casprov` é o "Probable number of
cases per week (cases − discarded cases)".

**(b) R1 × SINAN público por SE de início de sintomas** (diferença de *definição*, não de erro):

| Ano (SJC) | R1 = notificados | SINAN público (prováveis) | % |
|---|---|---|---|
| 2014 | 9.918 | 911 | 9% |
| 2015 | 22.184 | 14.563 | 66% |
| 2018 | 6.022 | 192 | 3% |
| 2023 | 13.129 | 1.051 | 8% |
| 2024 | 163.681 | 98.230 | 60% |
| 2014–2024 | 280.491 | 120.578 | 43% |

A maior diferença absoluta é na SE 2024-14 (3.748 casos). Nas semanas da temporada epidêmica de 2015
as séries quase se sobrepõem; fora dela os notificados são uma ordem de grandeza maiores (figura 1).

![Figura 1](figuras/fig1_sjc_notificados_vs_provaveis.png)

**(c) R21–R23 × SINAN público** (contagem por município de residência, por arquivo anual):

| Relação/campo | Filtro equivalente no SINAN | SJC 2015: Moreira | SINAN hoje |
|---|---|---|---|
| R21 `cases_autoc` | `TPAUTOCTO = 1` | 13.983 | 13.977 |
| R21 `cases_clinical` | `CRITERIO = 2` | 7.945 | 7.944 |
| R21 `cases_laboratory` | `CRITERIO = 1` | 6.554 | 6.544 |
| R22 `hospitalization=1` | `HOSPITALIZ = 1` | 49 | 49 |
| R23 `status=1` | `EVOLUCAO = 1` | 14.088 | 14.077 |
| R23 `status=0` | `EVOLUCAO = 2` | 10 | 10 |

Diferença máxima relativa em 2014–2024, considerando os cinco campos acima:

| Município | Diferença máxima |
|---|---|
| SJC | **1,3%** (autóctones de 2018: 24 casos) |
| Resende | 17% (2018, ano com poucos casos; 173 casos somando 2014–2024 em autóctones) |
| Ouro Preto | até 100% em contagens de 0–5 casos |

Diferenças absolutas maiores (provavelmente snapshots diferentes do SINAN; **não verificado**):

| Município/ano | Campo | Moreira | SINAN hoje |
|---|---|---|---|
| Resende 2015 | autóctones | 8.235 | 8.077 (−158) |
| Resende 2015 | laboratoriais | 1.030 | 977 |
| SJC 2025 | clínicos | 5.116 | 4.849 |
| SJC 2025 | hospitalizações | 300 | 246 |
| Ouro Preto 2017 | hospitalizações | 5 | 0 |

Tabela completa: `outputs/comparacao/anual_todas_fontes.csv`.

### 2.6 Veredito sobre Moreira et al.

Os dados **não estão errados**, mas estão **subdocumentados** e **não são a definição de caso adequada**
para calibrar um SIR. A série semanal é um espelho do InfoDengue (que pode ser consultado diretamente,
mais atualizado e com `casprov`), e os anuais são reproduzíveis do SINAN. Usar "como está" (opção a)
levaria o simulador a ajustar notificações, inflando a incidência entre 1,5× e 31× fora dos picos.

---

## 3. Levantamento de alternativas

### 3.1 Fontes de dados

**InfoDengue — API `alertcity`** ([doc](https://info.dengue.mat.br/services/api);
[dicionário](https://api.mosqlimate.org/docs/datastore/GET/infodengue/))
- Acesso: semanal × município (geocode IBGE de 7 dígitos), 2010 até a semana corrente, CSV ou JSON,
  **sem chave**. Testado: 873 semanas por município, 2010-01 a 2026-38.
- Variáveis: `casos` (notificados), `casos_est` com intervalo (nowcasting), `casprov` (prováveis),
  `casconf` (**sempre nulo** nos 4 municípios testados), `pop`, `tempmin/med/max`,
  `umidmin/med/max`, `Rt`, `nivel`.
- Clima e população vêm como **texto** e precisam de conversão.
- Valores são revisados retroativamente: guardar a data da consulta.
- A API Mosqlimate, do mesmo grupo, exige chave (`X-UID-Key`).
- Licença: **não verificada** (a documentação da API não declara).

**SINAN — microdados públicos (DATASUS)**
([FTP](ftp://ftp.datasus.gov.br/dissemin/publicos/SINAN/DADOS/);
[dicionário SINAN Online, rev. 21/10/2015](http://portalsinan.saude.gov.br/images/documentos/Agravos/Dengue/DIC_DADOS_ONLINE.pdf))
- Formato: um arquivo nacional por ano, `DENGBRaa.dbc`, com 121 colunas. Em `FINAIS` há 2000–2025;
  em `PRELIM`, 2026 (atualizado em 29/09/2026).
- Os arquivos FINAIS foram **republicados entre fev. e set. de 2026** (datas no FTP), ou seja, o
  "final" muda. Inventário em `outputs/sinan/ftp_inventario.csv`.
- **Espaço:** só `ID_MUNICIP` (notificação) e `ID_MN_RESI` (residência), código IBGE de **6 dígitos**.
  Não há bairro, logradouro, CEP nem coordenada (busca por nomes de coluna em 2000 e 2014; confirmado
  nos 121 campos dos arquivos 2014–2026). O dicionário oficial prevê campos de bairro (por exemplo,
  campo 61, "Bairro provável de infecção"), mas eles não constam do arquivo público.
- **Definição de caso:** em **nenhum ano de 2014 a 2026 há `CLASSI_FIN = 5` (descartado)** no arquivo
  público. As categorias presentes são 10/11/12 (confirmados), 8 (inconclusivo), vazio (em
  investigação) e um resíduo de `0`. O arquivo público já é o universo de **casos prováveis**, o que
  bate 100% com o TabNet (abaixo).
- **Data de referência:** há `DT_SIN_PRI`/`SEM_PRI` (início de sintomas) e `DT_NOTIFIC`/`SEM_NOT`.
  O arquivo anual traz algumas notificações de anos vizinhos (`NU_ANO`).
- **Defasagem:** em 05/10/2026, 2025 já está em FINAIS (arquivo de 21/07/2026) e 2026 em PRELIM. Em
  2026, 30.185 registros (6,5%) ainda estão sem classificação.
- **Duplicatas:** 213 registros idênticos em todas as 121 colunas nos 4 municípios, 2014–2026. O
  arquivo público não tem identificador, então não é possível decidir se são duplicatas.

**TabNet/DATASUS** ([formulário de Dengue, SP, 2014+](http://tabnet.datasus.gov.br/cgi/deftohtm.exe?sinannet/cnv/denguebsp.def))
- Incremento único: **"Casos Prováveis"**. Linhas e colunas por ano ou SE de sintomas ou notificação,
  município de residência ou notificação, classificação etc.
- Validação (`08_tabnet.py`): SJC por ano de notificação (2014–2026) e por SE de sintomas em 2015 e
  2024 coincide **exatamente** com a extração própria do FTP (diferença máxima 0).
- Serviço instável: várias conexões resetadas, resolvidas com novas tentativas. Não há API; a consulta
  é um formulário POST.

**Brazil Data Commons** ([site](https://brazildatacommons.com.br))
- Instância do Data Commons (Google), apoiada por Google e Kunumi. Lista IBGE, DataSUS e Ipeadata
  entre as fontes. API REST sem chave.
- Testado com o identificador correto do município (`wikidataId/Q191642` para SJC): **1.334
  variáveis e nenhuma de dengue**.
- População (`Count_Person`): série mista; o valor de 2022 (697.054) coincide com o Censo, mas a
  proveniência declarada é Wikidata.
- Temperatura (`Mean_Temperature`): **mensal** (`P1M`), da NOAA GSOD/GHCN, inadequada para série
  semanal.
- A instância padrão `datacommons.org` exige chave (relatório irmão `geo/RESULTADOS-geo.md`).

**Base dos Dados** ([dataset SINAN](https://basedosdados.org/dataset/f51134c2-5ab9-4bbc-882f-f1034603147a))
- A API do site lista a tabela `br_ms_sinan.microdados_dengue`, cobertura 2000–2026, aberta
  (`isClosed: false`), atualizada em 05/10/2026.
- Acesso via BigQuery, o que **exige conta Google/projeto GCP** (login). Não foi testado, por regra.
- Sendo derivada do mesmo FTP, não deve ter bairro (**não verificado**).

**Outros prontos encontrados (não auditados)**
- [Arboviral disease record data – Dengue and Chikungunya, Brazil, 2013–2020 (Sci Data 2022)](https://www.nature.com/articles/s41597-022-01312-7).
- [Dataset de internações por dengue 1999–2021 (arXiv 2601.16994)](https://arxiv.org/abs/2601.16994).
- Ambos são de nível municipal ou maior e não cobrem 2024–2025 (**não verificado** em detalhe).

**Casos abaixo do município — Portal de Dados Abertos do Recife**
([dataset](https://dados.recife.pe.gov.br/dataset/casos-de-dengue-zika-e-chikungunya), ODbL)
- CSV anual 2013–2025 com o layout do SINAN e **`NM_BAIRRO`/`ID_BAIRRO`**, incluindo descartados.
- Dois esquemas: 2013–2020 com nomes descritivos e 2021+ com nomes SINAN. Alguns anos gravam códigos
  como decimal (`10.0`).
- **Atenção LGPD:** os arquivos trazem também `NM_LOGRADO`, `NU_CEP`, `DT_NASC`, número da
  notificação, hospital e telefone do hospital; o de 2013 tem `co_geo_campo_1/2` ("Campo para
  Geo-Referenciamento"). O script `10_recife_bairros.py` lê **apenas** colunas de agregação, não
  grava o bruto em disco e publica só contagens bairro × semana.
- Consistência com o SINAN público (prováveis de residentes): razão de **0,95 a 1,05** em 2015–2024.
  Exceções: 2014 (0,32, arquivo do portal incompleto) e 2025 (1,17, com 252 registros sem
  classificação).
- 94 dos 95 bairros do IBGE pareados por nome (**99,5% das notificações**). "SITIO DOS PINTOS" (441
  notificações) não casa com o nome do IBGE ("Sítio dos Pintos/São Brás").
- O bairro "Recife" (centro antigo, cerca de 540 habitantes) tem incidência de cerca de 25 mil/100 mil
  em 2015, provável destino de endereços inespecíficos.
- Belo Horizonte, Fortaleza, São Paulo (capital), Porto Alegre e Curitiba: a busca CKAN não encontrou
  conjunto de casos por bairro (ou o portal não respondeu à API). **Não verificado** por outras vias.

**IBGE — Censo 2022**
([agregados por setor e bairro](https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios/);
[malhas](https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_de_setores_censitarios__divisoes_intramunicipais/censo_2022/))
- Arquivo "básico" de população e domicílios: por **setor** (468.099 setores, 15 MB) e por **bairro**
  (17.576 bairros), versão de 20/05/2026. Malhas GeoPackage/SHP por UF, EPSG:4674. Os códigos casam
  sem perda.
- Resultado por município (`09_ibge_censo2022.py`):

| Município | Setores | População (soma dos setores) | Bairros IBGE | População nos bairros |
|---|---|---|---|---|
| SJC | 1.554 | 697.054 | 37 polígonos ("Setor Socioeconômico NN") | 763.210 (polígonos repetidos; não usar) |
| Ouro Preto | 202 | 74.847 | 0 | — |
| Resende | 374 | 129.612 | 66 | 91.122 (cobertura parcial) |
| Recife | 2.836 | 1.488.924 | 95 | 1.489.461 |

- CNEFE 2022 ([FTP](https://ftp.ibge.gov.br/Cadastro_Nacional_de_Enderecos_para_Fins_Estatisticos/Censo_Demografico_2022/)):
  endereços com coordenadas e agregados por CEP. Existe, mas **não foi usado**, para não
  georreferenciar endereços (regra LGPD do projeto).

**INMET (viabilidade)** ([dados históricos](https://portal.inmet.gov.br/dadoshistoricos))
- ZIP anual com todas as estações automáticas, cerca de 100 MB por ano, **download direto sem login**
  (`2015.zip` e `2024.zip` responderam 200).
- Estações automáticas: Recife A301 (desde 2004) e Resende A609 (desde 2006). Não foi encontrada
  estação automática com nome São José dos Campos ou Ouro Preto na lista
  [`apitempo.inmet.gov.br/estacoes/T`](https://apitempo.inmet.gov.br/estacoes/T) (**não verificado**
  se há estação próxima).
- O BDMEP (`bdmep.inmet.gov.br`) não renderizou o conteúdo para leitura (**não verificado**).
- Para v3, a temperatura semanal do InfoDengue já resolve.

**OpenDataSUS / dados.gov.br:** citados como canal de distribuição do SINAN pela
[documentação do PySUS](https://pysus.readthedocs.io/en/latest/databases/data-sources.html). As
páginas não renderizaram e o caminho via `pysus.dadosgov` exige token. Conteúdo, formato e defasagem
**não verificados**. O catálogo do PySUS tem uma cópia "dadosgov" de `DENGBR15` com data 09/01/2026,
anterior à do FTP (26/05/2026).

### 3.2 Ferramentas de acesso

**PySUS 2.11.6** ([GitHub](https://github.com/AlertaDengue/PySUS), [PyPI](https://pypi.org/project/pysus/), GPL-3.0)
- Projeto muito ativo: 8 versões entre 31/08 e 02/10/2026, push em 05/10/2026.
- Lê de um espelho em object storage (formato Parquet) mantido pelo projeto, não diretamente do FTP.
- Problemas reais, reproduzidos em `05_sinan_pysus.py`:
  1. `pysus.ftp.sinan("DENG", ano)` retorna `Files[]` **vazio, sem erro**. O bug persiste desde a
     2.11.2 citada no relatório irmão `sinan/RESULTADOS-sinan.md`.
  2. `pysus.sinan("DENG", ano, origin=...)` também retorna vazio para qualquer origem e fonte.
  3. Só `pysus.sinan("DENG", ano)` funciona, e baixa **duas cópias** (origens FTP e DadosGov, com
     datas diferentes) para o **mesmo caminho local**, em paralelo. Qual sobra não é determinístico.
     No teste, o conteúdo coincidiu com o FTP (MD5 registrado no JSON de saída).
- Pontos fortes: todos os campos vêm como texto (sem perda), e a filtragem com DuckDB sobre o Parquet
  é rápida e econômica.

**microdatasus 3.0.0** ([GitHub](https://github.com/rfsaldanha/microdatasus), [CRAN](https://cran.r-project.org/package=microdatasus), MIT)
- Instalação: binário do CRAN no R 4.6.1, sem compilação.
- Último commit em 29/07/2026 e última *tag* no GitHub em v2.3.1 (2024); a 3.0.0 está no CRAN.
- Baixa direto do FTP do DATASUS.
- `fetch_datasus(..., information_system = "SINAN-DENGUE", vars = ...)` lê **o Brasil inteiro em
  memória** (sem filtro por município para o SINAN); levou 96 s para 2015.
- `process_sinan_dengue()` rotula `CLASSI_FIN`, `CRITERIO`, `TPAUTOCTO` e `EVOLUCAO`, mas deixa
  `HOSPITALIZ` em código e cria uma coluna `IMUNOH_N` que não estava na entrada.

**Extração própria** (`04_sinan_ftp.py`)
- Baixa `.dbc` do FTP oficial, descomprime com `pyreaddbc` e filtra registro a registro por offset de
  bytes, sem carregar o Brasil em memória.
- 2015 em 7 s; 2024 (6,56 mi de registros) em 25 s.
- O `.dbf` temporário de 2024 ocupa vários GB; a variável de ambiente `SINAN_TMP` aponta para outro
  disco.

---

## 4. Matrizes comparativas

### 4.1 Fontes

| Fonte | Tempo | Espaço | Período | Definição de caso | Licença | Acesso | Reprodutibilidade | Qualidade observada | Esforço de integração |
|---|---|---|---|---|---|---|---|---|---|
| Moreira et al. v2 | semanal (R1), anual (R2x) | município (3) | 2014–2025-SE50 | R1 = notificados (não documentado); R21 = SINAN por critério | CC BY 4.0 | download Zenodo | alta (DOI, md5), mas fonte congelada | sem lacunas; R1 = InfoDengue; ausências espúrias em R21; erros herdados (SE 2022-51, umidade 107,6%) | baixo, mas **definição inadequada** |
| InfoDengue API | semanal | município (todos) | 2010–hoje | `casos` notificados, `casprov` prováveis, `casos_est` nowcast | não verificada | API REST sem chave | média (valores revisados; guardar data) | sem lacunas nos 4; `casconf` sempre nulo; inconsistências pontuais com o SINAN | baixo |
| SINAN microdado (FTP) | diário → semanal (SE sintomas ou notificação) | município (6 dígitos) | 2000–2026 (prelim.) | prováveis (sem descartados) + classificação, critério, autoctonia | dado público (licença formal **não verificada**) | FTP `.dbc` nacional/ano | alta, mas arquivos "finais" republicados | 100% = TabNet; 213 linhas idênticas; 6,5% sem classificação em 2026 | baixo/médio (pipeline pronto) |
| TabNet | anual, mensal, SE | município | 2014–2026 (SP) | casos prováveis | idem | formulário web (POST) | média (sem API, instável) | igual ao FTP | médio (só checagem) |
| Brazil Data Commons | variável (clima mensal) | município | varia | **sem dengue** | não verificada | API REST sem chave | média | proveniência mista (Wikidata, NOAA) | não se aplica |
| Base dos Dados | — | município (presumido) | 2000–2026 | igual ao SINAN (presumido) | não verificada | BigQuery (login) | alta | **não testado** | médio (conta GCP) |
| Portal Recife | semanal (SE sintomas) | **bairro** | 2013–2025 | notificados, incluindo descartados | ODbL | CSV via CKAN | média (esquemas e tipos variam) | ±5% do SINAN; 99,5% dos bairros pareados; dados sensíveis publicados | médio |
| IBGE Censo 2022 | 2022 | setor e bairro | 2022 | população residente | dados públicos IBGE | FTP | alta | consistente com totais oficiais; bairros de SJC inadequados | baixo |
| INMET | horário | estação | 2000–2025 | — | não verificada | ZIP anual sem login | alta | não testado | médio (opcional) |

### 4.2 Ferramentas

| Ferramenta | Linguagem | Última atualização | Cobertura SINAN dengue | Facilidade de uso | Reprodutibilidade | Checagem SJC/2015 |
|---|---|---|---|---|---|---|
| PySUS 2.11.6 | Python | 02/10/2026 (release); push 05/10/2026 | 2000–2026 (espelho Parquet) | baixa: API documentada (`ftp.sinan`) e filtro por origem retornam vazio; só a chamada sem origem funciona | média: duas cópias no mesmo caminho, origem não determinística; espelho ≠ FTP direto | **idêntica** (1.623.172 BR; 14.563 residência; 15.143 notificação; todas as frequências) |
| microdatasus 3.0.0 | R | 29/07/2026 (commit); 3.0.0 no CRAN | 2000–2026 (FTP direto) | alta: uma chamada; rótulos prontos (com falhas pontuais) | alta (FTP oficial), mas carrega o Brasil inteiro | **idêntica** |
| Extração própria | Python | este repositório | 2014–2026 | média: script pronto | alta: FTP oficial, inventário e md5 em `data/raw/manifest.jsonl` | **idêntica** |

### 4.3 Nota sobre LGPD e ética

- O microdado público do SINAN é anonimizado; mesmo assim, o pipeline grava só agregados nas saídas
  versionadas.
- O portal do Recife publica quase-identificadores (endereço, CEP, data de nascimento). Se Recife for
  escolhido, convém registrar no TCC que só colunas de agregação foram lidas, e consultar a
  orientação sobre necessidade de submissão a comitê de ética (pergunta em aberto).

---

## 5. Escolha do município

### 5.0 Comparação inicial (4 municípios)

Origem dos candidatos:
- SJC, Ouro Preto e Resende vieram de Moreira et al., o ponto de partida da tarefa.
- Recife entrou por ser o único município encontrado, numa busca limitada (ver "Caminho
  percorrido"), que publica casos por bairro em dados abertos.

A triagem nacional da seção 5.1 depois testou os mesmos critérios em 319 municípios.

Critérios: completude da série, temporada epidêmica clara (aqui: incidência anual de prováveis
> 300/100 mil **e** pico semanal ≥ 20 casos), e população e malha abaixo do município.
Dados: `outputs/municipios/resumo.csv` e `temporadas.csv`.

| Critério | SJC (SP) | Ouro Preto (MG) | Resende (RJ) | Recife (PE) |
|---|---|---|---|---|
| População 2022 | 697.054 | 74.847 | 129.612 | 1.488.924 |
| Semanas faltando (2014–2025) | 0 | 0 | 0 | 0 |
| Temporadas epidêmicas (prováveis; incidência/100 mil) | 2015 (14.563; 2.089), **2024 (98.230; 14.092)**, 2025 (5.549; 796) | 2016 (243; 325), 2024 (3.712; 4.960) | 2014–2016, 2023, 2024 (8.686; 6.702) | 2015 (26.682; 1.792), 2016, 2019, 2021 (7.553; 507), 2025 (4.825; 324) |
| Concordância SINAN/InfoDengue (`casprov`) | Pearson 0,9999; razão anual mediana 0,84 | razão 1,34 (SINAN > InfoDengue) | razão 0,64; 2021–22 só 18–27% | razão 0,55 |
| População/malha abaixo do município | 1.554 setores | 202 setores | 374 setores; 66 bairros (cobertura parcial) | 2.836 setores; **95 bairros** |
| Casos abaixo do município | não | não | não | **sim (bairro)** |
| Estação INMET automática | não encontrada | não encontrada | A609 | A301 |
| Riscos específicos | 2024 tem 98,7% de confirmação clínico-epidemiológica | séries muito pequenas (332 semanas com 0) | SINAN incompleto em vários anos | Zika e chikungunya em 2015–2016 ([RSBMT](https://doaj.org/article/a577568c01ab4a5289239871d30e44d7): 86% dos suspeitos em hospital em jan.–abr./2015 compatíveis com Zika); dados sensíveis no portal |

### 5.1 Triagem nacional (municípios com ≥ 100 mil habitantes)

Scripts `14`–`17`. Universo: os **319 municípios** com população ≥ 100 mil no Censo 2022.

Fontes, as mesmas para todos:
- SINAN público 2014–2025: casos prováveis por residência e por SE de sintomas, contados direto dos
  arquivos nacionais (total conferido: 18.440.513 registros; SJC e Recife batem com as extrações
  anteriores);
- InfoDengue (`casprov`);
- IBGE Censo 2022.

**Critérios, fixados antes de ver os resultados** (código em `scripts/16_triagem.py`):

| Critério | Regra | Tipo | Aprovados |
|---|---|---|---|
| C1 Completude | SINAN com registros nos 12 anos e InfoDengue com as 627 semanas | eliminatório | 295 |
| C2 Temporada epidêmica clara | ≥ 1 ano com incidência > 300/100 mil e pico semanal ≥ 20 | eliminatório | 283 |
| C1 e C2 | — | — | 266 |
| C3 Concordância | nenhum ano (com `casprov` ≥ 100) em que SINAN/`casprov` < 0,5 | alerta | 219 dos 266 |
| C4 Divisão intramunicipal com população | bairros ou subdistritos do IBGE cobrindo ≥ 95% da população | desejável | 165 dos 219 |
| C5 Casos abaixo do município em dados abertos | verificação manual (abaixo) | desejável | — |

**Resultado.** **165 municípios passam em C1–C4**, entre eles SJC e Brasília. Recife e Resende ficam
com alerta em C3. Na lista completa (`outputs/triagem/triagem.csv`), as posições são: Goiânia 1,
Brasília 8, SJC 106, Rio de Janeiro 110, Resende 236, Recife 237. Também ficam com alerta em C3
Belo Horizonte (razão mínima 0,34) e Campinas (0,44); Belém e Manaus não têm temporada que passe em
C2.

**Sobre a ordenação (limitação reconhecida).** Ordenei os aprovados por C3, C4, número de temporadas
epidêmicas e Pearson. O número de temporadas **premia municípios endêmicos**, não "temporada clara",
e o requisito do TCC é ter *uma* temporada clara (sim ou não). Por isso **a posição dentro dos 165
não mede qualidade**: SJC aparece em 106º só porque teve 3 anos epidêmicos, e não 10. O resultado
útil da triagem é o conjunto que passa nos critérios, mais o C5 abaixo.

**C5: casos abaixo do município** (aprovados em C1–C4 com ≥ 400 mil habitantes, mais Recife como
referência; `outputs/triagem/c5_portais.csv`). O método foi o mesmo que encontrou Recife (API CKAN
dos portais), completado por busca na web e pelos TabNet municipais:

| Nível encontrado | Municípios |
|---|---|
| Série **semanal por bairro**, CSV aberto | **Recife** (com alerta em C3; dados sensíveis no arquivo) |
| **Bairro × mês**, consultável (TabNet municipal) | **Rio de Janeiro** ([TabNet SMS-Rio](http://tabnet.rio.rj.gov.br/tabnet/index_sinan.php); testado: 2024 = 101.318 casos em 211 linhas AP/RA/bairro, 92% do SINAN no ano; se exclui descartados, **não verificado**) |
| Acumulados por unidade em **boletins PDF** | Brasília (por RA), São Paulo (por distrito administrativo), Goiânia (bairros), Fortaleza (bairros) |
| Portal CKAN sem conjunto de dengue | São Paulo, Fortaleza, Porto Alegre |
| Não encontrado (portal inexistente, fora do ar ou não-CKAN) | demais; **não significa ausência de dado**, a busca foi limitada |

### 5.2 Recomendação

Dos 165 municípios que passam em C1–C4, nenhum se destaca por qualidade da série. A escolha passa a
depender de fatores secundários, aplicados igualmente a todos:
- casos abaixo do município (C5);
- tamanho da população, que é o número de agentes a simular — **não foi critério da triagem**, mas
  pesa no custo computacional;
- continuidade com Moreira et al.

- **Primária: São José dos Campos**, temporada **2015** (SE 2015-01 a 2015-52; pico na SE 2015-14 com
  1.340 prováveis; 45% confirmados em laboratório).
  - Cumpre todos os requisitos obrigatórios, com a série mais consistente entre fontes.
  - Para o canal endêmico de 2015 faltam anos anteriores: a extração atual começa em 2014. É preciso
    estendê-la a 2008–2014 com `python 04_sinan_ftp.py 2008 … 2013`; os arquivos existem no FTP.
    **Não testado** para anos anteriores a 2014, cujo esquema pode diferir (ficha de dengue anterior
    a 2014, com códigos de classificação 1–4).
    Para 2024 já há 10 temporadas anteriores (2014–2023).
  - Tem população por setor censitário para posicionar agentes (v2).
  - Mantém continuidade com Moreira et al. (mesmo município, já conhecido pela banca).
  - 2024 serve como segunda validação, fora da amostra e de magnitude muito maior.
  - Passa em C1–C4, com população moderada (697 mil agentes).
  - Não tem casos abaixo do município em dados abertos.
- **Alternativas se a validação espacial virar objetivo:**
  - **Recife, temporada 2021** (7.553 prováveis; pico de 619 na SE 2021-22).
    - É a única com série **semanal** por bairro.
    - Evita 2015–2016 (Zika e chikungunya).
    - Tem alerta em C3: o InfoDengue mostra mais casos que o SINAN; o portal municipal, porém, bate
      com o SINAN.
    - Exige o cuidado de LGPD acima.
  - **Rio de Janeiro**: passa em C1–C4 e tem bairro × **mês** consultável. Contra: resolução mensal
    (a validação da v3 é semanal) e 6,2 milhões de habitantes.
- **Brasília**: avaliada a pedido, com os mesmos critérios, em documento separado:
  [`BRASILIA.md`](BRASILIA.md).
- Ouro Preto (séries pequenas, sem bairros IBGE) e Resende (SINAN incompleto em 2017–2022) não são
  recomendados.

![Figura 2](figuras/fig2_recife_incidencia_bairro_2015.png)

*Figura 2: ilustra a granularidade disponível em Recife (2015 escolhido só por volume; ver o risco de
Zika acima). Escala limitada no percentil 95 por causa do outlier do bairro "Recife".*

---

## 6. Recomendação, riscos e esforço

**Opção (d): extração própria das fontes oficiais**, com o pipeline deste repositório:

| Uso no TCC | Fonte | Detalhe |
|---|---|---|
| Casos prováveis e confirmados | SINAN (FTP do DATASUS) | SE de início de sintomas, por residência |
| Nowcasting e clima opcionais | InfoDengue API | `casos_est`, `tempmed` |
| População e malha por setor | IBGE Censo 2022 | — |
| Casos por bairro (se escolher Recife) | Portal do Recife | agregação protegida |
| Checagem e citação | Moreira et al. v2 | ver tabela de reprodução na 2.5 |
| Checagem independente | TabNet | — |

Por que não (a), (b) ou (c):
- **(a)** usa a definição errada de caso e não tem documentação.
- **(b)** daria o mesmo trabalho que (d), porque as correções equivalem a refazer a extração (R1
  precisaria ser trocado por prováveis do SINAN). Ficaria ainda presa a um snapshot congelado.
- **(c)** não há base pronta melhor: Base dos Dados exige login e é o mesmo SINAN; Brazil Data
  Commons não tem dengue.

**Riscos**
1. Os arquivos "FINAIS" do SINAN são republicados; a série muda pouco entre versões (Moreira × hoje:
   até 1,3% nos anuais de SJC em 2014–2024, mais em anos recentes ou de poucos casos). Mitigação:
   congelar o snapshot (md5 em `data/raw/manifest.jsonl`) e citar a data.
2. Quebra de API e ferramentas: o bug do PySUS é contornado pela extração direta, e o FTP do DATASUS
   já mudou de formato no passado.
3. O TabNet é instável; usá-lo só para checagem.
4. Em 2024, SJC tem 98,7% dos casos confirmados por critério clínico-epidemiológico; validar contra
   prováveis, não contra confirmados por laboratório.
5. Casos por residência não indicam onde ocorreu a infecção (`TPAUTOCTO` ajuda no nível municipal).
6. Disco: o `.dbf` de 2024 descompactado ocupa vários GB (variável `SINAN_TMP`).
7. Recife: risco de LGPD e de co-circulação de arbovírus.

**Esforço estimado da opção (d):** baixo a médio, cerca de 2 a 4 dias.
- **Já feito:** extração SINAN 2014–2026, InfoDengue, IBGE, Recife e protótipo do conjunto final
  ([`outputs/final/`](../outputs/final), [`DICIONARIO_DADOS.md`](DICIONARIO_DADOS.md)).
- **Falta:** fixar a temporada e o snapshot; escrever o leitor Java/JADE do CSV; definir a regra de
  distribuição de casos iniciais por setor (v3); calcular o canal endêmico.

---

## 7. Divergências em relação aos relatórios exploratórios anteriores

Os relatórios irmãos [`geo/`, `infodengue/`, `sinan/` em `POC-dados/`] continham pontos que esta
investigação corrige:
- **"SINAN 909 × InfoDengue 9.918 em SJC/2014":** a diferença não é falha; são definições diferentes
  (prováveis × notificados com descartados). Com o arquivo atual são 911 por residência e 909 por
  ano de notificação, iguais ao TabNet.
- **`CLASSI_FIN = 8`:** é "Inconclusivo" (rótulo do TabNet e do microdatasus).
- **Brazil Data Commons "sem dados municipais":** há dados municipais com o identificador
  `wikidataId/...`, mas não há dengue.
- **Bug do PySUS:** persiste na 2.11.6, e há um segundo problema (download duplicado não
  determinístico).

---

## 8. Como reproduzir

Ver [`README.md`](../README.md). Ordem dos scripts: `01` → `13` (o `06` está em R). Todos gravam em
`data/` (fora do git) e `outputs/`.
