"""Frequencia da razao precip_tot/precip_med e relacao com rainy_days."""
import sys;sys.path.insert(0,r"D:\poc-dados-data\revalidacao\cego")
from b_comum import *
pd.set_option('display.width',250,'display.max_columns',60,'display.max_rows',500)
c=sprint_clima();c=c.assign(dup=c.duplicated(['geocode','date'],keep=False))
y=c[(~c.dup)&(c.precip_med>0.001)].copy();y['r']=y.precip_tot/y.precip_med
y['r_int']=y.r.round()
print('n',len(y),'frac |r-round(r)|<0.05',float(((y.r-y.r_int).abs()<0.05).mean()))
vc=y.r_int.value_counts().sort_index();T=pd.DataFrame(dict(n=vc,frac=(vc/len(y)).round(5)));print(T.to_string());T.to_csv(OUT+r"\q10_razao_tot_med_frequencia.csv")
print('razao arredondada x rainy_days');print(pd.crosstab(y.r_int,y.rainy_days).to_string())
e=y[y.rainy_days>7];print('rainy>7',len(c[c.rainy_days>7]),e.groupby(e.epiweek//100).size().to_dict(),e.geocode.nunique());print(e[['geocode','date','epiweek','precip_tot','precip_med','rainy_days','r']].head(8).to_string())
print('n zero tot',int((c.precip_tot==0).sum()),' med zero tot>0',int(((c.precip_med==0)&(c.precip_tot>0)).sum()))
print('unicos, por municipio exemplo (Goiania) razao arred.',y[y.geocode==5208707].r_int.value_counts().sort_index().to_dict())
g=y.assign(cap=y.geocode.isin(NOMES));print(y[y.geocode.isin(NOMES)].groupby('geocode').r_int.apply(lambda s:(s==8).mean()).round(3).to_dict())
print('Tamb. temp_med min/max sprint',c.temp_med.min(),c.temp_med.max())
print('Exemplo semana unica Goiania',y[y.geocode==5208707].tail(4)[['date','epiweek','precip_min','precip_med','precip_max','precip_tot','rainy_days','r']].to_string())
