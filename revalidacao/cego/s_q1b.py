import sys;sys.path.insert(0,r"D:\poc-dados-data\revalidacao\cego")
from b_comum import *
pd.set_option('display.width',250,'display.max_columns',50,'display.max_rows',400)
m=pd.read_parquet(TMP+r"\b_q1_m.parquet")
# Por SE, todas as semanas, a partir de 202330
g=m[m.SE>=202330].groupby('SE')
S=pd.DataFrame(dict(n=g.size(),pct_casos=100*g.eq_casos.mean(),pct_casprov=100*g.eq_casprov.mean(),pct_nenhuma=100*g.eq_nenhuma.mean(),sprint=g.sprint.sum(),casos=g.casos.sum(),casprov=g.casprov.sum()))
S['sprint_sobre_casprov']=S.sprint/S.casprov
print(S.round(3).to_string());S.round(3).to_csv(OUT+r"\q1_por_SE_2023_2024_todas.csv")
# por municipio: ponto de virada
x=m[m['diff']]
rows=[]
for g_,v in x.groupby('geocode'):
    a=v[v.eq_casos&~v.eq_casprov];b=v[v.eq_casprov&~v.eq_casos]
    rows.append(dict(geocode=g_,ult_so_casos_antes_2021=a[a.SE<202100].SE.max(),prim_so_casprov=b.SE.min(),ult_so_casprov=b.SE.max(),n_so_casos_2020_mais=int((a.SE>=202001).sum()),n_so_casprov_ate_2019=int((b.SE<202001).sum())))
R=pd.DataFrame(rows)
print(R.describe().T);print(R.ult_so_casos_antes_2021.value_counts().head(10));print(R.prim_so_casprov.value_counts().head(10))
print('Excecoes so_casos em 2020+:');print(x[(x.SE>=202001)&x.eq_casos&~x.eq_casprov][['geocode','SE','sprint','casos','casprov']].to_string())
# viradas no fim da serie: primeira SE (>=202001) em que sprint != casprov, em cada municipio
post=m[m.SE>=202001]
f=post[post.sprint!=post.casprov].groupby('geocode').SE.min()
print('primeira SE sprint!=casprov (>=202001) dist');print(f.value_counts().sort_index())
print('mun sem nenhuma diferenca',post.geocode.nunique()-f.shape[0])
fp=f.rename('prim_SE_sprint_dif_casprov').reset_index()
R=R.merge(fp,on='geocode',how='left')
# ultima SE em que sprint==casprov antes da quebra, e fracao de iguais apos a quebra
def fr(v,se):
    q=v[v.SE>=se];return q.eq_casprov.mean(),q.eq_casos.mean(),q.eq_nenhuma.mean(),q.sprint.sum(),q.casprov.sum(),q.casos.sum(),len(q)
ro=[]
for g_,se in f.items():
    v=post[post.geocode==g_];ro.append((g_,)+fr(v,se))
Q=pd.DataFrame(ro,columns=['geocode','frac_eq_casprov_apos','frac_eq_casos_apos','frac_nenhuma_apos','sprint_apos','casprov_apos','casos_apos','sem_apos'])
R=R.merge(Q,on='geocode',how='left');R.round(4).to_csv(OUT+r"\q1_viradas_por_municipio.csv",index=False)
print(Q.describe().T)
a=api_todos();print(R[R.geocode.isin(NOMES)].T)
# Relacao sinal
s24=m[m.ano==2024]
print('2024: sprint<casprov',(s24.sprint<s24.casprov).mean(),'sprint>casprov',(s24.sprint>s24.casprov).mean(),' sprint>casos',(s24.sprint>s24.casos).mean())
print(s24[s24.geocode.isin(NOMES)].groupby('geocode')[['sprint','casprov','casos']].sum())
print(s24.groupby('SE')[['eq_casprov']].mean().T.round(3).to_string())
