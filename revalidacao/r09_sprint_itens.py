"""S2, S3, S11, S18 e S20, mais a checagem de lacunas por UF e ano nos estados do IMDC.

Lê o sprint direto do zip, o SINAN do agregado do r03 e a API dos arquivos brutos.
Não importa scripts antigos. Os arquivos de outputs/sprint/final/ entram só como objeto de teste (S20).
SINAN: snapshot de 05/10/2026. API: 02/11/2026.
"""
import gzip
import io
import zipfile
from pathlib import Path

from caminhos import DATA_DIR, PESQUISA_DIR, RAW, REVAL_DIR, TMP_DIR, usar_pylib  # noqa: F401

import numpy as np
import pandas as pd

Z = RAW / "sprint/infodengue_sprint_24-25.zip"
AGG = REVAL_DIR / "sinan_agg"
API = RAW / "infodengue_snapshots/2026-11-02"
CENSO = RAW / "ibge/Agregados_por_setores_basico_BR_20260520.zip"
FINAL = Path(__file__).parents[1] / "outputs" / "sprint" / "final"
OUT = Path(__file__).parent / "saidas"
MUN = {5208707: "Goiânia", 5300108: "Brasília", 3146107: "Ouro Preto", 3549904: "São José dos Campos", 2611606: "Recife", 3304201: "Resende"}
IMDC = ["AM", "CE", "GO", "MG", "PR"]
pd.set_option("display.width", 220, "display.max_columns", 40, "display.max_rows", 200)


def le_zip(nome, **kw):
    with zipfile.ZipFile(Z) as z:
        return pd.read_csv(io.BytesIO(gzip.decompress(z.read(nome))), **kw)


d = le_zip("dengue.csv.gz", usecols=["epiweek", "geocode", "casos", "uf", "date"])
s2 = {"linhas": len(d), "municipios": d.geocode.nunique(), "ufs": d.uf.nunique(), "se_min": d.epiweek.min(), "se_max": d.epiweek.max(), "semanas": d.epiweek.nunique(),
      "nulos": int(d.casos.isna().sum()), "negativos": int((d.casos < 0).sum()), "duplicatas": int(d.duplicated(["geocode", "epiweek"]).sum()),
      "mun_com_todas_semanas": int((d.groupby("geocode").size() == d.epiweek.nunique()).sum())}
print("S2", s2)
c = le_zip("climate.csv.gz", usecols=["date", "epiweek", "geocode", "temp_med"])
s3 = {"linhas": len(c), "municipios": c.geocode.nunique(), "se_min": c.epiweek.min(), "se_max": c.epiweek.max(), "duplicatas_geocode_date": int(c.duplicated(["geocode", "date"]).sum())}
print("S3", s3)
pd.DataFrame([{"item": "S2", **s2}, {"item": "S3", **s3}]).to_csv(OUT / "s2_s3.csv", index=False)

sn = pd.concat(pd.read_parquet(AGG / f"agg_{a}.parquet") for a in range(2014, 2027))
sn["se"] = pd.to_numeric(sn.se, errors="coerce")
sn = sn[(sn.classi != "5") & sn.se.notna()]
sn["se"] = sn.se.astype(int)
sem = sn.groupby(["ibge6", "se"]).registros.sum().rename("sinan").reset_index()
print("SINAN total 2014-2025 por SE", int(sem[sem.se.between(201401, 202553)].sinan.sum()))

# S11: sprint × SINAN por período
ls = []
for geo, nome in MUN.items():
    x = d[d.geocode == geo][["epiweek", "casos"]].rename(columns={"epiweek": "se"})
    x = x[x.se >= 201401].merge(sem[sem.ibge6 == str(geo)[:6]][["se", "sinan"]], on="se", how="left").fillna({"sinan": 0})
    for rot, (i, f) in {"2014-2019": (201401, 201953), "2020-2023": (202001, 202353), "2024": (202401, 202423)}.items():
        h = x[x.se.between(i, f)]
        ls.append({"municipio": nome, "periodo": rot, "semanas": len(h), "sprint": int(h.casos.sum()), "sinan": int(h.sinan.sum()), "razao": round(h.casos.sum() / h.sinan.sum(), 3), "pearson": round(h.casos.corr(h.sinan), 4)})
s11 = pd.DataFrame(ls).assign(snapshot_sinan="2026-10-05")
s11.to_csv(OUT / "s11_periodos.csv", index=False)
print(s11.drop(columns="snapshot_sinan").to_string(index=False))

# S18: temporadas e critério de sinal claro
z = zipfile.ZipFile(CENSO)
a = pd.read_csv(io.BytesIO(z.read([n for n in z.namelist() if n.lower().endswith(".csv")][0])), sep=";", dtype=str, encoding="latin-1", usecols=lambda k: k.upper() in ("CD_MUN", "V0001"))
a.columns = [k.upper() for k in a.columns]
pop = pd.to_numeric(a.V0001, errors="coerce").groupby(a.CD_MUN).sum()
ls = []
for geo, nome in MUN.items():
    if geo == 3304201:
        continue
    y = sem[sem.ibge6 == str(geo)[:6]].set_index("se").sinan
    for rot, (i, f) in {"t2023": (202241, 202340), "t2024_SE23": (202341, 202423), "t2024_SE40": (202341, 202440)}.items():
        h = y[(y.index >= i) & (y.index <= f)]
        inc = 1e5 * h.sum() / pop[str(geo)]
        ls.append({"municipio": nome, "temporada": rot, "provaveis": int(h.sum()), "incidencia": round(inc, 1), "pico": int(h.max()), "se_pico": int(h.idxmax()), "sinal_claro": bool(inc > 300 and h.max() >= 20)})
    z14 = y[(y.index >= 201401) & (y.index <= 202553)]
    ls.append({"municipio": nome, "temporada": "semanas_sem_registro_pct_2014_2025", "provaveis": round(100 * (1 - (z14 > 0).sum() / 627), 1)})
s18 = pd.DataFrame(ls).assign(snapshot_sinan="2026-10-05")
s18.to_csv(OUT / "s18_candidatos.csv", index=False)
print(s18.drop(columns="snapshot_sinan").to_string(index=False))

# S20: conjunto final como objeto de teste
f = pd.read_csv(FINAL / "casos_clima_semanal.csv")
s = pd.read_csv(FINAL / "setores_censo2022.csv", dtype=str)
res = {"linhas": len(f), "setores": len(s), "duplicatas": int(f.duplicated(["geocode", "se"]).sum()), "semanas_por_mun": f.groupby("geocode").size().unique().tolist()}
j = f.merge(sem.assign(geocode=lambda t: t.ibge6.str.ljust(6)).assign(geo6=lambda t: t.ibge6)[["geo6", "se", "sinan"]], left_on=[f.geocode.astype(str).str[:6], "se"], right_on=["geo6", "se"], how="left").fillna({"sinan": 0})
res["semanas_casos_diferentes_do_sinan"] = int((j.casos_provaveis != j.sinan).sum())
sp = f.merge(d[["geocode", "epiweek", "casos"]], left_on=["geocode", "se"], right_on=["geocode", "epiweek"], how="left")
res["casos_sprint_ref_diferente"] = int((sp.casos_sprint_ref.notna() & (sp.casos_sprint_ref != sp.casos)).sum())
cu = c[~c.duplicated(["geocode", "date"], keep=False)]
tp = f[f.fonte_temp == "era5_sprint"].merge(cu[cu.geocode.isin(MUN)], left_on=["geocode", "se"], right_on=["geocode", "epiweek"], how="left")
res["semanas_era5_sem_par"] = int(tp.temp_med.isna().sum())
res["max_dif_temp_era5"] = float((tp.temp_med_c - tp.temp_med).abs().max())
res["janelas_ok"] = bool(((f.se <= 202225) == f.treino_t2023).all() and ((f.se <= 202325) == f.treino_t2024).all() and f.se.between(202241, 202340).eq(f.alvo_t2023).all() and f.se.between(202341, 202423).eq(f.alvo_t2024_principal).all() and f.se.between(202341, 202440).eq(f.alvo_t2024_extensao).all())
res["semanas_alvo_t2024"] = int(f[f.geocode == 5208707].alvo_t2024_principal.sum())
res["fonte_temp"] = f.fonte_temp.value_counts().to_dict()
pd.Series(res).to_csv(OUT / "s20_final.csv", header=["valor"])
print("S20", res)

# Lacunas: sprint × SINAN por UF e ano, nos estados do IMDC e no ES (referência)
mapa = d.drop_duplicates("geocode").assign(ibge6=lambda t: (t.geocode // 10).astype(str)).set_index("ibge6").uf
por = sem.assign(uf=sem.ibge6.map(mapa), ano=sem.se // 100).dropna(subset=["uf"])
sp_uf = d[d.epiweek >= 201401].assign(ano=lambda t: t.epiweek // 100).groupby(["uf", "ano"]).casos.sum().rename("sprint")
sp_zero = d[d.epiweek >= 201401].groupby(["uf", "epiweek"]).casos.sum().rename("c").reset_index()
sp_zero = sp_zero[sp_zero.c == 0].assign(ano=lambda t: t.epiweek // 100).groupby(["uf", "ano"]).size().rename("semanas_uf_zeradas")
t = por[por.se <= 202423].groupby(["uf", "ano"]).sinan.sum().to_frame().join(sp_uf).join(sp_zero).fillna({"semanas_uf_zeradas": 0})
t["razao"] = (t.sprint / t.sinan).round(3)
t = t.reset_index()
t[t.uf.isin(IMDC + ["ES"])].assign(snapshot_sinan="2026-10-05").to_csv(OUT / "lacunas_uf_ano.csv", index=False)
print(t[t.uf.isin(IMDC)].pivot(index="ano", columns="uf", values="razao").to_string())
print(t[t.uf.isin(IMDC)].pivot(index="ano", columns="uf", values="semanas_uf_zeradas").astype(int).to_string())
print("UFs com razão abaixo de 0,5 em algum ano de 2020 a 2023:", t[t.ano.between(2020, 2023) & (t.razao < 0.5)][["uf", "ano", "sprint", "sinan", "razao"]].to_dict("records"))
