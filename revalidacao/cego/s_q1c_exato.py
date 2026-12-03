import sys;sys.path.insert(0,r"D:\poc-dados-data\revalidacao\cego")
from b_comum import *
m=pd.read_parquet(TMP+r"\b_q1_m.parquet")
a=m[m.SE<=201952];b=m[(m.SE>=202001)&(m.SE<=202401)]
print('ate 201952: n',len(a),'sprint!=casos',int((~a.eq_casos).sum()))
print('202001-202401: n',len(b),'sprint!=casprov',int((~b.eq_casprov).sum()))
print('A728 2021',pd.read_csv(OUT+r"\q9_arquivos_lidos.csv").query("codigo=='A728' and ano_arq==2021")[['t_validas','t_vazio','p_vazio']].to_dict('records'))
