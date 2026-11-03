"""precip_tot x precip_med/min/max e x soma horaria INMET."""
import sys;sys.path.insert(0,r"D:\poc-dados-data\revalidacao\cego")
from b_comum import *
pd.set_option('display.width',250,'display.max_columns',60,'display.max_rows',500)
c=sprint_clima()
c=c.assign(dup=c.duplicated(['geocode','date'],keep=False))
R=[]
for nm,x in [('semanas_unicas',c[~c.dup]),('semanas_duplicadas',c[c.dup])]:
    y=x[x.precip_med>0];r=y.precip_tot/y.precip_med
    R.append(dict(conjunto=nm,linhas=len(x),med_zero=int((x.precip_med==0).sum()),razao_min=r.min(),p001=r.quantile(.001),p50=r.median(),p999=r.quantile(.999),razao_max=r.max(),frac_entre_7_9=float(r.between(7.99,8.01).mean()),corr_tot_med=x.precip_tot.corr(x.precip_med),
      tot_le_max=float((x.precip_tot<=x.precip_max).mean()),med_le_max=float((x.precip_med<=x.precip_max).mean()),min_le_med=float((x.precip_min<=x.precip_med).mean()),
      tot_medio=x.precip_tot.mean(),tot_p50=x.precip_tot.median(),tot_p99=x.precip_tot.quantile(.99),tot_max=x.precip_tot.max(),med_medio=x.precip_med.mean(),max_medio=x.precip_max.mean(),rainy_mean=x.rainy_days.mean()))
Q=pd.DataFrame(R);Q.round(5).to_csv(OUT+r"\q10_relacao_colunas.csv",index=False);print(Q.T)
y=c[~c.dup];y=y[y.precip_med>0].copy();y['r']=y.precip_tot/y.precip_med;print('razao por ano');print(y.groupby(y.epiweek//100).r.agg(['min','median','max']).round(3).to_string())
fora=y[(y.r<7.99)|(y.r>8.01)];print('fora de 7.99-8.01',len(fora),fora[['geocode','date','epiweek','precip_tot','precip_med','precip_min','precip_max']].head(10).to_string())
print('razao arredondamento: dif abs(tot-8*med)',(y.precip_tot-8*y.precip_med).abs().describe().round(5).to_dict())
print('razao max/tot',(y.precip_max/y.precip_tot).describe().round(3).to_dict())
print('rainy_days dist',y.rainy_days.value_counts().sort_index().to_dict())
# INMET
W=pd.read_parquet(TMP+r"\b_inmet_sem.parquet")
K={'A002':(5208707,'Goiânia','propria'),'A001':(5300108,'Brasília','propria'),'A301':(2611606,'Recife','propria'),'A609':(3304201,'Resende','propria'),'A728':(3549904,'SJC','auxiliar_Taubate'),'A513':(3146107,'Ouro Preto','auxiliar_OuroBranco')}
W['geocode']=W.codigo.map(lambda k:K[k][0]);W=W[W.n_p>=120].copy()
# Exige horas validas de precipitacao e tambem conjunto completo (168h) para total sem vies de falta
M=W.merge(c[~c.dup][['geocode','date','epiweek','precip_tot','precip_med','precip_max','rainy_days']],on=['geocode','date'])
M['ano']=M.epiweek//100
def f(x):
    t=x.p_inmet
    d=dict(n=len(x),inmet_media_semana=t.mean(),precip_tot_media=x.precip_tot.mean(),razao_inmet_sobre_tot=t.sum()/x.precip_tot.sum(),r_tot=x.precip_tot.corr(t),MAE_tot=(x.precip_tot-t).abs().mean(),vies_tot=(x.precip_tot-t).mean())
    for nm,fat in [('tot_x7',7),('med_x168',None)]:
        v=x.precip_tot*7 if fat==7 else x.precip_med*168
        d['MAE_'+nm]=(v-t).abs().mean();d['vies_'+nm]=(v-t).mean();d['razao_inmet_sobre_'+nm]=t.sum()/v.sum()
    # melhor multiplicador pela origem
    d['fator_MQO_origem_tot']=(x.precip_tot*t).sum()/(x.precip_tot**2).sum()
    return pd.Series(d)
S=M.groupby('codigo').apply(f,include_groups=False);S.insert(0,'municipio',[K[k][1] for k in S.index]);S.insert(1,'tipo',[K[k][2] for k in S.index])
S.round(3).to_csv(OUT+r"\q10_contra_inmet.csv");print(S.round(3).T.to_string())
F=M[M.n_p==168];print('semanas 168h de precip',len(F));print(F.groupby('codigo').apply(f,include_groups=False)[['n','inmet_media_semana','precip_tot_media','razao_inmet_sobre_tot','r_tot','fator_MQO_origem_tot','razao_inmet_sobre_tot_x7','vies_tot_x7']].round(3).to_string())
A=M.groupby(['codigo','ano']).apply(f,include_groups=False)[['n','inmet_media_semana','precip_tot_media','razao_inmet_sobre_tot','r_tot']].round(3);A.to_csv(OUT+r"\q10_contra_inmet_por_ano.csv");print(A.unstack(0)['razao_inmet_sobre_tot'].to_string())
print('Total anual exemplo: Goiania precip_tot soma por ano x INMET',M[M.codigo=='A002'].groupby('ano')[['precip_tot','p_inmet']].sum().round(0).T.to_string())
