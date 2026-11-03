"""Checagens complementares usadas em RESPOSTAS.md."""
import sys;sys.path.insert(0,r"D:\poc-dados-data\revalidacao\cego")
from b_comum import *
pd.set_option('display.width',250,'display.max_columns',60,'display.max_rows',500)
d=sprint_dengue();c=sprint_clima();a=api_todos();A=sinan_agg().copy();A['SE']=A.SEM_PRI.astype(int)
# 1. rainy_days>7
e=c[c.rainy_days>7];T=e.groupby(['epiweek','date','rainy_days']).size().rename('linhas').reset_index();print(T.to_string());T.to_csv(OUT+r"\q10_rainy_days_acima_de_7.csv",index=False)
# 2. primeira e ultima SE de climate
for s in (c.epiweek.min(),c.epiweek.max()):
    v=c[c.epiweek==s];print(s,v.date.iloc[0].date(),'mun',v.geocode.nunique(),'rainy max',v.rainy_days.max(),'temp NaN',v.temp_med.isna().sum())
# 3. serie semanal da diferenca, 6 municipios
cu=c[~c.duplicated(['geocode','date'],keep=False)][['geocode','date','temp_med']]
ap=a[a.geocode.isin(NOMES)][['geocode','SE','data_iniSE','tempmed']].copy();ap['date']=pd.to_datetime(ap.data_iniSE)
D=cu.merge(ap,on=['geocode','date']);D['dif']=D.temp_med-D.tempmed;D['nome']=D.geocode.map(NOMES)
D.pivot_table(index='SE',columns='nome',values='dif').round(3).to_csv(OUT+r"\q9_dif_sprint_menos_api_semanal_6mun.csv")
# 4. ES: sprint, SINAN, API por municipio na janela e anual
uf=d[['geocode','uf']].drop_duplicates();es=uf[uf.uf=='ES'].geocode;es6=set((es//10).astype(str))
print('municipios ES na API',sorted(set(es)&set(a.geocode)))
w=a[a.geocode.isin(es)&a.SE.between(202419,202423)];print('API ES 19-23: casprov',w.casprov.sum(),'casos',w.casos.sum(),'mun',w.geocode.nunique())
sp=d[d.geocode.isin(set(w.geocode))&d.epiweek.between(202419,202423)].casos.sum();print('Sprint mesmos mun',sp)
si=A[A.ID_MN_RESI.isin(set((w.geocode//10).astype(str)))&A.SE.between(202419,202423)&(A.CLASSI_FIN!='5')].n.sum();print('SINAN mesmos mun',si)
Y=pd.DataFrame(dict(sprint=d[d.uf=='ES'].groupby('year').casos.sum(),sinan=A[A.ID_MN_RESI.isin(es6)].assign(y=lambda z:z.SE//100).groupby('y').n.sum()));Y.to_csv(OUT+r"\q8_ES_anual.csv");print(Y.loc[2014:].T.to_string())
print('ES: ultima SE com casos>0 por municipio (sprint)',d[(d.uf=='ES')&(d.casos>0)].groupby('geocode').epiweek.max().value_counts().sort_index().to_dict())
print('ES 2024 municipios com caso>0 por SE',d[(d.uf=='ES')&(d.epiweek>=202401)].groupby('epiweek').casos.apply(lambda s:(s>0).sum()).to_dict())
# Outras UFs com semana nacional zerada em 2024
z=d[d.epiweek>=202401].groupby(['uf','epiweek']).casos.sum().unstack(0);print('UF com alguma SE 2024 total zero',{k:int((z[k]==0).sum()) for k in z if (z[k]==0).any()})
# 5. snapshot x outros arquivos (mesma SE ate 202423)
ot={5208707:os.path.join(G,'5208707.csv'),5300108:os.path.join(G,'5300108.csv'),3549904:os.path.join(G,'3549904.csv'),2611606:os.path.join(G,'2611606.csv'),3304201:os.path.join(G,'3304201.csv'),3146107:os.path.join(N,'ouro_preto_2026-10-05.csv')}
R=[]
for g,p in ot.items():
    o=pd.read_csv(p,usecols=['SE','casos','casprov','tempmed']);s=a[a.geocode==g][['SE','casos','casprov','tempmed']]
    m=o.merge(s,on='SE',suffixes=('_o','_s'));m=m[m.SE<=202423]
    R.append(dict(municipio=NOMES[g],arq=os.path.basename(p),n=len(m),dif_casos=int((m.casos_o!=m.casos_s).sum()),dif_casprov=int((m.casprov_o!=m.casprov_s).sum()),soma_casprov_o=m.casprov_o.sum(),soma_casprov_s=m.casprov_s.sum(),dif_temp=int(((m.tempmed_o-m.tempmed_s).abs()>1e-6).sum())))
R=pd.DataFrame(R);R.to_csv(OUT+r"\q1_snapshot_vs_arquivo_anterior.csv",index=False);print(R.to_string())
# Nominais x grandes (recife, resende, sjc)
for nm,g in [('recife',2611606),('resende',3304201),('sao_jose_dos_campos',3549904)]:
    o=pd.read_csv(os.path.join(N,nm+'_2026-10-05.csv'),usecols=['SE','casprov','casos']);s=a[a.geocode==g][['SE','casprov','casos']];m=o.merge(s,on='SE',suffixes=('_o','_s'));print(nm,'n',len(m),'dif casprov',(m.casprov_o!=m.casprov_s).sum(),'dif casos',(m.casos_o!=m.casos_s).sum())
# 6. Q1 por municipio 2024
m=pd.read_parquet(TMP+r"\b_q1_m.parquet");m24=m[m.ano==2024].groupby('geocode').agg(eqp=('eq_casprov','mean'),eqc=('eq_casos','mean'),no=('eq_nenhuma','mean'),sp=('sprint','sum'),cp=('casprov','sum'));m24['r']=m24.sp/m24.cp.replace(0,np.nan)
print(m24.describe().round(3).to_string())
m24.round(4).to_csv(OUT+r"\q1_2024_por_municipio.csv")
