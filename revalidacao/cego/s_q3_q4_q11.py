import sys;sys.path.insert(0,r"D:\poc-dados-data\revalidacao\cego")
from b_comum import *
pd.set_option('display.width',250,'display.max_columns',60,'display.max_rows',400)
d=sprint_dengue();c=sprint_clima();a=api_todos()
# Q3
rows=[]
for nm,x in [('dengue.csv.gz',d),('climate.csv.gz',c)]:
    rows.append(dict(arquivo=nm,primeira_SE=x.epiweek.min(),ultima_SE=x.epiweek.max(),primeira_data=x.date.min(),ultima_data=x.date.max(),n_linhas=len(x),n_geocode=x.geocode.nunique(),n_SE=x.epiweek.nunique(),n_datas=x.date.nunique()))
Q3=pd.DataFrame(rows);Q3.to_csv(OUT+r"\q3_periodos.csv",index=False);print(Q3.T)
for nm,x in [('dengue',d),('climate',c)]:
    u=x[['date','epiweek']].drop_duplicates().sort_values('date');dd=u.date.diff().dt.days.dropna().unique();print(nm,'passos de data',dd,'SE por data',u.groupby('date').epiweek.nunique().max(),'datas por SE',u.groupby('epiweek').date.nunique().max())
    print(nm,'linhas por SE: ',x.groupby('epiweek').size().value_counts().to_dict())
print('year != epiweek//100',(d.year!=d.epiweek//100).sum())
print(d[d.year!=d.epiweek//100][['year','epiweek','date']].drop_duplicates().head(20).to_string())
print('geocode em climate e nao em dengue',len(set(c.geocode)-set(d.geocode)),sorted(set(c.geocode)-set(d.geocode)))
print('ultimas 4 SE dengue',d.groupby('epiweek').casos.sum().tail(4).to_dict())
m=d[['geocode','epiweek','date']].merge(a,left_on=['geocode','epiweek'],right_on=['geocode','SE'])
print('data_iniSE != date',(pd.to_datetime(m.data_iniSE)!=m.date).sum(),'de',len(m))
# Q4
F=['train_1','train_2','target_1','target_2']
se=sorted(d.epiweek.unique());pos={s:i for i,s in enumerate(se)}
rows=[]
for f in F:
    v=d[d[f]]
    i=sorted(pos[s] for s in v.epiweek.unique())
    cont=(i[-1]-i[0]+1)==len(i)
    per=v.groupby('geocode').epiweek.agg(['min','max','count'])
    allm=d.groupby('geocode')[f].sum()
    rows.append(dict(flag=f,linhas_true=len(v),primeira_SE=v.epiweek.min(),ultima_SE=v.epiweek.max(),primeira_data=v.date.min(),ultima_data=v.date.max(),n_semanas_distintas=len(i),contiguo=cont,municipios_com_true=per.shape[0],municipios_total=d.geocode.nunique(),variantes_min=per['min'].nunique(),variantes_max=per['max'].nunique(),variantes_count=allm.nunique(),casos_true=int(v.casos.sum())))
    print(f,per['min'].value_counts().to_dict(),per['max'].value_counts().to_dict(),per['count'].value_counts().to_dict())
    fr=d.groupby('epiweek')[f].mean();print(' SEs com fracao parcial',fr[(fr>0)&(fr<1)].to_dict())
Q4=pd.DataFrame(rows);Q4.to_csv(OUT+r"\q4_flags.csv",index=False);print(Q4.T)
O=[]
for i,a1 in enumerate(F):
    for b1 in F[i+1:]:
        w=d[d[a1]&d[b1]];O.append(dict(a=a1,b=b1,linhas=len(w),n_SE=w.epiweek.nunique(),primeira=w.epiweek.min() if len(w) else None,ultima=w.epiweek.max() if len(w) else None))
O=pd.DataFrame(O);O.to_csv(OUT+r"\q4_sobreposicoes.csv",index=False);print(O)
cb=d.groupby('epiweek')[F].first().astype(int).astype(str).agg(''.join,axis=1)
ch=cb[cb!=cb.shift()];print('mudancas de combinacao (train_1,train_2,target_1,target_2) por SE:',ch.to_dict())
print('SE sem flag',d.groupby('epiweek')[F].any().any(axis=1).eq(False).sum())
print(d.columns.tolist());print(c.columns.tolist())
pd.DataFrame({'coluna':d.columns,'tipo':d.dtypes.astype(str).values}).to_csv(OUT+r"\q11_colunas_dengue.csv",index=False)
