"""Inventario INMET: procura estacoes por nome e codigo; mostra cabecalho."""
import sys;sys.path.insert(0,r"D:\poc-dados-data\revalidacao\cego")
from b_comum import *
Z={2015:r"D:\poc-dados-data\raw\inmet\2015.zip",2018:r"D:\poc-dados-data\raw\inmet\2018.zip",2021:r"D:\poc-dados-data\raw\inmet\2021.zip",2023:r"D:\poc-dados-data\raw\inmet\2023.zip",2024:r"D:\poc-dados-data\raw\inmet\2024.zip",
2014:r"D:\poc-dados-data\revalidacao\inmet\2014.zip",2016:r"D:\poc-dados-data\revalidacao\inmet\2016.zip",2017:r"D:\poc-dados-data\revalidacao\inmet\2017.zip",2019:r"D:\poc-dados-data\revalidacao\inmet\2019.zip",2020:r"D:\poc-dados-data\revalidacao\inmet\2020.zip",2022:r"D:\poc-dados-data\revalidacao\inmet\2022.zip"}
PAT=re.compile(r"GOIANIA|BRASILIA|RECIFE|SAO JOSE DOS CAMPOS|S.O JOS. DOS CAMPOS|OURO PRETO|RESENDE|SAO JOSE|OURO BRANCO|TAUBATE|CACHOEIRA PAULISTA|CAMPOS DO JORDAO|VICOSA|BELO HORIZONTE|AGUAS EMENDADAS|CONGONHAS|ITATIAIA|BARRA MANSA|VOLTA REDONDA",re.I)
rows=[]
for y in sorted(Z):
    z=zipfile.ZipFile(Z[y]);nl=z.namelist()
    print(y,'arquivos',len(nl),nl[:1])
    for n in nl:
        b=os.path.basename(n)
        if PAT.search(b):
            p=b.split('_');rows.append(dict(ano=y,arquivo=n,regiao=p[1] if len(p)>1 else '',uf=p[2] if len(p)>2 else '',codigo=p[3] if len(p)>3 else '',estacao=p[4] if len(p)>4 else '',bytes=z.getinfo(n).file_size))
R=pd.DataFrame(rows);R.to_csv(OUT+r"\q9_inventario_estacoes_arquivos.csv",index=False)
print(R.pivot_table(index=['codigo','estacao','uf'],columns='ano',values='bytes',aggfunc='count',fill_value=0).to_string())
for y in (2014,2019,2024):
    z=zipfile.ZipFile(Z[y]);n=[x for x in z.namelist() if 'GOIANIA' in x.upper()]
    if n:
        print('---',n[0]);raw=z.read(n[0]);tx=raw.decode('latin1').splitlines()
        for l in tx[:12]:print(l[:300])
        print(tx[-1][:200])
