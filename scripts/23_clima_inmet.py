"""Terceira fonte de temperatura: estações automáticas do INMET nos candidatos que têm estação.

Compara, por semana epidemiológica, a temperatura média da estação com o ERA5 do sprint e com `tempmed`
da API do InfoDengue. Serve para decidir qual série de temperatura alimenta o modelo, porque as duas
divergem bastante nos anos antigos. Usa também as semanas duplicadas do clima do sprint para testar qual
valor é o correto.

Fonte: https://portal.inmet.gov.br/dadoshistoricos (zips anuais)
Saídas em outputs/sprint/: clima_inmet.csv, clima_inmet_duplicatas.csv, clima_vies_por_ano.csv
"""
import io
import os
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from common import OUTPUTS, PROCESSED, RAW, download

DIR = Path(os.environ.get("SPRINT_DIR", "D:/poc-dados-data/raw/sprint")) / "extraido"
OUT = OUTPUTS / "sprint"
ESTACOES = {"A002": (5208707, "Goiânia"), "A001": (5300108, "Brasília"), "A301": (2611606, "Recife")}
ANOS = [2015, 2018, 2021, 2023, 2024]
pd.set_option("display.width", 230, "display.max_columns", 40, "display.max_rows", 200)


def le_estacao(z: zipfile.ZipFile, cod: str) -> pd.DataFrame:
    nome = [n for n in z.namelist() if f"_{cod}_" in n][0]
    raw = z.read(nome).decode("latin-1")
    t = pd.read_csv(io.StringIO(raw), sep=";", skiprows=8, decimal=",", dtype=str)
    col_t = [c for c in t.columns if "BULBO SECO" in c][0]
    data = pd.to_datetime(t.iloc[:, 0].str.replace("/", "-"), format="%Y-%m-%d", errors="coerce")
    temp = pd.to_numeric(t[col_t].str.replace(",", "."), errors="coerce")
    return pd.DataFrame({"data": data, "temp": temp.where(temp > -100)})


linhas = []
for ano in ANOS:
    zp = download(f"https://portal.inmet.gov.br/uploads/dadoshistoricos/{ano}.zip", RAW / "inmet" / f"{ano}.zip", timeout=600)
    with zipfile.ZipFile(zp) as z:
        for cod in ESTACOES:
            if not any(f"_{cod}_" in n for n in z.namelist()):
                print("estação ausente no zip:", ano, cod)
                continue
            x = le_estacao(z, cod)
            x["cod"] = cod
            linhas.append(x)
est = pd.concat(linhas, ignore_index=True).dropna(subset=["data"])
est["inicio_se"] = est.data - pd.to_timedelta((est.data.dt.dayofweek + 1) % 7, unit="D")
sem = est.groupby(["cod", "inicio_se"]).temp.agg(["mean", "count"]).reset_index()
sem = sem[sem["count"] >= 24 * 5].rename(columns={"mean": "inmet"})  # exige ao menos 5 dias de horas válidas

c = pd.read_csv(DIR / "climate.csv.gz", usecols=["date", "epiweek", "geocode", "temp_med"])
c = c[c.geocode.isin([v[0] for v in ESTACOES.values()])]
c["date"] = pd.to_datetime(c.date)
dup = c.duplicated(["geocode", "date"], keep=False)
b = pd.read_csv(PROCESSED / "sprint_base_validacao.csv", usecols=["geocode", "se", "api_temp"])
datas_api = c[~dup].rename(columns={"epiweek": "se"})
res, dd = [], []
for cod, (geo, nome) in ESTACOES.items():
    s = sem[sem.cod == cod].set_index("inicio_se").inmet
    x = c[(c.geocode == geo)]
    u = x[~x.duplicated("date", keep=False)].assign(inmet=lambda t: t.date.map(s)).merge(b[b.geocode == geo], left_on="epiweek", right_on="se", how="left")
    for ano, g in u.groupby(u.date.dt.year):
        g = g.dropna(subset=["inmet"])
        if len(g) < 20:
            continue
        h = g.dropna(subset=["api_temp"])
        res.append({
            "municipio": nome, "estacao": cod, "ano": ano, "semanas": len(g),
            "era5_eam_C": round((g.temp_med - g.inmet).abs().mean(), 2), "era5_vies_C": round((g.temp_med - g.inmet).mean(), 2), "era5_pearson": round(g.temp_med.corr(g.inmet), 3),
            "api_semanas": len(h), "api_eam_C": round((h.api_temp - h.inmet).abs().mean(), 2), "api_vies_C": round((h.api_temp - h.inmet).mean(), 2), "api_pearson": round(h.api_temp.corr(h.inmet), 3),
        })
    for data, g in x[x.duplicated("date", keep=False)].groupby("date"):
        if data not in s.index:
            continue
        p, q = g.temp_med.iloc[0], g.temp_med.iloc[1]
        dias = (pd.Timestamp(year=data.year, month=12, day=31) - data).days + 1
        dd.append({"municipio": nome, "date": data.date(), "dias_no_ano_antigo": dias, "primeira": p, "segunda": q, "ponderada": round((p * dias + q * (7 - dias)) / 7, 3), "inmet": round(s[data], 3)})
res = pd.DataFrame(res)
res.to_csv(OUT / "clima_inmet.csv", index=False)
print(res.to_string(index=False))
dd = pd.DataFrame(dd)
dd.to_csv(OUT / "clima_inmet_duplicatas.csv", index=False)
print(dd.to_string(index=False))
print("erro absoluto médio contra INMET", {k: round((dd[k] - dd.inmet).abs().mean(), 3) for k in ["primeira", "segunda", "ponderada"]})

# Quando a API muda de nível em relação ao ERA5?
v = pd.read_csv(PROCESSED / "sprint_base_validacao.csv", usecols=["municipio", "geocode", "se", "api_temp"])
cc = pd.read_csv(DIR / "climate.csv.gz", usecols=["date", "epiweek", "geocode", "temp_med"])
cc = cc[cc.geocode.isin(v.geocode.unique()) & ~cc.duplicated(["geocode", "date"], keep=False)]
m = v.merge(cc, left_on=["geocode", "se"], right_on=["geocode", "epiweek"]).dropna(subset=["api_temp"])
m["ano"] = m.se // 100
pv = m.assign(d=m.temp_med - m.api_temp).pivot_table(index="ano", columns="municipio", values="d", aggfunc="mean").round(2)
pv.to_csv(OUT / "clima_vies_por_ano.csv")
print("\nviés médio ERA5 do sprint menos API (°C)\n", pv.to_string())

# SE 01: a concentração vem de datas de sintomas no início de janeiro?
for ano in (2022, 2023, 2024):
    p = pd.read_parquet(PROCESSED / "sinan_ftp" / f"DENG_{ano}_municipios.parquet", columns=["ID_MN_RESI", "DT_SIN_PRI", "SEM_PRI"])
    p = p[p.ID_MN_RESI.isin(["354990", "261160"])]
    dt = pd.to_datetime(p.DT_SIN_PRI, format="%Y%m%d", errors="coerce")
    jan = dt[(dt.dt.month == 1) & (dt.dt.day <= 12) & (dt.dt.year == ano)]
    print(ano, "registros com sintomas nos dias 1 a 12 de janeiro:", jan.dt.day.value_counts().sort_index().to_dict())
