import sys;sys.path.insert(0,r"D:\poc-dados-data\revalidacao\cego")
from b_comum import *
pd.set_option('display.width',250,'display.max_columns',50,'display.max_rows',400)
d=sprint_dengue()[['geocode','epiweek','casos','uf']].rename(columns={'casos':'sprint','epiweek':'SE'})
a=api_todos()[['geocode','SE','casos','casprov','fonte']]
print('apenas snapshots/grandes por geocode dos 6:',a[a.geocode.isin(NOMES)].groupby(['geocode','fonte']).size())
grandes=set(int(os.path.basename(p)[:7]) for p in glob.glob(os.path.join(G,'*.csv')))
print('n grandes',len(grandes),'snapshots fora de grandes',set(NOMES)-grandes)
m=d.merge(a,on=['geocode','SE'],how='inner')
print('linhas',len(m),'municipios',m.geocode.nunique(),'SE',m.SE.min(),m.SE.max())
m['ano']=m.SE//100
m['eq_casos']=m.sprint==m.casos
m['eq_casprov']=m.sprint==m.casprov
m['eq_nenhuma']=~(m.eq_casos|m.eq_casprov)
m['eq_ambas']=m.eq_casos&m.eq_casprov
m['diff']=m.casos!=m.casprov
def tab(x):
    g=x.groupby('ano')
    t=pd.DataFrame(dict(municipios=g.geocode.nunique(),semanas=g.size(),
      pct_eq_casos=100*g.eq_casos.mean(),pct_eq_casprov=100*g.eq_casprov.mean(),
      pct_eq_ambas=100*g.eq_ambas.mean(),pct_nenhuma=100*g.eq_nenhuma.mean(),
      total_sprint=g.sprint.sum(),total_api_casos=g.casos.sum(),total_api_casprov=g.casprov.sum()))
    tt=dict(municipios=x.geocode.nunique(),semanas=len(x),pct_eq_casos=100*x.eq_casos.mean(),pct_eq_casprov=100*x.eq_casprov.mean(),pct_eq_ambas=100*x.eq_ambas.mean(),pct_nenhuma=100*x.eq_nenhuma.mean(),total_sprint=x.sprint.sum(),total_api_casos=x.casos.sum(),total_api_casprov=x.casprov.sum())
    t.loc['total']=tt
    return t
T1=tab(m);T2=tab(m[m['diff']])
T1.round(3).to_csv(OUT+r"\q1_tabela_todas_semanas.csv");T2.round(3).to_csv(OUT+r"\q1_tabela_semanas_divergentes.csv")
print(T1.round(2));print(T2.round(2))
# por SE nas semanas divergentes
x=m[m['diff']]
g=x.groupby('SE')
S=pd.DataFrame(dict(n=g.size(),pct_casos=100*g.eq_casos.mean(),pct_casprov=100*g.eq_casprov.mean(),pct_nenhuma=100*g.eq_nenhuma.mean(),mun=g.geocode.nunique()))
S.round(2).to_csv(OUT+r"\q1_por_SE_divergentes.csv")
print(S.round(1).to_string())
m.to_parquet(TMP+r"\b_q1_m.parquet")
