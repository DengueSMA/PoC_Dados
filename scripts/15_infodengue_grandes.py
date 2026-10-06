"""Universo da triagem: municípios com população >= 100 mil (Censo 2022).

Gera outputs/triagem/universo.csv (população, setores, subdistritos e bairros do
IBGE com cobertura de população) e baixa a série do InfoDengue (2014-2025) de
cada município para data/raw/infodengue_grandes/ (retomável).
"""
import io
import time
import zipfile

import pandas as pd
import requests

from common import OUTPUTS, RAW, UA

OUT = OUTPUTS / "triagem"
OUT.mkdir(parents=True, exist_ok=True)
DEST = RAW / "infodengue_grandes"
DEST.mkdir(parents=True, exist_ok=True)


def le(p):
    z = zipfile.ZipFile(p)
    b = z.read([n for n in z.namelist() if n.endswith(".csv")][0])
    try:
        t = b.decode("utf-8")
    except UnicodeDecodeError:
        t = b.decode("latin-1")
    return pd.read_csv(io.StringIO(t), sep=";", dtype=str)


s = le(RAW / "ibge" / "Agregados_por_setores_basico_BR_20260520.zip")
s["pop"] = pd.to_numeric(s.v0001, errors="coerce").fillna(0)
g = s.groupby(["CD_MUN", "NM_MUN", "CD_UF"])
u = g.agg(pop_2022=("pop", "sum"), n_setores=("CD_SETOR", "size")).reset_index()


def cobertura(col):
    # nº de unidades e fração da população em setores com a unidade preenchida
    x = s[s[col].notna() & ~s[col].str.strip().isin(["", "."])]  # "." = sem unidade (ex.: bairros no DF)
    n = x.groupby("CD_MUN")[col].nunique()
    p = x.groupby("CD_MUN")["pop"].sum()
    return n, p


for col, nome in (("CD_SUBDIST", "subdistritos"), ("CD_BAIRRO", "bairros")):
    n, p = cobertura(col)
    u[f"n_{nome}"] = u.CD_MUN.map(n).fillna(0).astype(int)
    u[f"cob_{nome}"] = (u.CD_MUN.map(p).fillna(0) / u.pop_2022).round(3)
# subdistrito único que coincide com o município não é divisão útil
u.loc[u.n_subdistritos <= 1, "cob_subdistritos"] = 0
u = u[u.pop_2022 >= 100_000].sort_values("pop_2022", ascending=False)
u.to_csv(OUT / "universo.csv", index=False)
print("municípios >= 100 mil:", len(u))

feitos = {p.stem for p in DEST.glob("*.csv")}
for cod in u.CD_MUN:
    if cod in feitos:
        continue
    for i in range(3):
        try:
            r = requests.get("https://info.dengue.mat.br/api/alertcity", headers=UA, timeout=60,
                             params=dict(geocode=cod, disease="dengue", format="csv",
                                         ew_start=1, ew_end=53, ey_start=2014, ey_end=2025))
            r.raise_for_status()
            (DEST / f"{cod}.csv").write_bytes(r.content)
            break
        except requests.RequestException as e:
            print(cod, "tentativa", i + 1, repr(e)[:100])
            time.sleep(5 * (i + 1))
print("InfoDengue baixado:", len(list(DEST.glob("*.csv"))))
