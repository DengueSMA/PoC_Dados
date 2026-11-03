"""Gera RESPOSTAS.md a partir dos CSVs (tabelas) e do texto abaixo. Nao sobrescreve RESPOSTAS.md de terceiros."""
import sys;sys.path.insert(0,r"D:\poc-dados-data\revalidacao\cego")
from b_comum import *
pd.set_option('display.width',250)
def md(df,ind=False,dec=None):
    x=df.reset_index() if ind else df.copy()
    if dec is not None:
        for c in x.select_dtypes('float').columns:x[c]=x[c].map(lambda v:'' if pd.isna(v) else f"{v:.{dec}f}")
    x=x.astype(object).where(x.notna(),'')
    def f(v):
        if isinstance(v,float) and float(v).is_integer():return str(int(v))
        return str(v)
    L=['| '+' | '.join(map(str,x.columns))+' |','|'+'---|'*len(x.columns)]
    for r in x.itertuples(index=False):L.append('| '+' | '.join(f(v).replace('|','/') for v in r)+' |')
    return "\n".join(L)
R=lambda n:pd.read_csv(os.path.join(OUT,n))
A=sinan_agg().copy();A['SE']=A.SEM_PRI.astype(int)
df_extra={}
for nm,lo,hi in [('202419-202423',202419,202423),('202401-202410',202401,202410),('202411-202418',202411,202418),('202401-202423',202401,202423),('202341-202423',202341,202423),('202341-202440',202341,202440),('2014',201401,201453)]:
    df_extra[nm]=int(A[A.ID_MN_RESI.str.startswith('5399')&A.SE.between(lo,hi)].n.sum())
br={k:int(A[(A.ID_MN_RESI=='530010')&A.SE.between(*v)].n.sum()) for k,v in {'202401-202423':(202401,202423),'202341-202423':(202341,202423),'202341-202440':(202341,202440),'2014':(201401,201453)}.items()}
meta=R('sinan_meta.csv');cl=R('sinan_classi_fin_por_arquivo.csv').rename(columns={'Unnamed: 1':'(vazio)'})
cl.columns=[('(vazio)' if str(c).strip()=='' or str(c).startswith('Unnamed') else c) for c in cl.columns]
datas=R('sinan_sem_pri_vs_dt_sin_pri.csv')
t1=R('q1_tabela_todas_semanas.csv');t2=R('q1_tabela_semanas_divergentes.csv');s24=R('q1_por_SE_2023_2024_todas.csv')
s24=s24[s24.SE>=202350]
vir=R('q1_viradas_por_municipio.csv')
q2=R('q2_totais.csv').drop(columns=['geocode']);q3=R('q3_periodos.csv');q4=R('q4_flags.csv');ov=R('q4_sobreposicoes.csv')
q6=R('q6_municipios_janelas.csv');q7=R('q7_goiania_2014_2016.csv');q8=R('q8_uf.csv');esw=R('q8_ES_por_SE.csv');esa=R('q8_ES_anual.csv')
err=R('q9_erro_por_estacao_ano.csv');vi=R('q9_vies_sprint_menos_api_por_ano.csv');vin=R('q9_vies_contra_inmet_por_ano.csv');reg=R('q9_regimes_contra_inmet.csv');dup=R('q9_semanas_duplicadas_climate.csv')
inv=R('q9_inventario_estacoes_arquivos.csv');arq=R('q9_arquivos_lidos.csv')
p10=R('q10_contra_inmet.csv');r10=R('q10_relacao_colunas.csv');snap=R('q1_snapshot_vs_arquivo_anterior.csv')
col=['SE','n','pct_casos','pct_casprov','pct_nenhuma','sprint','casos','casprov','sprint_sobre_casprov']
ptab=inv.pivot_table(index=['codigo','estacao','uf'],columns='ano',values='bytes',aggfunc='count',fill_value=0).reset_index()
q8p={j:q8[q8.janela==j].drop(columns='janela') for j in q8.janela.unique()}
Q8=q8p['202419_202423'].rename(columns={'sprint':'sprint_19_23','sinan_provaveis':'sinan_19_23','razao_sprint_sobre_sinan':'razao_19_23'})[['uf','sprint_19_23','sinan_19_23','razao_19_23']]
Q8=Q8.merge(q8p['202401_202410'].rename(columns={'sprint':'sprint_01_10','sinan_provaveis':'sinan_01_10','razao_sprint_sobre_sinan':'razao_01_10'})[['uf','sprint_01_10','sinan_01_10','razao_01_10']],on='uf').merge(q8p['202411_202418'].rename(columns={'sprint':'sprint_11_18','sinan_provaveis':'sinan_11_18','razao_sprint_sobre_sinan':'razao_11_18'})[['uf','sprint_11_18','sinan_11_18','razao_11_18']],on='uf')
Q8['uf']=Q8.uf.map(lambda u:'**ES**' if u=='ES' else u)
for c in ['razao_19_23','razao_01_10','razao_11_18']:Q8[c]=Q8[c].map(lambda v:f"{v:.3f}")
q5=q6[q6.municipio=='Goiânia'];q6b=q6[q6.municipio!='Goiânia']
cols6=['municipio','janela','sprint','api_casprov','api_casos','sinan_provaveis','sinan_sem_classif','sprint_sobre_sinan','casprov_sobre_sinan','casos_sobre_sinan']
e_all=err[err.ano=='todos'][['codigo','municipio','tipo','sprint_n','sprint_MAE','sprint_vies','sprint_r','api_n','api_MAE','api_vies','api_r','comum_n','comum_sprint_MAE','comum_sprint_vies','comum_sprint_r','comum_api_MAE','comum_api_vies','comum_api_r']]
e_y=err[err.ano!='todos'][['codigo','municipio','ano','sprint_n','sprint_MAE','sprint_vies','sprint_r','api_n','api_MAE','api_vies','api_r']]
vs=vin.pivot_table(index='ano',columns=['mun'],values='e_sprint').round(2);va=vin.pivot_table(index='ano',columns=['mun'],values='e_api').round(2)

T=f"""# Respostas: recálculo a partir dos dados brutos

Gerado por `s_relatorio.py`. As tabelas são lidas dos CSVs da mesma pasta. Data de execução: 2026-11-02.

## Notas gerais de execução

**Colisão na pasta de trabalho.** Enquanto eu trabalhava, outro processo usou `D:\\poc-dados-data\\tmp\\cego\\` e `D:\\poc-dados-data\\revalidacao\\cego\\`: apareceram ali `dengue.parquet`, `comum.py`, `t1.py` e `__pycache__`, que não escrevi. Na minha primeira extração, `DENGBR15` e `DENGBR16` vieram com bytes de flag e `ID_AGRAVO` sem sentido (por exemplo, flag `"0"`–`"9"`, 28.546 registros em `DENGBR15`), e um arquivo de saída sumiu. Descartei essa rodada inteira e repeti tudo em `D:\\poc-dados-data\\tmp\\cego\\excl_b\\`, onde nenhum registro apresentou o problema (flag 32 em todos, em todos os arquivos). Portanto, a corrupção veio da concorrência de escrita, não dos DBC. Nenhum número abaixo vem da primeira rodada. Abri `t1.py` uma vez para diagnosticar a colisão; ele só contém código, sem resultados. Não li `comum.py` nem `dengue.parquet`, nem usei nada deles.

**Erro meu corrigido.** A primeira versão de `s_q9b_inmet.py` trocou as colunas de temperatura e precipitação, por causa da ordem de `usecols`. O erro ficou visível num MAE de ~22 °C e foi corrigido antes de qualquer tabela abaixo.

**Fontes da API.** Snapshot de 2026-11-02 para os 6 municípios (Goiânia, Brasília, SJC, Ouro Preto, Recife, Resende) e `infodengue_grandes` para os outros 314, somando 320 municípios. São 320, e não 319, porque Ouro Preto não está em `infodengue_grandes` (3146107). Os arquivos nominais de 2026-10-05 não foram usados nas tabelas, pois os 4 municípios têm snapshot. Não há duplicatas de `SE` em nenhum arquivo. `data_iniSE` coincide com `date` do sprint em todas as 174.400 linhas comparadas. Até SE 202423, snapshot e arquivo anterior são idênticos nos 6 municípios:

{md(snap)}

**SINAN.** Foram usados os 13 arquivos `DENGBR14`…`DENGBR26`.

- **Registros apagados:** 0 em todos os arquivos. O número de registros no cabeçalho é igual ao físico.
- **`CLASSI_FIN = 5`:** não existe em nenhum arquivo (contagem 0). Os valores são vazio, `0`, `8`, `10`, `11`, `12`. Portanto, "prováveis" (`CLASSI_FIN` ≠ 5) é, nestes arquivos, o conjunto de todos os registros. Contagens por arquivo:

{md(cl)}

- **Ano da SE:** cada arquivo contém somente registros com os 4 primeiros dígitos de `SEM_PRI` iguais ao seu ano (`sinan_anoSE_por_arquivo.csv`). Nenhuma semana aparece em arquivo de outro ano.
- **`SEM_PRI` × `DT_SIN_PRI`:** conferi com um calendário epidemiológico próprio (primeira semana contém ≥ 4 dias de janeiro). `DENGBR20` tem 27.283 registros (2,8%) com `SEM_PRI` uma semana **antes** da semana da data, e `DENGBR19` tem 750 (por exemplo, `SEM_PRI` 201952 para data em 202001). Nos demais, são poucas dezenas ou menos. Nenhuma pergunta usa 2020; as outras usam `SEM_PRI`, como pedido.

{md(datas)}

- **`ID_AGRAVO` vazio:** 11.218 registros de `DENGBR22`, 11.175 deles com residência no ES (código 32). Foram mantidos, pois os demais campos estão íntegros.
- **`ID_MN_RESI` fora do sprint:** códigos `5399xx` não entram em 530010; veja Q6 e Q8.

---

## Q1. Sprint × API (`casos`, `casprov`)

**Método:** junção interna de `dengue.csv.gz` com a API por (`geocode`, `epiweek`=`SE`), de 201401 a 202423 (a API começa em 201401). Igualdade exata de inteiros. Script: `s_q1.py`, `s_q1b.py`.

**Todas as semanas:**

{md(t1)}

**Só semanas com `casos` ≠ `casprov` na API:**

{md(t2)}

**Há mudança no tempo? Sim, duas.**

1. **Entre SE 201952 e 202001.** Até 201952, o sprint é igual a `casos` em todas as 100.160 semanas comparadas (0 exceções nos 320 municípios). De 202001 a 202401, é igual a `casprov` em todas as 67.200 semanas (0 exceções). A mudança é simultânea: nenhum município tem semana "só `casprov`" antes de 202001 (`n_so_casprov_ate_2019` = 0 nos 320), e nenhum tem semana "só `casos`" de 202001 a 202401. A variação aparente de `prim_so_casprov` entre municípios (202001 em 231; até 202113 no extremo) só reflete a primeira semana em que as duas colunas diferem naquele município.
2. **A partir de SE 202402.** O sprint deixa de coincidir com `casprov`. Em 202401, o acordo é de 100%; em 202402, de 57,8%; em 202423, de 5,0%. Mas o sprint também não vira `casos`: 73,5% das semanas de 2024 não são iguais a nenhuma das duas. Em totais, sprint/`casprov` fica em 1,01–1,02 até 202405, cai para 0,80 em 202418 e para 0,21 em 202423.

{md(s24[col])}

**Variação entre municípios na segunda mudança:** a primeira SE com sprint ≠ `casprov` é 202402 em 135 municípios, 202403 em 45, 202404 em 26, 202405 em 29, e se espalha até 202423 (3 municípios) (`q1_viradas_por_municipio.csv`). Nos 6 municípios: 202402, exceto Ouro Preto (202404). Em 2024, a mediana por município de igualdade com `casprov` é 17,4% (máx. 95,7%); a razão sprint/`casprov` varia de 0,07 a 6,36 (mediana 0,96). Há 30 casos isolados de 2024 em que o sprint é igual só a `casos` (lista em `s_q1b.py`). Isso é consistente com o sprint ser uma extração anterior de `casprov`, que depois foi revisada, mas os dados não permitem provar essa causa.

**Limites:** só 320 dos 5.561 municípios do sprint estão na API local. A API reflete a data do download (outubro/novembro de 2026). Antes de 2014, não há comparação.

---

## Q2. Totais sprint × SINAN

**Filtro:** primeiros 4 dígitos de `epiweek`/`SEM_PRI` = ano; `CLASSI_FIN` ≠ 5; `ID_MN_RESI` = 6 dígitos. Script: `s_q2_q8.py`.

{md(q2,dec=3)}

Contexto de 2014 a 2024 nos 6 municípios: `q2_contexto_6municipios_anual.csv`. Nos quatro casos, sprint = API `casos`, coerente com a Q1 (anos anteriores a 2020).

O dicionário define `casos` como "Number of cases per week, classified as probable dengue cases" e "Probable cases = Suspected cases - discarded cases". Nestes anos, porém, o sprint excede muito os prováveis do SINAN: **31,4 vezes em SJC 2018** e 11,5 vezes em SJC 2016. Em Brasília 2014, o total usa só `ID_MN_RESI` = 530010 ({br['2014']}); os códigos `5399xx` somam {df_extra['2014']} registros no país nesse ano e não mudam o quadro.

---

## Q3. Períodos

{md(q3)}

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

{md(q4)}

**Sobreposições:**

{md(ov)}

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

{md(q5[cols6],dec=4)}

A janela (c), pedida na Q6, está na mesma tabela; o sprint não tem dados nela. Na janela (a), o sprint fica **abaixo** do SINAN (0,955) e `casprov` e `casos` da API ficam acima (1,248 e 1,382).

## Q6. Brasília, SJC, Ouro Preto, Recife

{md(q6b[cols6],dec=4)}

`sinan_sem_classif` é a parte de `sinan_provaveis` com `CLASSI_FIN` vazio (já incluída). A janela (c) fica sem sprint porque `dengue.csv.gz` termina em 202423.

**Brasília e códigos `5399xx`:** a tabela usa só `ID_MN_RESI` = 530010. Há registros com códigos `5399xx`, que não estão em nenhum `geocode` do sprint: {df_extra['202401-202423']} na janela (a), {df_extra['202341-202423']} na (b), {df_extra['202341-202440']} na (c). Somá-los elevaria o SINAN de Brasília de {br['202401-202423']} para {br['202401-202423']+df_extra['202401-202423']} na janela (a). Não confirmei se esses códigos são de fato do DF; o prefixo 53 é só um indício.

**Recife** é o caso mais distante: sprint 4,0 vezes e `casprov` 2,3 vezes o SINAN na janela (a).

---

## Q7. Goiânia 2014–2016

{md(q7)}

Os registros de 2014 estão **somente em `DENGBR14`** (18.623 em Goiânia; 543.918 no país, sem registro de 2014 em outro arquivo). Em 2014, `casprov` da API é 1,53 vez o SINAN (28.425 × 18.623), e a distância é bem menor em 2015 (1,07) e 2016 (1,05). O sprint nesses anos é igual a `casos` da API.

---

## Q8. Por UF

**Mapeamento:** `geocode`//10 → `uf` a partir do sprint (único para os 5.561). Registros do SINAN fora do mapeamento (excluídos da tabela): 646 em 202419–23, 8.808 em 202401–10 e 5.127 em 202411–18, a maior parte com códigos `5399xx` ({df_extra['202419-202423']}, {df_extra['202401-202410']} e {df_extra['202411-202418']}, respectivamente). Script: `s_q2_q8.py`; tabela completa com diferenças em `q8_uf.csv`.

{md(Q8)}

**Espírito Santo.** O sprint tem **0 casos nos 78 municípios** em 202419–202423, contra 13.653 prováveis no SINAN. A razão também cai nas janelas anteriores: 0,713 (01–10) e 0,375 (11–18). O sprint fica zerado no ES de 202416 a 202423 (8 semanas): a última semana com caso é 202415 (25 municípios, 82 casos), e em 202401 só há 29 casos (10 municípios).

Comparação por SE em 2024:

{md(esw.rename(columns={esw.columns[0]:'SE'}))}

Nos 9 municípios do ES disponíveis na API, em 202419–23: sprint 0, `casprov` 11.176, `casos` 15.216, SINAN 9.721. Portanto, o zero é do sprint, não da fonte de origem atual. O mesmo acontece em outros anos: **2021 tem 0 casos no sprint (SINAN: 8.737) e 2022 tem 481 (SINAN: 11.241)**.

{md(esa.rename(columns={esa.columns[0]:'ano'}))}

**Brasil em 202419–23:** razão de 0,705 (722.361 × 1.025.284), o que combina com a queda vista no fim da série na Q1. Ressalva: AL e AP também têm 1 e 2 SEs zeradas em 2024, respectivamente.

---

## Q9. Temperatura

### Estações encontradas

{md(ptab)}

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

{md(dup,dec=3)}

`rd0_max` e `rd1_max` são o máximo de `rainy_days` em cada ocorrência, e somam 7 em todas as semanas. Isso indica que cada linha agrega só os dias daquele ano civil (por exemplo, 1 + 6 dias em 2023-12-31). As colunas de precipitação também diferem entre as duas linhas. **Excluí essas 11 semanas** de todas as comparações abaixo, sem tentar recombinar as linhas.

### Erro contra o INMET, período inteiro

`comum_*` usa só as semanas com sprint e API presentes, para comparar as duas fontes no mesmo conjunto.

{md(e_all,dec=3)}

### Erro contra o INMET, por estação e ano

{md(e_y,dec=3)}

### Viés médio de `temp_med` do sprint menos `tempmed` da API (°C)

{md(vi,dec=3)}

Contagem de semanas em `q9_vies_sprint_menos_api_n.csv`.

### Há mudança de nível? Sim, em `tempmed` da API, não no sprint

Viés contra o INMET por ano, **sprint**:

{md(vs,ind=True)}

Viés contra o INMET por ano, **API**:

{md(va,ind=True)}

Por regime:

{md(reg,dec=3)}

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

{md(r10.T.reset_index().rename(columns={'index':'medida',0:'unicas',1:'duplicadas'}),dec=None)}

**Contra o INMET** (soma das horas válidas na semana local; exigi ≥ 120 horas de precipitação; sem preenchimento de faltas; excluídas as 11 semanas duplicadas):

{md(p10,dec=3)}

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
- Temporários: os parquets intermediários ficaram em `D:\\poc-dados-data\\tmp\\cego\\excl_b\\` (sem `.dbf`), e os scripts dependem deles ou os recriam.
"""
a=api_todos()
dest=os.path.join(OUT,'RESPOSTAS.md')
if os.path.exists(dest) and '# Respostas: recálculo a partir dos dados brutos' not in open(dest,encoding='utf-8').read(200):
    dest=os.path.join(OUT,'RESPOSTAS_excl_b.md');print('RESPOSTAS.md de terceiros existe; gravando em',dest)
open(dest,'w',encoding='utf-8').write(T);print(dest,len(T))
print({k:v for k,v in df_extra.items()},br)
print(r10.T.head(3))
