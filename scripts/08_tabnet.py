"""Consulta o TabNet/DATASUS (Dengue, notificações SINAN, 2014+, UF=SP) para
São José dos Campos e compara com a extração própria do SINAN.

O formulário (http://tabnet.datasus.gov.br/cgi/deftohtm.exe?sinannet/cnv/denguebsp.def)
só oferece o incremento "Casos Prováveis". Consultas:
  1. município de residência x ano de notificação (todos os arquivos 2014-2026);
  2. município de residência x semana epidemiológica de 1º sintoma, ano 2015 e 2024.

O TabNet é instável (conexões resetadas); o script tenta 3 vezes e registra a falha.
Saída: data/raw/tabnet/*.html, outputs/tabnet/*.csv
"""
import html
import re
import sys
import time

import pandas as pd
import requests

from common import OUTPUTS, PROCESSED, RAW

URL = "http://tabnet.datasus.gov.br/cgi/tabcgi.exe?sinannet/cnv/denguebsp.def"
SJC_OPCAO = "559"  # valor da opção "354990 SAO JOSE DOS CAMPOS" em SMunicípio_de_residência
OUT = OUTPUTS / "tabnet"
OUT.mkdir(parents=True, exist_ok=True)
(RAW / "tabnet").mkdir(parents=True, exist_ok=True)


def consulta(nome, linha, coluna, arquivos):
    campos = [("Linha", linha), ("Coluna", coluna), ("Incremento", "Casos_Prováveis")]
    campos += [("Arquivos", a) for a in arquivos]
    campos += [("SMunicípio_de_residência", SJC_OPCAO), ("formato", "prn"), ("mostre", "Mostra")]
    body = "&".join(f"{requests.utils.quote(k, encoding='latin-1')}={requests.utils.quote(v, encoding='latin-1')}" for k, v in campos)
    cache = RAW / "tabnet" / f"{nome}.html"
    for i in range(3):
        try:
            if cache.exists() and "--refresh" not in sys.argv:
                conteudo = cache.read_bytes()
            else:
                r = requests.post(URL, data=body.encode("ascii"), timeout=120,
                                  headers={"Content-Type": "application/x-www-form-urlencoded"})
                r.raise_for_status()
                conteudo = r.content
                cache.write_bytes(conteudo)
            t = conteudo.decode("latin-1")
            pre = re.search(r"<PRE>(.*?)</PRE>", t, re.S | re.I)
            if not pre:
                raise ValueError("resposta sem bloco <PRE>: " + re.sub(r"<[^>]+>", " ", t)[:300])
            linhas = [html.unescape(l) for l in pre.group(1).strip().splitlines() if l.strip() and l.strip() != "&"]
            rows = [[c.strip().strip('"') for c in l.split(";")] for l in linhas]
            return pd.DataFrame(rows[1:], columns=rows[0])
        except Exception as e:
            print(f"{nome}: tentativa {i + 1} falhou: {e!r}"[:300])
            time.sleep(15 * (i + 1))
    return None


arquivos_todos = [f"dengsp{a:02d}.dbf" for a in range(14, 27)]
res = {}
res["anual"] = consulta("sjc_anual_ano_notificacao", "Município_de_residência", "Ano_notificação", arquivos_todos)
res["anual_sintomas"] = consulta("sjc_anual_ano_sintomas", "Município_de_residência", "Ano_1º_Sintoma(s)", arquivos_todos)
for ano in (2015, 2024):
    res[f"semanal_{ano}"] = consulta(f"sjc_semanal_{ano}", "Semana_epidem._1º_Sintomas(s)", "--Não-Ativa--", [f"dengsp{ano % 100:02d}.dbf"])

for k, df in res.items():
    if df is None:
        print(k, "FALHOU (registrado)")
        continue
    df.to_csv(OUT / f"tabnet_sjc_{k}.csv", index=False)
    print(k, df.shape)
    print(df.head(20).to_string(index=False))

# ---- comparação com a extração própria (SINAN FTP, residência) ----
sinan = pd.concat([pd.read_parquet(p).assign(arquivo_ano=int(p.stem.split("_")[1]))
                   for p in sorted((PROCESSED / "sinan_ftp").glob("DENG_*_municipios.parquet"))])
sjc = sinan[sinan.ID_MN_RESI == "354990"].copy()
comp = []
if res["anual"] is not None:
    t = res["anual"].set_index(res["anual"].columns[0]).T
    serie = pd.to_numeric(t.iloc[:, 0].str.replace(".", "", regex=False).replace("-", "0"), errors="coerce")
    for col, v in serie.items():
        if str(col).isdigit():
            ano = int(col)
            comp.append({"tipo": "anual por ano de notificação (NU_ANO)", "periodo": ano, "tabnet_casos_provaveis": v,
                         "sinan_ftp_registros": int((sjc.NU_ANO == str(ano)).sum()),
                         "sinan_ftp_sem_inconclusivos": int(((sjc.NU_ANO == str(ano)) & (sjc.CLASSI_FIN != "8")).sum())})
for ano in (2015, 2024):
    df = res.get(f"semanal_{ano}")
    if df is None:
        continue
    for _, r in df.iterrows():
        m = re.match(r"Semana (\d+)", r.iloc[0])
        if not m:
            continue
        se = ano * 100 + int(m.group(1))
        v = pd.to_numeric(str(r.iloc[-1]).replace(".", "").replace("-", "0"), errors="coerce")
        comp.append({"tipo": f"semanal {ano} por SE 1º sintoma", "periodo": se, "tabnet_casos_provaveis": v,
                     "sinan_ftp_registros": int((sjc.SEM_PRI == str(se)).sum()),
                     "sinan_ftp_sem_inconclusivos": int(((sjc.SEM_PRI == str(se)) & (sjc.CLASSI_FIN != "8")).sum())})
comp = pd.DataFrame(comp)
if len(comp):
    comp["dif_tabnet_menos_ftp"] = comp.tabnet_casos_provaveis - comp.sinan_ftp_registros
    comp.to_csv(OUT / "tabnet_vs_sinan_ftp_sjc.csv", index=False)
    print(comp[comp.tipo.str.startswith("anual")].to_string(index=False))
    print(comp.groupby("tipo").agg(n=("periodo", "size"), soma_tabnet=("tabnet_casos_provaveis", "sum"),
                                   soma_ftp=("sinan_ftp_registros", "sum"), soma_ftp_sem_inconcl=("sinan_ftp_sem_inconclusivos", "sum"),
                                   max_abs_dif=("dif_tabnet_menos_ftp", lambda s: s.abs().max())).to_string())
