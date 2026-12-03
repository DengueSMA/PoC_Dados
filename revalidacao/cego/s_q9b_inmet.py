"""Le as estacoes INMET, gera semanal (dom-sab, hora local UTC-3 fixa) e compara com sprint e API."""
import sys;sys.path.insert(0,r"D:\poc-dados-data\revalidacao\cego")
from b_comum import *
pd.set_option('display.width',250,'display.max_columns',60,'display.max_rows',500)
Z={2015:r"D:\poc-dados-data\raw\inmet\2015.zip",2018:r"D:\poc-dados-data\raw\inmet\2018.zip",2021:r"D:\poc-dados-data\raw\inmet\2021.zip",2023:r"D:\poc-dados-data\raw\inmet\2023.zip",2024:r"D:\poc-dados-data\raw\inmet\2024.zip",
2014:r"D:\poc-dados-data\revalidacao\inmet\2014.zip",2016:r"D:\poc-dados-data\revalidacao\inmet\2016.zip",2017:r"D:\poc-dados-data\revalidacao\inmet\2017.zip",2019:r"D:\poc-dados-data\revalidacao\inmet\2019.zip",2020:r"D:\poc-dados-data\revalidacao\inmet\2020.zip",2022:r"D:\poc-dados-data\revalidacao\inmet\2022.zip"}
# Estacao no proprio municipio; A728/A513 sao auxiliares (outro municipio) e rotuladas como tal
EST={'A002':(5208707,'Goiânia','propria'),'A001':(5300108,'Brasília','propria'),'A301':(2611606,'Recife','propria'),'A609':(3304201,'Resende','propria'),
     'A728':(3549904,'São José dos Campos','auxiliar_Taubate'),'A513':(3146107,'Ouro Preto','auxiliar_OuroBranco')}
def num(s):
    return pd.to_numeric(s.astype('string').str.strip().str.replace(',','.',regex=False),errors='coerce').astype(float)
p=os.path.join(TMP,'b_inmet_hora.parquet')
if os.path.exists(p):
    H=pd.read_parquet(p);L=pd.read_csv(OUT+r"\q9_arquivos_lidos.csv")
else:
    H=[];L=[]
    for y in sorted(Z):
        z=zipfile.ZipFile(Z[y])
        for n in z.namelist():
            b=os.path.basename(n).split('_')
            if len(b)>3 and b[3] in EST:
                tx=z.read(n).decode('latin1').splitlines()
                hdr=tx[8].split(';')
                ci=[i for i,c in enumerate(hdr) if 'BULBO SECO' in c.upper()];pi=[i for i,c in enumerate(hdr) if 'PRECIPITA' in c.upper()]
                # usecols devolve em ordem crescente de posicao: nomear pela posicao, nao pela lista
                d=pd.read_csv(io.StringIO("\n".join(tx[9:])),sep=';',header=None,dtype=str,usecols=[0,1,ci[0],pi[0]])
                d=d.rename(columns={0:'data',1:'hora',ci[0]:'temp',pi[0]:'prec'})
                dt=pd.to_datetime(d.data.str.replace('/','-',regex=False),format='%Y-%m-%d',errors='coerce')
                hh=pd.to_numeric(d.hora.str.extract(r'^(\d{2})')[0],errors='coerce')
                d['ts_utc']=dt+pd.to_timedelta(hh,unit='h')
                t=num(d.temp);pr=num(d.prec)
                L.append(dict(ano_arq=y,codigo=b[3],arquivo=n,linhas=len(d),ts_invalido=int(d.ts_utc.isna().sum()),t_9999=int((t==-9999).sum()),t_vazio=int(t.isna().sum()),p_9999=int((pr==-9999).sum()),p_vazio=int(pr.isna().sum()),t_validas=int(((t!=-9999)&t.notna()).sum()),t_min=t[t!=-9999].min(),t_max=t[t!=-9999].max(),p_max=pr[pr!=-9999].max(),col_temp=hdr[ci[0]][:50].encode('ascii','replace').decode(),col_hora=hdr[1]))
                H.append(pd.DataFrame({'codigo':b[3],'ts_utc':d.ts_utc,'temp':t.where(t!=-9999),'prec':pr.where(pr!=-9999)}))
    H=pd.concat(H,ignore_index=True);H.to_parquet(p);L=pd.DataFrame(L);L.to_csv(OUT+r"\q9_arquivos_lidos.csv",index=False)
print(L.to_string())
print('duplicatas hora/estacao',H.duplicated(['codigo','ts_utc']).sum())
def sem(H,tz):
    h=H.dropna(subset=['ts_utc']).copy()
    h['loc']=h.ts_utc+pd.Timedelta(hours=tz)
    dd=h['loc'].dt.normalize()
    h['date']=dd-pd.to_timedelta((dd.dt.weekday+1)%7,unit='D')
    g=h.groupby(['codigo','date'])
    W=g.agg(n_t=('temp','count'),t_inmet=('temp','mean'),n_p=('prec','count'),p_inmet=('prec','sum')).reset_index()
    return W
W=sem(H,-3);WU=sem(H,0)
W.to_parquet(TMP+r"\b_inmet_sem.parquet");WU.to_parquet(TMP+r"\b_inmet_sem_utc.parquet")
print('semanas <120h por estacao',W[W.n_t<120].groupby('codigo').size().to_dict(),' >=120',W[W.n_t>=120].groupby('codigo').size().to_dict())
print(W[W.n_t>=120].groupby('codigo').date.agg(['min','max']))
c=sprint_clima();a=api_todos()
CH=['date','epiweek','geocode','temp_med','precip_tot','precip_med','precip_min','precip_max','rainy_days']
c6=c[c.geocode.isin(NOMES)][CH].copy()
c6['dup']=c6.duplicated(['geocode','date'],keep=False)
# Q9 chave
dd=c[c.duplicated(['geocode','date'],keep=False)]
print('chave unicidade: (geocode,date) dup linhas',c.duplicated(['geocode','date']).sum(),'(geocode,epiweek)',c.duplicated(['geocode','epiweek']).sum())
print('linhas identicas totalmente',c.duplicated(c.columns.tolist()).sum())
s=dd.groupby(['date','epiweek']).agg(linhas=('geocode','size'),mun=('geocode','nunique'),rd_max=('rainy_days','max')).reset_index()
# dentro de cada duplicata: 1a e 2a ocorrencia
dd=dd.assign(ord=dd.groupby(['geocode','date']).cumcount())
piv=dd.pivot_table(index=['geocode','date','epiweek'],columns='ord',values=['temp_med','precip_tot','rainy_days','precip_med'])
rr=[]
for (dt,ew),v in piv.groupby(level=['date','epiweek']):
    rr.append(dict(date=dt.date(),epiweek=ew,mun=len(v),rd0_max=v[('rainy_days',0)].max(),rd1_max=v[('rainy_days',1)].max(),dif_temp_abs_med=(v[('temp_med',0)]-v[('temp_med',1)]).abs().mean(),idem_temp=float((v[('temp_med',0)]==v[('temp_med',1)]).mean()),ptot0_media=v[('precip_tot',0)].mean(),ptot1_media=v[('precip_tot',1)].mean()))
DD=pd.DataFrame(rr);DD.to_csv(OUT+r"\q9_semanas_duplicadas_climate.csv",index=False);print(DD.to_string())
# Exemplo Goiania
ex=c6[(c6.geocode==5208707)&c6.dup].sort_values(['date']);print(ex.tail(8).to_string())
# Comparacao
base=W[W.n_t>=120].copy();base['geocode']=base.codigo.map(lambda k:EST[k][0]);base['tipo']=base.codigo.map(lambda k:EST[k][2]);base['mun']=base.codigo.map(lambda k:EST[k][1])
# sprint sem duplicadas
cs=c6[~c6.dup][['geocode','date','epiweek','temp_med']]
ap=a[['geocode','data_iniSE','SE','tempmed']].copy();ap['date']=pd.to_datetime(ap.data_iniSE)
M=base.merge(cs,on=['geocode','date'],how='left').merge(ap[['geocode','date','SE','tempmed']],on=['geocode','date'],how='left')
M['ano']=M.SE.fillna(M.epiweek)//100
def met(x,col):
    y=x.dropna(subset=[col]);e=y[col]-y.t_inmet
    return dict(n=len(y),MAE=e.abs().mean() if len(y) else np.nan,vies=e.mean() if len(y) else np.nan,r=y[col].corr(y.t_inmet) if len(y)>2 else np.nan)
rows=[]
for k,v in M.groupby('codigo'):
    for ano,w in list(v.groupby('ano'))+[('todos',v)]:
        S_=met(w,'temp_med');A_=met(w,'tempmed')
        co=w.dropna(subset=['temp_med','tempmed']);C_=met(co,'temp_med');Da=met(co,'tempmed')
        rows.append(dict(codigo=k,municipio=EST[k][1],tipo=EST[k][2],ano=ano,sprint_n=S_['n'],sprint_MAE=S_['MAE'],sprint_vies=S_['vies'],sprint_r=S_['r'],api_n=A_['n'],api_MAE=A_['MAE'],api_vies=A_['vies'],api_r=A_['r'],comum_n=C_['n'],comum_sprint_MAE=C_['MAE'],comum_sprint_vies=C_['vies'],comum_sprint_r=C_['r'],comum_api_MAE=Da['MAE'],comum_api_vies=Da['vies'],comum_api_r=Da['r']))
R=pd.DataFrame(rows);R.round(4).to_csv(OUT+r"\q9_erro_por_estacao_ano.csv",index=False)
print(R[R.ano=='todos'].round(3).T.to_string())
print(R[R.ano!='todos'][['codigo','ano','sprint_n','sprint_MAE','sprint_vies','sprint_r','api_n','api_MAE','api_vies','api_r']].round(3).to_string())
# Sensibilidade: UTC sem conversao
bu=WU[WU.n_t>=120].copy();bu['geocode']=bu.codigo.map(lambda k:EST[k][0])
MU=bu.merge(cs,on=['geocode','date']).merge(ap[['geocode','date','tempmed']],on=['geocode','date'],how='left')
print('Sensibilidade UTC puro');print(MU.groupby('codigo').apply(lambda x:pd.Series(dict(n=len(x),sp_MAE=(x.temp_med-x.t_inmet).abs().mean(),sp_v=(x.temp_med-x.t_inmet).mean(),ap_MAE=(x.tempmed-x.t_inmet).abs().mean(),ap_v=(x.tempmed-x.t_inmet).mean())),include_groups=False).round(3))
# Com semanas duplicadas: como se comparam (informativo)
cd=c6[c6.dup].assign(ord=lambda z:z.groupby(['geocode','date']).cumcount())
t=base.merge(cd,on=['geocode','date']);print('Duplicadas x INMET (por ocorrencia)');print(t.groupby(['date','ord']).apply(lambda x:pd.Series(dict(n=len(x),vies=(x.temp_med-x.t_inmet).mean())),include_groups=False).round(2).head(30))
# Vies sprint - API, 6 municipios, por ano (excluindo duplicadas)
DI=cs.merge(ap[['geocode','SE','date','tempmed']],on=['geocode','date']).dropna(subset=['tempmed']);DI['ano']=DI.SE//100;DI['dif']=DI.temp_med-DI.tempmed;DI['nome']=DI.geocode.map(NOMES)
T=DI.pivot_table(index='ano',columns='nome',values='dif',aggfunc='mean');N=DI.pivot_table(index='ano',columns='nome',values='dif',aggfunc='count')
T.round(3).to_csv(OUT+r"\q9_vies_sprint_menos_api_por_ano.csv");N.to_csv(OUT+r"\q9_vies_sprint_menos_api_n.csv");print(T.round(3).to_string());print(N.to_string())
DI.to_parquet(TMP+r"\b_q9_di.parquet")
# Diferenca semanal perto da quebra: media movel 8 semanas por SE no conjunto
Q=DI.pivot_table(index='SE',columns='nome',values='dif');Q=Q.rolling(8).mean();print(Q.iloc[7::13].round(2).to_string())
# Vies INMET por ano nas proprias e auxiliares
for col,tag in [('temp_med','sprint'),('tempmed','api')]:
    M['e_'+tag]=M[col]-M.t_inmet
Y=M.groupby(['mun','tipo','ano'])[['e_sprint','e_api']].mean().round(3).reset_index();Y.to_csv(OUT+r"\q9_vies_contra_inmet_por_ano.csv",index=False)
print(Y.pivot_table(index='ano',columns=['mun','tipo'],values=['e_sprint','e_api']).round(2).T.to_string())
# Disponibilidade tempmed
print('tempmed NaN por ano nos 6',a[a.geocode.isin(NOMES)].assign(ano=lambda z:z.SE//100).groupby(['geocode','ano']).tempmed.apply(lambda s:s.isna().sum()).unstack(0).to_string())
