import sys;sys.path.insert(0,r"D:\poc-dados-data\revalidacao\cego")
from b_comum import *
pd.set_option('display.width',250,'display.max_columns',60,'display.max_rows',400)
d=sprint_dengue();a=api_todos();A=sinan_agg()
A=A.copy();A['SE']=A.SEM_PRI.astype(int);A['ano']=A.SE//100
A['provavel']=A.CLASSI_FIN!='5'
print('CLASSI_FIN unicos',sorted(A.CLASSI_FIN.unique()),'n com 5:',A[A.CLASSI_FIN=='5'].n.sum())
A['g6']=A.ID_MN_RESI
P=A[A.provavel]
def sin(g7,lo,hi):
    g6=str(g7//10);return int(P[(P.g6==g6)&(P.SE>=lo)&(P.SE<=hi)].n.sum())
def spr(g7,lo,hi):
    v=d[(d.geocode==g7)&(d.epiweek>=lo)&(d.epiweek<=hi)];return int(v.casos.sum()),len(v)
def api(g7,lo,hi,c):
    v=a[(a.geocode==g7)&(a.SE>=lo)&(a.SE<=hi)];return int(v[c].sum()),len(v)
# Q2
rows=[]
for nome,g,y in [('São José dos Campos',3549904,2018),('São José dos Campos',3549904,2016),('Brasília',5300108,2014),('Recife',2611606,2019)]:
    s,nw=spr(g,y*100+1,y*100+53);si=sin(g,y*100+1,y*100+53)
    arqs=P[(P.g6==str(g//10))&(P.ano==y)].groupby('arquivo').n.sum().to_dict()
    rows.append(dict(municipio=nome,geocode=g,ano=y,semanas_sprint=nw,sprint=s,sinan_provaveis=si,dif_sprint_menos_sinan=s-si,razao_sprint_sobre_sinan=s/si,api_casos=api(g,y*100+1,y*100+53,'casos')[0],api_casprov=api(g,y*100+1,y*100+53,'casprov')[0],arquivos_sinan=str(arqs)))
Q2=pd.DataFrame(rows);Q2.to_csv(OUT+r"\q2_totais.csv",index=False);print(Q2.T)
# contexto: mesmos municipios, todos os anos
rr=[]
for nome,g in [('São José dos Campos',3549904),('Brasília',5300108),('Recife',2611606),('Goiânia',5208707),('Ouro Preto',3146107),('Resende',3304201)]:
    for y in range(2014,2025):
        rr.append(dict(municipio=nome,ano=y,sprint=spr(g,y*100+1,y*100+53)[0],sinan=sin(g,y*100+1,y*100+53),api_casos=api(g,y*100+1,y*100+53,'casos')[0],api_casprov=api(g,y*100+1,y*100+53,'casprov')[0]))
CT=pd.DataFrame(rr);CT.to_csv(OUT+r"\q2_contexto_6municipios_anual.csv",index=False);print(CT.to_string())
# Q5/Q6
J={'a_202401_202423':(202401,202423),'b_202341_202423':(202341,202423),'c_202341_202440':(202341,202440)}
rows=[]
for nome,g in [('Goiânia',5208707),('Brasília',5300108),('São José dos Campos',3549904),('Ouro Preto',3146107),('Recife',2611606)]:
    for jn,(lo,hi) in J.items():
        s,nw=spr(g,lo,hi);c,nc=api(g,lo,hi,'casprov');k,_=api(g,lo,hi,'casos');si=sin(g,lo,hi)
        spr_val=s if jn!='c_202341_202440' else None
        bl=A[(A.g6==str(g//10))&(A.SE>=lo)&(A.SE<=hi)&(A.CLASSI_FIN=='')].n.sum()
        rows.append(dict(municipio=nome,janela=jn,semanas_sprint=nw if spr_val is not None else None,sprint=spr_val,api_casprov=c,api_casos=k,semanas_api=nc,sinan_provaveis=si,sinan_sem_classif=int(bl),sprint_sobre_sinan=(spr_val/si if spr_val is not None else None),casprov_sobre_sinan=c/si,casos_sobre_sinan=k/si))
Q=pd.DataFrame(rows);Q[Q.municipio=='Goiânia'].round(4).to_csv(OUT+r"\q5_goiania.csv",index=False);Q.round(4).to_csv(OUT+r"\q6_municipios_janelas.csv",index=False);print(Q.round(4).to_string())
# Q7
rows=[]
for y in (2014,2015,2016):
    v=P[(P.g6=='520870')&(P.ano==y)]
    rows.append(dict(ano=y,sinan_provaveis=int(v.n.sum()),api_casprov=api(5208707,y*100+1,y*100+53,'casprov')[0],api_casos=api(5208707,y*100+1,y*100+53,'casos')[0],sprint=spr(5208707,y*100+1,y*100+53)[0],arquivos=str(v.groupby('arquivo').n.sum().to_dict()),classi=str(v.groupby('CLASSI_FIN').n.sum().to_dict())))
Q7=pd.DataFrame(rows);Q7.to_csv(OUT+r"\q7_goiania_2014_2016.csv",index=False);print(Q7.T)
print('2014 em todos os arquivos (todos municipios):',A[A.ano==2014].groupby('arquivo').n.sum().to_dict())
print('SEM_PRI min/max por ano em Goiania',P[P.g6=='520870'].groupby('ano').SE.agg(['min','max']).head(3))
# Q8
uf=d[['geocode','uf']].drop_duplicates();uf['g6']=(uf.geocode//10).astype(str);print('g6 unico',uf.g6.is_unique,len(uf))
Jan={'202419_202423':(202419,202423),'202401_202410':(202401,202410),'202411_202418':(202411,202418)}
L=[]
for jn,(lo,hi) in Jan.items():
    S=d[(d.epiweek>=lo)&(d.epiweek<=hi)].groupby('uf').casos.sum().rename('sprint')
    X=P[(P.SE>=lo)&(P.SE<=hi)].merge(uf[['g6','uf']],on='g6',how='left')
    Fora=X[X.uf.isna()];print(jn,'SINAN sem mapeamento',int(Fora.n.sum()),Fora.groupby('g6').n.sum().sort_values(ascending=False).head(15).to_dict())
    Si=X.groupby('uf').n.sum().rename('sinan_provaveis')
    T=pd.concat([S,Si],axis=1);T['dif_sprint_menos_sinan']=T.sprint-T.sinan_provaveis;T['razao_sprint_sobre_sinan']=T.sprint/T.sinan_provaveis
    T.loc['BRASIL']=[T.sprint.sum(),T.sinan_provaveis.sum(),T.dif_sprint_menos_sinan.sum(),T.sprint.sum()/T.sinan_provaveis.sum()]
    T.insert(0,'janela',jn);L.append(T.reset_index().rename(columns={'index':'uf'}))
    print(jn);print(T.round(3).to_string())
pd.concat(L).round(4).to_csv(OUT+r"\q8_uf.csv",index=False)
# ES por SE
S=d[(d.uf=='ES')&(d.epiweek>=202401)&(d.epiweek<=202423)].groupby('epiweek').casos.sum()
ES=uf[uf.uf=='ES'].g6
Si=P[P.g6.isin(ES)&(P.SE>=202401)&(P.SE<=202423)].groupby('SE').n.sum()
E=pd.concat([S.rename('sprint'),Si.rename('sinan')],axis=1);E.to_csv(OUT+r"\q8_ES_por_SE.csv");print(E.T.to_string())
mun=d[(d.uf=='ES')&(d.epiweek.between(202419,202423))].groupby('geocode').casos.sum()
print('ES mun>0 sprint',(mun>0).sum(),'de',mun.size)
# Sem classificacao final e ES: distribuicao de CLASSI_FIN por janela
Y=P[P.g6.isin(ES)&(P.SE>=202401)&(P.SE<=202423)].copy();Y['j']=pd.cut(Y.SE,[202400,202410,202418,202423],labels=['01-10','11-18','19-23'])
print(Y.pivot_table(index='CLASSI_FIN',columns='j',values='n',aggfunc='sum',observed=True))
