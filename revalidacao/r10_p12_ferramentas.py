"""P12: PySUS, microdatasus, extração própria e TabNet em SJC; Pearson casprov × SINAN.

- FTP: .dbc de 2015 lido do zero (colunas selecionadas).
- PySUS: raw/pysus/DENGBR15.parquet (cópia baixada em 05/10/2026).
- microdatasus: saídas de r10b_microdatasus.R, se existirem.
- TabNet: HTML guardado em raw/tabnet (consulta de 05/10/2026), sem nova consulta.
Saídas: saidas/p12_ferramentas.csv, p12_tabnet.csv, p12_pearson.csv, p12_pearson_resumo.csv
"""
import html
import json
import re
import struct
from pathlib import Path

from caminhos import DATA_DIR, PESQUISA_DIR, RAW, REVAL_DIR, TMP_DIR, usar_pylib  # noqa: F401

import numpy as np
import pandas as pd
import pyreaddbc

TMP = TMP_DIR / "rev"
AGG = REVAL_DIR / "sinan_agg"
OUT = Path(__file__).parent / "saidas"
TMP.mkdir(parents=True, exist_ok=True)
COLS = ["ID_MN_RESI", "ID_MUNICIP", "SEM_PRI", "CLASSI_FIN", "CRITERIO", "TPAUTOCTO", "EVOLUCAO", "HOSPITALIZ"]
SJC = "354990"


def freq(df):
    r = df[df.ID_MN_RESI.astype(str).str.strip() == SJC]
    out = {"brasil": len(df), "residencia": len(r), "notificacao": int((df.ID_MUNICIP.astype(str).str.strip() == SJC).sum())}
    for c in ["CLASSI_FIN", "CRITERIO", "TPAUTOCTO", "EVOLUCAO", "HOSPITALIZ"]:
        v = r[c].fillna("").astype(str).str.strip().str.replace(r"\.0$", "", regex=True).replace("", "vazio").value_counts()
        for k, q in v.items():
            out[f"{c}={k}"] = int(q)
    return out


dbc = RAW / "sinan_ftp" / "DENGBR15.dbc"
dbf = TMP / "p12_DENGBR15.dbf"
pyreaddbc.dbc2dbf(str(dbc), str(dbf))
with open(dbf, "rb") as f:
    h = f.read(32)
    n, hl, rl = struct.unpack("<IHH", h[4:12])
    off, cp = 1, {}
    while True:
        d = f.read(32)
        if d[0] == 0x0D:
            break
        cp[d[:11].split(b"\0")[0].decode("ascii")] = (off, d[16])
        off += d[16]
tipo = np.dtype({"names": COLS, "formats": [f"S{cp[c][1]}" for c in COLS], "offsets": [cp[c][0] for c in COLS], "itemsize": rl})
m = np.memmap(dbf, dtype=tipo, mode="r", offset=hl, shape=(n,))
ftp = pd.DataFrame({c: np.char.decode(m[c], "latin-1") for c in COLS})
del m
dbf.unlink()
res = {"ftp": freq(ftp)}
del ftp

p = pd.read_parquet(RAW / "pysus" / "DENGBR15.parquet", columns=COLS)
res["pysus"] = freq(p)
del p
for nome, arq in {"microdatasus": OUT / "p12_microdatasus.json"}.items():
    if arq.exists():
        res[nome] = json.loads(arq.read_text(encoding="utf-8"))
t = pd.DataFrame(res).fillna(0).astype(int)
t["pysus_igual_ftp"] = t.pysus == t.ftp
if "microdatasus" in t:
    t["microdatasus_igual_ftp"] = t.microdatasus == t.ftp
t.to_csv(OUT / "p12_ferramentas.csv")
print(t.to_string())

# TabNet (cache)
sn = pd.concat(pd.read_parquet(AGG / f"agg_{a}.parquet") for a in range(2014, 2027))
sn = sn[(sn.ibge6 == SJC) & (sn.classi != "5")]
sn["se"] = pd.to_numeric(sn.se, errors="coerce")
sem = sn.groupby("se").registros.sum()
linhas = []
for ano in (2015, 2024):
    txt = (RAW / "tabnet" / f"sjc_semanal_{ano}.html").read_bytes().decode("latin-1")
    pre = re.search(r"<PRE>(.*?)</PRE>", txt, re.S | re.I).group(1)
    for l in html.unescape(pre).splitlines():
        c = [x.strip().strip('"') for x in l.split(";")]
        g = re.match(r"Semana (\d+)", c[0])
        if g and c[-1].replace(".", "").isdigit():
            se = ano * 100 + int(g.group(1)[-2:])
            linhas.append({"se": se, "tabnet": int(c[-1].replace(".", "")), "dbc": int(sem.get(se, 0))})
tb = pd.DataFrame(linhas)
tb["igual"] = tb.tabnet == tb.dbc
tb.to_csv(OUT / "p12_tabnet.csv", index=False)
print("TabNet semanal:", tb.groupby(tb.se // 100).agg(semanas=("se", "size"), tabnet=("tabnet", "sum"), dbc=("dbc", "sum"), iguais=("igual", "sum")).to_string())
txt = (RAW / "tabnet" / "sjc_anual_ano_notificacao.html").read_bytes().decode("latin-1")
print("TabNet anual (por ano de notificação):", html.unescape(re.search(r"<PRE>(.*?)</PRE>", txt, re.S | re.I).group(1)).strip()[:500])
txt = (RAW / "tabnet" / "sjc_anual_ano_sintomas.html").read_bytes().decode("latin-1")
an = html.unescape(re.search(r"<PRE>(.*?)</PRE>", txt, re.S | re.I).group(1)).strip()
print("TabNet anual (por ano de sintomas):", an[:500])
print("dbc por ano de sintomas:", sn.groupby(sn.se // 100).registros.sum().to_dict())

# Pearson casprov × SINAN, nos municípios com arquivo da API
todos = pd.concat(pd.read_parquet(AGG / f"agg_{a}.parquet") for a in range(2014, 2026))
todos = todos[todos.classi != "5"]
todos["se"] = pd.to_numeric(todos.se, errors="coerce")
g = todos.groupby(["ibge6", "se"]).registros.sum()
ls = []
for arq in sorted((RAW / "infodengue_grandes").glob("*.csv")):
    a = pd.read_csv(arq, usecols=["SE", "casprov"]).drop_duplicates("SE").set_index("SE").casprov
    a = a[(a.index >= 201401) & (a.index <= 202553)]
    try:
        s = g.loc[arq.stem[:6]]
    except KeyError:
        continue
    s = s.reindex(a.index).fillna(0)
    ls.append({"geocode": arq.stem, "semanas": len(a), "pearson": round(a.corr(s), 5), "razao_total_sinan_casprov": round(s.sum() / max(a.sum(), 1), 3)})
pr = pd.DataFrame(ls)
pr.to_csv(OUT / "p12_pearson.csv", index=False)
res_p = pr.pearson.describe(percentiles=[.05, .25, .5, .75, .95]).round(4).to_dict()
res_p["pct_ge_0_99"] = round(100 * (pr.pearson >= .99).mean(), 1)
res_p["pct_ge_0_9999"] = round(100 * (pr.pearson >= .9999).mean(), 1)
pd.Series(res_p).to_csv(OUT / "p12_pearson_resumo.csv", header=["valor"])
print(res_p)
print(pr[pr.geocode.isin(["3549904", "5208707", "5300108", "2611606", "3304201"])].to_string(index=False))
