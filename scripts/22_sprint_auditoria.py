"""Auditoria do dataset do sprint: esquema, cobertura, qualidade, flags e células ERA5.

Saídas em outputs/sprint/: esquema.csv, cobertura.csv, qualidade_casos.csv, qualidade_clima.csv,
flags.csv, flags_por_ano.csv, celulas_era5.csv, celulas_era5_candidatos.csv, saltos_casos_candidatos.csv
"""
import os
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from common import OUTPUTS

DIR = Path(os.environ.get("SPRINT_DIR", "D:/poc-dados-data/raw/sprint")) / "extraido"
OUT = OUTPUTS / "sprint"
CANDIDATOS = {
    5208707: "Goiânia", 5300108: "Brasília", 3146107: "Ouro Preto", 3549904: "São José dos Campos",
    2611606: "Recife", 3304201: "Resende",
}
pd.set_option("display.width", 220, "display.max_columns", 40, "display.max_rows", 200)

tab = {}
for nome in ["dengue.csv.gz", "climate.csv.gz", "enso.csv.gz", "iod.csv.gz", "pdo.csv.gz",
             "environ_vars.csv.gz", "IBGE_POPTCU.csv.gz", "regic2018.csv"]:
    try:
        tab[nome] = pd.read_csv(DIR / nome)
    except UnicodeDecodeError:  # regic2018.csv não está em UTF-8
        tab[nome] = pd.read_csv(DIR / nome, encoding="latin-1")
        print("latin-1:", nome)

linhas = []
for nome, t in tab.items():
    for c in t.columns:
        linhas.append({
            "arquivo": nome, "coluna": c, "tipo": str(t[c].dtype), "linhas": len(t), "nulos": int(t[c].isna().sum()),
            "distintos": int(t[c].nunique()),
            "min": t[c].min() if t[c].dtype != object else None,
            "max": t[c].max() if t[c].dtype != object else None,
            "exemplo": t[c].dropna().iloc[0] if t[c].notna().any() else None,
        })
esq = pd.DataFrame(linhas)
con = duckdb.connect(str(DIR / "episcanner" / "episcanner.duckdb"), read_only=True)
for (tb,) in con.execute("show tables").fetchall():
    df = con.execute(f'select * from "{tb}"').df()
    tab[f"episcanner:{tb}"] = df
    for c in df.columns:
        esq.loc[len(esq)] = {
            "arquivo": f"episcanner:{tb}", "coluna": c, "tipo": str(df[c].dtype), "linhas": len(df),
            "nulos": int(df[c].isna().sum()), "distintos": int(df[c].astype(str).nunique()),
            "min": None, "max": None, "exemplo": df[c].dropna().iloc[0] if df[c].notna().any() else None,
        }
esq.to_csv(OUT / "esquema.csv", index=False)
print(esq.drop(columns=["exemplo"]).to_string(index=False))

# --- Casos
d = tab["dengue.csv.gz"].copy()
d["date"] = pd.to_datetime(d["date"])
semanas = sorted(d.epiweek.unique())
por_mun = d.groupby("geocode").epiweek.agg(["count", "min", "max"])
cob = {
    "municipios": d.geocode.nunique(), "ufs": d.uf.nunique(), "se_min": min(semanas), "se_max": max(semanas),
    "semanas_distintas": len(semanas), "linhas": len(d),
    "municipios_com_todas_semanas": int((por_mun["count"] == len(semanas)).sum()),
    "duplicatas_geocode_se": int(d.duplicated(["geocode", "epiweek"]).sum()),
    "casos_negativos": int((d.casos < 0).sum()), "casos_nulos": int(d.casos.isna().sum()),
    "casos_nao_inteiros": int((d.casos != d.casos.round()).sum()),
    "ano_diverge_de_epiweek": int((d.year != d.epiweek // 100).sum()),
    "date_nao_domingo": int((d.date.dt.dayofweek != 6).sum()),
    "colunas_rt_presentes": int({"Rt", "p_rt1"} <= set(d.columns)),
    "geocode_sem_populacao": len(set(d.geocode) - set(tab["IBGE_POPTCU.csv.gz"].MUNIC_RES)),
    "geocode_sem_environ": len(set(d.geocode) - set(tab["environ_vars.csv.gz"].geocode)),
}
# SE sequenciais: o intervalo de 7 dias entre datas consecutivas revela semanas faltantes
datas = pd.Series(sorted(d.date.unique()))
cob["saltos_de_data_diferentes_de_7_dias"] = int((datas.diff().dropna() != pd.Timedelta(days=7)).sum())
m = d.pivot_table(index="epiweek", values="casos", aggfunc="sum")
qual = d.groupby("year").agg(
    linhas=("casos", "size"), municipios=("geocode", "nunique"), semanas=("epiweek", "nunique"), casos=("casos", "sum"),
    municipios_com_caso=("casos", lambda s: int(0)), max_semana_municipio=("casos", "max"),
).reset_index()
qual["municipios_com_caso"] = qual.year.map(d[d.casos > 0].groupby("year").geocode.nunique())
qual.to_csv(OUT / "qualidade_casos.csv", index=False)
print("\nCOBERTURA CASOS", cob)
print(qual.to_string(index=False))

# Saltos nos candidatos: razão entre semanas consecutivas com pelo menos 50 casos em alguma delas
sal = []
for geo, nome in CANDIDATOS.items():
    s = d[d.geocode == geo].sort_values("epiweek")
    a, b = s.casos.shift(1), s.casos
    z = s.assign(anterior=a, razao=(b + 1) / (a + 1))
    z = z[(z.casos.clip(lower=0) + z.anterior.fillna(0)) >= 50]
    top = z.assign(mag=np.abs(np.log(z.razao))).nlargest(3, "mag")
    for _, r in top.iterrows():
        sal.append({"municipio": nome, "epiweek": r.epiweek, "anterior": int(r.anterior), "casos": int(r.casos), "razao": round(r.razao, 2)})
pd.DataFrame(sal).to_csv(OUT / "saltos_casos_candidatos.csv", index=False)
print(pd.DataFrame(sal).to_string(index=False))

# --- Flags
fl = []
for f in ["train_1", "train_2", "target_1", "target_2"]:
    v = d[d[f]]
    se = sorted(v.epiweek.unique())
    idx = [semanas.index(x) for x in se]
    fl.append({
        "flag": f, "tipo": str(d[f].dtype), "linhas_true": len(v), "se_min": min(se), "se_max": max(se), "semanas": len(se),
        "contigua": idx == list(range(idx[0], idx[-1] + 1)), "municipios": v.geocode.nunique(),
        "varia_entre_municipios": bool(d.groupby("epiweek")[f].nunique().gt(1).any()),
    })
fl = pd.DataFrame(fl)
fl.to_csv(OUT / "flags.csv", index=False)
print("\nFLAGS\n", fl.to_string(index=False))
por_se = d.groupby("epiweek")[["train_1", "train_2", "target_1", "target_2"]].first().astype(int)
trans = por_se[(por_se != por_se.shift()).any(axis=1)]
trans.to_csv(OUT / "flags_por_ano.csv")
print("Semanas em que alguma flag muda\n", trans.to_string())
print("Sobreposição", {(a, b): int((por_se[a] & por_se[b]).sum()) for a in por_se for b in por_se if a < b})

# --- Clima
c = tab["climate.csv.gz"].copy()
vars_c = [x for x in c.columns if x not in ("date", "epiweek", "geocode")]
cq = c[vars_c].describe().T[["count", "min", "mean", "max"]].round(3)
cq["nulos"] = c[vars_c].isna().sum()
cq.to_csv(OUT / "qualidade_clima.csv")
print("\nCLIMA", len(c), "linhas;", c.geocode.nunique(), "municípios; SE", c.epiweek.min(), c.epiweek.max())
print(cq.to_string())
print("duplicatas", c.duplicated(["geocode", "epiweek"]).sum(), "| semanas por município", c.groupby("geocode").size().describe()[["min", "max"]].to_dict())
print("temp_min>temp_med", int((c.temp_min > c.temp_med).sum()), "temp_med>temp_max", int((c.temp_med > c.temp_max).sum()),
      "| geocodes de casos sem clima", len(set(d.geocode) - set(c.geocode)))
tr = (c.temp_max - c.temp_min - c.thermal_range).abs()
print("|temp_max-temp_min-thermal_range| máx", round(tr.max(), 3), "média", round(tr.mean(), 3))

dup = c[c.duplicated(["geocode", "date"], keep=False)]
datas_dup = sorted(dup.date.unique())
cruza_ano = [x for x in sorted(c.date.unique())
             if pd.Timestamp(x).year != (pd.Timestamp(x) + pd.Timedelta(days=6)).year]
print("semanas duplicadas", datas_dup, "| semanas que cruzam o ano civil", cruza_ano, "| coincidem:", set(datas_dup) == set(cruza_ano[1:] if cruza_ano[0] < "2010" else cruza_ano))
print("linhas com rainy_days > 7:", int((c.rainy_days > 7).sum()), "| datas:", sorted(c[c.rainy_days > 7].date.unique())[:15])
print("precip_tot / precip_med: mediana", round((c.precip_tot / c.precip_med.where(c.precip_med > 0)).median(), 3))

# Células. A identidade exata mostra só parte do compartilhamento, porque a agregação por município
# não reproduz a grade; por isso medimos também a diferença absoluta média de temp_med (MAD, em °C).
u = c.drop_duplicates(["geocode", "date"]).pivot(index="date", columns="geocode", values="temp_med")
A = u.values.astype("float32")
cols = np.array(u.columns)
h = pd.Series(pd.util.hash_pandas_object(u.T.round(6), index=False).values, index=u.columns)
tamanho = h.groupby(h).transform("size")
viz_005 = np.zeros(len(cols), dtype=int)
viz_01 = np.zeros(len(cols), dtype=int)
for i in range(len(cols)):
    mad = np.abs(A - A[:, [i]]).mean(0)
    viz_005[i] = (mad < 0.05).sum() - 1
    viz_01[i] = (mad < 0.1).sum() - 1
resumo = {
    "municipios": len(cols), "grupos_identicos_distintos": h.nunique(), "em_grupo_identico": int((tamanho > 1).sum()),
    "maior_grupo_identico": int(tamanho.max()), "com_vizinho_mad_0_05": int((viz_005 > 0).sum()),
    "com_vizinho_mad_0_1": int((viz_01 > 0).sum()), "mediana_vizinhos_mad_0_1": float(np.median(viz_01)),
}
print("\nCÉLULAS", resumo)
pd.DataFrame([resumo]).to_csv(OUT / "celulas_era5.csv", index=False)
env = tab["environ_vars.csv.gz"].set_index("geocode")
out = []
for geo, nome in CANDIDATOS.items():
    i = np.where(cols == geo)[0][0]
    mad = np.abs(A - A[:, [i]]).mean(0)
    perto = [j for j in np.argsort(mad)[1:6]]
    out.append({
        "municipio": nome, "geocode": geo, "identicos": int(tamanho[geo]) - 1, "mad_lt_0_05": int((mad < 0.05).sum() - 1),
        "mad_lt_0_1": int((mad < 0.1).sum() - 1), "mad_lt_0_25": int((mad < 0.25).sum() - 1), "mad_lt_0_5": int((mad < 0.5).sum() - 1),
        "mais_proximos": "; ".join(f"{int(cols[j])} ({mad[j]:.3f})" for j in perto),
    })
out = pd.DataFrame(out)
out.to_csv(OUT / "celulas_era5_candidatos.csv", index=False)
print(out.to_string(index=False))

# --- Demais arquivos
pop = tab["IBGE_POPTCU.csv.gz"]
print("\nPOP", pop.ANO.min(), pop.ANO.max(), pop.MUNIC_RES.nunique(), pop[pop.MUNIC_RES.isin(CANDIDATOS) & (pop.ANO == 2021)].to_string(index=False))
print("ENV", tab["environ_vars.csv.gz"][tab["environ_vars.csv.gz"].geocode.isin(CANDIDATOS)].to_string(index=False))
print("REGIC colunas", list(tab["regic2018.csv"].columns), tab["regic2018.csv"].head(2).to_dict("records"))
print("municípios sem casos", sorted(set(c.geocode) - set(d.geocode)))
for n in ["enso.csv.gz", "iod.csv.gz", "pdo.csv.gz"]:
    print(n, tab[n].head(2).to_dict("records"), tab[n].iloc[:, 0].min(), tab[n].iloc[:, 0].max())
pd.DataFrame([cob]).T.rename(columns={0: "valor"}).to_csv(OUT / "cobertura.csv")
