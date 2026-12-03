"""Segunda checagem: SEM_PRI x DT_SIN_PRI (calendario proprio) e registros de DENGBR22 sem ID_AGRAVO."""
import sys;sys.path.insert(0,r"D:\poc-dados-data\revalidacao\cego")
from b_comum import *
import struct, pyreaddbc
pd.set_option('display.width',250,'display.max_columns',60,'display.max_rows',400)
D=pd.concat([pd.read_parquet(os.path.join(TMP,f'sinan_datas_{y}.parquet')) for y in range(14,27)],ignore_index=True)
D['dt']=pd.to_datetime(D.DT_SIN_PRI,format='%Y%m%d',errors='coerce')
D['sem_num']=pd.to_numeric(D.SEM_PRI,errors='coerce').astype(float)
def ew(d):
    sun=d-pd.Timedelta(days=(d.weekday()+1)%7)
    y=(sun+pd.Timedelta(days=3)).year
    j4=pd.Timestamp(year=y,month=1,day=4)
    s1=j4-pd.Timedelta(days=(j4.weekday()+1)%7)
    return float(y*100+(sun-s1).days//7+1)
U=pd.DataFrame({'dt':D.dt.dropna().unique()});U['ew']=U.dt.map(ew)
D=D.merge(U,on='dt',how='left');D['igual']=D['sem_num']==D['ew']
T=D.groupby('arquivo').apply(lambda x:pd.Series(dict(registros=x.n.sum(),data_invalida_ou_vazia=x.n[x.dt.isna()].sum(),sem_igual_calendario=x.n[x.igual].sum(),sem_diferente=x.n[x.dt.notna()&~x.igual].sum())),include_groups=False)
T.to_csv(OUT+r"\sinan_sem_pri_vs_dt_sin_pri.csv");print(T)
Dif=D[D.dt.notna()&~D.igual].copy();Dif['semana_data']=Dif.ew.astype(int)
print(Dif.sort_values('n',ascending=False).head(25)[['arquivo','SEM_PRI','DT_SIN_PRI','n','semana_data']].to_string())
PP=Dif.groupby(['arquivo','SEM_PRI','semana_data']).n.sum().reset_index().sort_values('n',ascending=False);PP.to_csv(OUT+r"\sinan_sem_pri_divergencias.csv",index=False);print(PP.head(40).to_string())
print('Por ano-calendario do DT em arquivo:');Dif['ano_dt']=Dif.dt.dt.year;print(Dif.groupby(['arquivo','ano_dt']).n.sum().to_string())
# DENGBR22 sem ID_AGRAVO
src=r"D:\poc-dados-data\raw\sinan_ftp\DENGBR22.dbc";dbf=os.path.join(TMP,'q_DENGBR22.dbf')
pyreaddbc.dbc2dbf(src,dbf)
with open(dbf,'rb') as f:
    h=f.read(32);nrec,hl,rl=struct.unpack('<IHH',h[4:12]);c=[];o=1
    while True:
        b=f.read(1)
        if b==b'\r':break
        x=b+f.read(31);nm=x[:11].split(b'\0')[0].decode();c.append((nm,x[16],o));o+=x[16]
    cm={a:(b,o) for a,b,o in c}
    f.seek(hl);ra=f.read();
a=np.frombuffer(ra,dtype='u1',count=nrec*rl).reshape(nrec,rl)
t,o=cm['ID_AGRAVO'];vaz=(a[:,o:o+t]==32).all(axis=1);print('sem agravo',vaz.sum())
def col(nm,mask):
    t,o=cm[nm];return pd.Series(np.ndarray(shape=(mask.sum(),),dtype=f'S{t}',buffer=a[mask][:,o:o+t].tobytes())).str.decode('latin1').str.strip()
cols=['SEM_PRI','CLASSI_FIN','ID_MN_RESI','SG_UF','DT_NOTIFIC','NU_ANO','TP_NOT','DT_SIN_PRI']
cols=[x for x in cols if x in cm]
X=pd.DataFrame({k:col(k,vaz) for k in cols})
print(X.head());print(X.describe(include='all').T)
for k in ['CLASSI_FIN','SG_UF','NU_ANO']:
    if k in X: print(X[k].value_counts().head(12).to_dict())
X['uf2']=X.ID_MN_RESI.str[:2];print(X.uf2.value_counts().head(8).to_dict());print(X.SEM_PRI.value_counts().sort_index().iloc[[0,-1]].to_dict())
os.remove(dbf)
