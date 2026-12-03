import sys;sys.path.insert(0,r"D:\poc-dados-data\revalidacao\cego")
from b_comum import *
pd.set_option('display.width',250,'display.max_columns',60,'display.max_rows',400)
A=sinan_agg()
print(A.dtypes,len(A))
print(A.groupby('arquivo').n.sum())
# CLASSI_FIN por arquivo
C=A.pivot_table(index='arquivo',columns='CLASSI_FIN',values='n',aggfunc='sum',fill_value=0);print(C.to_string());C.to_csv(OUT+r"\sinan_classi_fin_por_arquivo.csv")
# SEM_PRI: formato
print('SEM_PRI vazios/invalidos por arquivo')
inv=A[~A.SEM_PRI.str.fullmatch(r'\d{6}')];print(inv.groupby(['arquivo','SEM_PRI']).n.sum())
ok=A[A.SEM_PRI.str.fullmatch(r'\d{6}')].copy();ok['anoSE']=ok.SEM_PRI.str[:4].astype(int);ok['ss']=ok.SEM_PRI.str[4:].astype(int)
print(ok[(ok.ss<1)|(ok.ss>53)].groupby(['arquivo','SEM_PRI']).n.sum())
P=ok.pivot_table(index='anoSE',columns='arquivo',values='n',aggfunc='sum',fill_value=0);print(P.to_string());P.to_csv(OUT+r"\sinan_anoSE_por_arquivo.csv")
print('ID_MN_RESI len');print(A.ID_MN_RESI.str.len().value_counts());print(A[A.ID_MN_RESI.str.len()!=6].groupby(['arquivo','ID_MN_RESI']).n.sum().head(20))
# DT_SIN_PRI vs SEM_PRI
D=pd.concat([pd.read_parquet(os.path.join(TMP,f'sinan_datas_{y}.parquet')) for y in range(14,27)])
print(D.DT_SIN_PRI.str.len().value_counts())
print(D.head())
D['dt']=pd.to_datetime(D.DT_SIN_PRI,format='%Y%m%d',errors='coerce')
def ew(ts):
    # semana epidemiologica (domingo-sabado); semana 1 contem o 1o sabado com >=4 dias em janeiro
    if pd.isna(ts):return None
    d=ts
    sun=d-pd.Timedelta(days=(d.weekday()+1)%7)
    y=(sun+pd.Timedelta(days=3)).year  # quarta-feira decide
    jan4=pd.Timestamp(year=y,month=1,day=4)
    sun1=jan4-pd.Timedelta(days=(jan4.weekday()+1)%7)
    return y*100+(sun-sun1).days//7+1
U=D.dropna(subset=['dt'])[['dt']].drop_duplicates();U['ew']=U.dt.map(ew)
D=D.merge(U,on='dt',how='left')
print('datas invalidas',D[D.dt.isna()].groupby('arquivo').n.sum())
# Comparacao SEM_PRI x data: ver s_sinan_qc2.py (aqui havia um erro: D.sem e metodo do DataFrame)
