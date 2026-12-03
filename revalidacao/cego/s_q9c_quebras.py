"""Localiza mudancas de nivel de tempmed (API) x temp_med (sprint): igualdade exata e ponto de mudanca."""
import sys;sys.path.insert(0,r"D:\poc-dados-data\revalidacao\cego")
from b_comum import *
pd.set_option('display.width',250,'display.max_columns',60,'display.max_rows',500)
c=sprint_clima();a=api_todos()
c=c[~c.duplicated(['geocode','date'],keep=False)][['geocode','date','temp_med','epiweek']]
ap=a[['geocode','SE','data_iniSE','tempmed','versao_modelo']].dropna(subset=['tempmed']).copy();ap['date']=pd.to_datetime(ap.data_iniSE)
M=c.merge(ap,on=['geocode','date']);M['dif']=M.temp_med-M.tempmed;M['ano']=M.SE//100
M['igual_4c']=M.dif.abs()<0.00015   # sprint tem 4 casas decimais
print('todos os 320: faixa',M.SE.min(),M.SE.max(),M.geocode.nunique())
g=M.groupby('SE');S=pd.DataFrame(dict(n=g.size(),frac_igual=g.igual_4c.mean(),dif_med=g.dif.mean(),dif_abs_med=M.assign(a=M.dif.abs()).groupby('SE').a.mean()))
S.round(4).to_csv(OUT+r"\q9_tempmed_igualdade_por_SE.csv")
f=S.frac_igual;on=f>0.5;print('SE com >50% iguais: primeira/ultima',f[on].index.min(),f[on].index.max(),' n',on.sum())
print(S.loc[202240:202423].round(3).to_string())
# 6 municipios: SE com igualdade
for g_,v in M[M.geocode.isin(NOMES)].groupby('geocode'):
    q=v[v.igual_4c].SE;print(NOMES[g_],'iguais n',len(q),q.min() if len(q) else None,q.max() if len(q) else None)
# Dispersao por municipio: primeira SE da sequencia final com igualdade
pm=M[M.igual_4c].groupby('geocode').SE.agg(['min','max','count']);print(pm.describe().T);print(pm['min'].value_counts().head(8).to_dict(),pm['max'].value_counts().head(8).to_dict())
# Mediana nacional por SE em media movel, varrer quebras. Serie = mediana da dif entre os 320
med=M.groupby('SE').dif.median()
print('--- dif mediana por trimestre aprox (13 sem)');print(med.groupby(np.arange(len(med))//13).agg(['first','last']).head(0))
idx=list(med.index);rows=[]
W=16
for i in range(W,len(idx)-W):
    rows.append((idx[i],med.iloc[i:i+W].mean()-med.iloc[i-W:i].mean()))
sc=pd.Series(dict(rows));print('Top saltos (dif mediana apos - antes, janelas de 16 sem)');print(sc.abs().sort_values(ascending=False).head(25).round(2).to_string())
# Para os 6: ponto de maximo salto por municipio, por periodo de busca
Bu=[('2015-2016',201501,201652),('2019-2020',201901,202052),('2022-2024',202201,202423)]
out=[]
for g_,v in M[M.geocode.isin(NOMES)].groupby('geocode'):
    s=v.set_index('SE').dif.sort_index()
    for nm,lo,hi in Bu:
        ii=[k for k in range(len(s)) if lo<=s.index[k]<=hi and k>=W and k+W<=len(s)]
        if not ii:continue
        de=[(s.iloc[k:k+W].mean()-s.iloc[k-W:k].mean(),s.index[k]) for k in ii]
        b=max(de,key=lambda t:abs(t[0]));out.append(dict(municipio=NOMES[g_],busca=nm,SE_salto=b[1],salto=round(b[0],2)))
print(pd.DataFrame(out).pivot_table(index='municipio',columns='busca',values=['SE_salto','salto']).to_string())
pd.DataFrame(out).to_csv(OUT+r"\q9_saltos_6municipios.csv",index=False)
# Semanas ao redor das viradas, 6 municipios
PV=M[M.geocode.isin(NOMES)].assign(n=lambda x:x.geocode.map(NOMES)).pivot_table(index='SE',columns='n',values='dif')
for lo,hi in [(201545,201610),(201945,202010)]:
    print(PV.loc[lo:hi].round(2).to_string())
# versao_modelo por SE nos 6
print(M[M.geocode==5208707].groupby('versao_modelo').SE.agg(['min','max','count']).to_string())
# Conferencia INMET: vies por periodo (nivel), tres regimes
W_=pd.read_parquet(TMP+r"\b_inmet_sem.parquet");W_=W_[W_.n_t>=120]
K={'A002':5208707,'A001':5300108,'A301':2611606,'A609':3304201,'A728':3549904,'A513':3146107}
W_['geocode']=W_.codigo.map(K)
T=W_.merge(M,on=['geocode','date']);T['e_sp']=T.temp_med-T.t_inmet;T['e_api']=T.tempmed-T.t_inmet
bins=[201400,201552,201952,202252,202339,202423];lab=['2014-2015','2016-2019','2020-2022','202301-202339','202340-202423']
T['reg']=pd.cut(T.SE,bins=bins,labels=lab)
Y=T.groupby(['codigo','reg'],observed=True).agg(n=('e_sp','size'),e_sprint=('e_sp','mean'),e_api=('e_api','mean'),MAE_sprint=('e_sp',lambda z:z.abs().mean()),MAE_api=('e_api',lambda z:z.abs().mean())).round(3)
Y.to_csv(OUT+r"\q9_regimes_contra_inmet.csv");print(Y.to_string())
print('Todos os 320, dif media por regime (sem INMET)');M['reg']=pd.cut(M.SE,bins=bins,labels=lab);print(M.groupby('reg',observed=True).dif.agg(['mean','median','count']).round(3))
