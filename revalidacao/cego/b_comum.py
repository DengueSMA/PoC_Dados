"""Modulo proprio deste levantamento (prefixo b_ para nao colidir com outro comum.py na pasta)."""
import zipfile, gzip, io, os, glob, re
import numpy as np, pandas as pd
ZIP=r"D:\poc-dados-data\raw\sprint\infodengue_sprint_24-25.zip"
OUT=r"D:\poc-dados-data\revalidacao\cego"
TMP=r"D:\poc-dados-data\tmp\cego\excl_b"
G=r"D:\poc-dados-data\raw\infodengue_grandes"
N=r"D:\poc-dados-data\raw\infodengue"
S=r"D:\poc-dados-data\raw\infodengue_snapshots\2026-11-02"
NOMES={5208707:'Goiânia',5300108:'Brasília',3146107:'Ouro Preto',3549904:'São José dos Campos',2611606:'Recife',3304201:'Resende'}
NOME_ARQ={3146107:'ouro_preto',3549904:'sao_jose_dos_campos',3304201:'resende',2611606:'recife'}
def _rd(nome,**k):
    z=zipfile.ZipFile(ZIP)
    with z.open(nome) as f:
        return pd.read_csv(io.BytesIO(gzip.decompress(f.read())),**k)
def sprint_dengue():
    p=os.path.join(TMP,'b_dengue.parquet')
    if os.path.exists(p): return pd.read_parquet(p)
    d=_rd('dengue.csv.gz',parse_dates=['date']);d.to_parquet(p);return d
def sprint_clima():
    p=os.path.join(TMP,'b_clima.parquet')
    if os.path.exists(p): return pd.read_parquet(p)
    d=_rd('climate.csv.gz',parse_dates=['date']);d.to_parquet(p);return d
def api_fontes():
    """dict geocode -> caminho e rotulo, com prioridade snapshot > grandes > nominal"""
    r={}
    for p in glob.glob(os.path.join(N,'*.csv')):
        pass
    inv={v:k for k,v in NOME_ARQ.items()}
    for p in glob.glob(os.path.join(N,'*.csv')):
        b=os.path.basename(p);nm=b.rsplit('_',1)[0]
        r[inv[nm]]=(p,'infodengue_nominal_2026-10-05')
    for p in glob.glob(os.path.join(G,'*.csv')):
        r[int(os.path.basename(p)[:7])]=(p,'infodengue_grandes')
    for p in glob.glob(os.path.join(S,'*.csv')):
        r[int(os.path.basename(p)[:7])]=(p,'snapshot_2026-11-02')
    return r
def api_todos(cols=('SE','casos','casprov','tempmed','versao_modelo','data_iniSE')):
    p=os.path.join(TMP,'b_api.parquet')
    if os.path.exists(p): return pd.read_parquet(p)
    L=[]
    for g,(pth,lab) in api_fontes().items():
        d=pd.read_csv(pth,usecols=list(cols))
        d['geocode']=g;d['fonte']=lab;d['arq']=os.path.basename(pth)
        L.append(d)
    a=pd.concat(L,ignore_index=True);a.to_parquet(p);return a
def sinan_agg():
    p=os.path.join(TMP,'b_sinan_all.parquet')
    if os.path.exists(p): return pd.read_parquet(p)
    L=[pd.read_parquet(os.path.join(TMP,f'sinan_agg_{y}.parquet')) for y in range(14,27)]
    a=pd.concat(L,ignore_index=True);a.to_parquet(p);return a
