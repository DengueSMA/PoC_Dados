import zipfile, io, gzip, glob, os
import pandas as pd, pypdf
Z=r"D:\poc-dados-data\raw\sprint\infodengue_sprint_24-25.zip"
z=zipfile.ZipFile(Z)
for i in z.infolist(): print(i.filename,i.file_size)
for n in z.namelist():
    if n.endswith('dengue.csv.gz') or n.endswith('climate.csv.gz'):
        with z.open(n) as f:
            d=pd.read_csv(gzip.open(f),nrows=5)
        print(n); print(d.T)
for p in [r"D:\poc-dados-data\raw\infodengue_grandes\5208707.csv",r"D:\poc-dados-data\raw\infodengue\recife_2026-10-05.csv",r"D:\poc-dados-data\raw\infodengue_snapshots\2026-11-02\5208707.csv"]:
    d=pd.read_csv(p,nrows=3); print(p); print(d.T)
    print(sum(1 for _ in open(p,encoding='utf-8',errors='replace')))
