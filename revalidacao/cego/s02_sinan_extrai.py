"""Descomprime cada DENGBRyy.dbc, le o DBF com leitor proprio e agrega.
Saidas (tmp/cego e cego):
 - sinan_agg_<yy>.parquet: arquivo, ID_MN_RESI, SEM_PRI, CLASSI_FIN, n (so nao apagados)
 - sinan_datas_<yy>.parquet: SEM_PRI, DT_SIN_PRI, n
 - sinan_meta.csv / sinan_campos.csv
"""
import struct, os, sys, json, gc
import numpy as np, pandas as pd, pyreaddbc
RAW=r"D:\poc-dados-data\raw\sinan_ftp"
TMP=r"D:\poc-dados-data\tmp\cego\excl_b"
OUT=r"D:\poc-dados-data\revalidacao\cego"
os.makedirs(TMP,exist_ok=True)
CAMPOS=['ID_MN_RESI','SEM_PRI','CLASSI_FIN','DT_SIN_PRI','ID_AGRAVO','NU_ANO']
def le_header(f):
    h=f.read(32)
    ver,yy,mm,dd,nrec,hlen,rlen=struct.unpack('<BBBBIHH',h[:12])
    campos=[];off=1
    while True:
        b=f.read(1)
        if b==b'\r':break
        d=b+f.read(31)
        nome=d[:11].split(b'\0')[0].decode('latin1')
        tipo=chr(d[11]);tam=d[16];dec=d[17]
        campos.append((nome,tipo,tam,dec,off));off+=tam
    return dict(ver=ver,nrec=nrec,hlen=hlen,rlen=rlen,upd=f"{yy+1900}-{mm:02d}-{dd:02d}"),campos
meta=[];allc=[]
for yy in range(14,27):
    src=os.path.join(RAW,f"DENGBR{yy}.dbc"); dbf=os.path.join(TMP,f"DENGBR{yy}.dbf")
    if not os.path.exists(dbf) or os.path.getsize(dbf)==0:
        pyreaddbc.dbc2dbf(src,dbf)
    sz=os.path.getsize(dbf)
    with open(dbf,'rb') as f:
        hd,c=le_header(f)
        cm={x[0]:x for x in c}
        for x in c: allc.append(dict(arquivo=f"DENGBR{yy}",campo=x[0],tipo=x[1],tam=x[2]))
        falt=[k for k in CAMPOS if k not in cm]
        f.seek(hd['hlen'])
        # registros fisicos
        nfis=(sz-hd['hlen'])//hd['rlen']
        resto=(sz-hd['hlen'])%hd['rlen']
        agg=[];dat=[];agr={};ndel=0;nok=0;flags={}
        CH=400000
        while True:
            raw=f.read(CH*hd['rlen'])
            n=len(raw)//hd['rlen']
            if n==0:break
            a=np.frombuffer(raw[:n*hd['rlen']],dtype='u1').reshape(n,hd['rlen'])
            fl=a[:,0]
            for v,k in zip(*np.unique(fl,return_counts=True)): flags[int(v)]=flags.get(int(v),0)+int(k)
            keep=fl!=ord('*')
            # registros alem de nrec nao sao contados
            a=a[keep]
            def col(nm):
                if nm not in cm:return pd.Series(['']*len(a))
                _,_,t,_,o=cm[nm]
                s=a[:,o:o+t].view(f'S{t}') if False else np.ndarray(shape=(len(a),),dtype=f'S{t}',buffer=a[:,o:o+t].tobytes())
                return pd.Series(s).str.decode('latin1').str.strip()
            d=pd.DataFrame({k:col(k) for k in ['ID_MN_RESI','SEM_PRI','CLASSI_FIN','DT_SIN_PRI','ID_AGRAVO']})
            ndel+=int((~keep).sum());nok+=len(a)
            agg.append(d.groupby(['ID_MN_RESI','SEM_PRI','CLASSI_FIN'],dropna=False).size().rename('n').reset_index())
            dat.append(d.groupby(['SEM_PRI','DT_SIN_PRI'],dropna=False).size().rename('n').reset_index())
            for k,v in d.ID_AGRAVO.value_counts().items(): agr[k]=agr.get(k,0)+int(v)
            del d,a,raw;gc.collect()
    A=pd.concat(agg).groupby(['ID_MN_RESI','SEM_PRI','CLASSI_FIN'],as_index=False).n.sum();A.insert(0,'arquivo',f"DENGBR{yy}")
    D=pd.concat(dat).groupby(['SEM_PRI','DT_SIN_PRI'],as_index=False).n.sum();D.insert(0,'arquivo',f"DENGBR{yy}")
    A.to_parquet(os.path.join(TMP,f"sinan_agg_{yy}.parquet"));D.to_parquet(os.path.join(TMP,f"sinan_datas_{yy}.parquet"))
    m=dict(arquivo=f"DENGBR{yy}",dbf_bytes=sz,hdr_nrec=hd['nrec'],hlen=hd['hlen'],rlen=hd['rlen'],upd=hd['upd'],n_fisico=nfis,resto_bytes=resto,apagados=ndel,validos=nok,flags=json.dumps(flags),agravo=json.dumps(dict(sorted(agr.items(),key=lambda x:-x[1])[:6])),n_agravo_a90=agr.get("A90",0),campos_faltando=",".join(falt))
    meta.append(m);print(m,flush=True)
    os.remove(dbf)
pd.DataFrame(meta).to_csv(os.path.join(OUT,"sinan_meta.csv"),index=False)
pd.DataFrame(allc).to_csv(os.path.join(OUT,"sinan_campos.csv"),index=False)
print("FIM")
