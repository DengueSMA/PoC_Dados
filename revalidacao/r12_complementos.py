"""Complementos: P1 em 2010-2013 (4 municípios com API desde 2010), razão por UF em todo o país,
códigos 5399xx no SINAN, conteúdo do zip (S1), municípios fora de environ_vars (S4) e tabelas do Episcanner (S6).
Saídas: saidas/p1_2010_2013.csv, saidas/razao_uf_periodo.csv, saidas/complementos.json
"""
import gzip
import io
import json
import sys
import zipfile
from pathlib import Path

import pandas as pd

Z = Path("D:/poc-dados-data/raw/sprint/infodengue_sprint_24-25.zip")
RAW = Path("D:/poc-dados-data/raw/infodengue")
AGG = Path("D:/poc-dados-data/revalidacao/sinan_agg")
OUT = Path(__file__).parent / "saidas"
ARQ = {3146107: "ouro_preto", 3549904: "sao_jose_dos_campos", 3304201: "resende", 2611606: "recife"}
pd.set_option("display.width", 200, "display.max_columns", 30, "display.max_rows", 100)


def le_zip(z, nome, **kw):
    return pd.read_csv(io.BytesIO(gzip.decompress(z.read(nome))), **kw)


z = zipfile.ZipFile(Z)
info = {"arquivos_zip": [(i.filename, i.file_size) for i in z.infolist() if not i.is_dir()]}
d = le_zip(z, "dengue.csv.gz", usecols=["epiweek", "geocode", "casos", "uf"])
e = le_zip(z, "environ_vars.csv.gz", usecols=["geocode"], encoding="latin-1")
info["municipios_casos_sem_environ"] = len(set(d.geocode) - set(e.geocode))
ls = []
for geo, n in ARQ.items():
    a = pd.read_csv(RAW / f"{n}_2026-10-05.csv", usecols=["SE", "casos", "casprov"]).drop_duplicates("SE")
    m = d[(d.geocode == geo) & (d.epiweek < 201401)].merge(a, left_on="epiweek", right_on="SE", suffixes=("_s", "_a"))
    i = m[m.casos_a != m.casprov]
    ls.append({"municipio": n, "semanas": len(m), "informativas": len(i), "igual_casos": int((i.casos_s == i.casos_a).sum()), "igual_casprov": int((i.casos_s == i.casprov).sum()), "sprint": int(m.casos_s.sum()), "casos": int(m.casos_a.sum()), "casprov": int(m.casprov.sum())})
p = pd.DataFrame(ls)
p.to_csv(OUT / "p1_2010_2013.csv", index=False)
print(p.to_string(index=False))

sn = pd.concat(pd.read_parquet(AGG / f"agg_{a}.parquet") for a in range(2014, 2026))
sn = sn[sn.classi != "5"].copy()
sn["se"] = pd.to_numeric(sn.se, errors="coerce")
mapa = d.drop_duplicates("geocode").assign(ibge6=lambda t: (t.geocode // 10).astype(str)).set_index("ibge6").uf
sn["uf"] = sn.ibge6.map(mapa)
fx = {"2014-2019": (201401, 201953), "2020-2023": (202001, 202353), "SE01-23/2024": (202401, 202423)}
ls = []
for rot, (i, f) in fx.items():
    a = d[d.epiweek.between(i, f)].groupby("uf").casos.sum()
    b = sn[sn.se.between(i, f)].groupby("uf").registros.sum()
    ls.append((a / b).round(3).rename(rot))
r = pd.concat(ls, axis=1)
r.to_csv(OUT / "razao_uf_periodo.csv")
print(r.to_string())
fora = sn[sn.ibge6.str.startswith("5399")]
info["5399xx_por_codigo"] = fora.groupby("ibge6").registros.sum().to_dict()
info["5399xx_por_ano"] = fora.groupby(fora.se // 100).registros.sum().astype(int).to_dict()
info["sinan_sem_uf_total_top"] = sn[sn.uf.isna()].groupby("ibge6").registros.sum().sort_values(ascending=False).head(8).to_dict()
sys.path.insert(0, "D:/poc-dados-data/revalidacao/pylib")
import duckdb
tmp = Path("D:/poc-dados-data/tmp/rev/ep.duckdb")
tmp.write_bytes(z.read("episcanner/episcanner.duckdb"))
c = duckdb.connect(str(tmp), read_only=True)
info["episcanner_tabelas"] = len(c.execute("show tables").fetchall())
c.close()
tmp.unlink()
(OUT / "complementos.json").write_text(json.dumps(info, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
print(json.dumps({k: v for k, v in info.items()}, ensure_ascii=False, default=str)[:1500])
