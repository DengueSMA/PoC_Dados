"""Conjunto final consumido pelo simulador e pelo script de pontuação.

Uma linha por (município, SE), de 2014 a 2025, com os prováveis do SINAN como série principal, janelas do
protocolo IMDC e temperatura. O sprint entra só como referência (`casos_sprint_ref`) e fonte de clima.
Dicionário: docs/DICIONARIO_SPRINT.md.

Saídas em outputs/sprint/final/: casos_clima_semanal.csv, setores_censo2022.csv, metadados.json
"""
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

from common import OUTPUTS, PROCESSED

DIR = Path(os.environ.get("SPRINT_DIR", "D:/poc-dados-data/raw/sprint")) / "extraido"
OUT = OUTPUTS / "sprint" / "final"
OUT.mkdir(parents=True, exist_ok=True)
SNAP_SINAN = "2026-10-05"
CAND = {5208707: "Goiânia", 5300108: "Brasília", 3146107: "Ouro Preto", 3549904: "São José dos Campos", 2611606: "Recife"}
pd.set_option("display.width", 230, "display.max_columns", 40, "display.max_rows", 200)

base = pd.read_csv(PROCESSED / "sprint_base_validacao.csv")
SNAP_API = base.snapshot_api.iloc[0]
c = pd.read_csv(DIR / "climate.csv.gz", usecols=["date", "epiweek", "geocode", "temp_min", "temp_med", "temp_max"])
c = c[c.geocode.isin(CAND)].copy()
linhas = []
for geo, nome in CAND.items():
    x = c[c.geocode == geo].sort_values(["date"], kind="stable")
    t = []
    for data, g in x.groupby("date", sort=True):
        if len(g) == 1:
            t.append(g.iloc[0].to_dict() | {"era5_ponderado": False})
        else:
            # Semana que cruza o ano civil: duas linhas parciais, combinadas pelos dias em cada ano
            ini = pd.Timestamp(data)
            dias = (pd.Timestamp(year=ini.year, month=12, day=31) - ini).days + 1
            r = {k: (g[k].iloc[0] * dias + g[k].iloc[1] * (7 - dias)) / 7 for k in ["temp_min", "temp_med", "temp_max"]}
            t.append({"date": data, "epiweek": g.epiweek.iloc[0], "geocode": geo, **r, "era5_ponderado": True})
    t = pd.DataFrame(t).rename(columns={"epiweek": "se"})[["se", "date", "temp_min", "temp_med", "temp_max", "era5_ponderado"]]
    b = base[base.geocode == geo][["se", "sinan", "sprint", "api_temp", "api_casprov", "api_casos"]]
    m = b.merge(t, on="se", how="left")
    m.insert(0, "municipio", nome)
    m.insert(1, "geocode", geo)
    linhas.append(m)
f = pd.concat(linhas, ignore_index=True).sort_values(["geocode", "se"])

semana = f.se % 100
ano = f.se // 100
d = pd.DataFrame({
    "municipio": f.municipio, "geocode": f.geocode, "se": f.se, "ano_epi": ano, "semana_epi": semana,
    "temporada_imdc": np.where(semana >= 41, ano + 1, ano),
    "casos_provaveis": f.sinan.astype(int),
    "treino_t2023": f.se <= 202225, "alvo_t2023": f.se.between(202241, 202340),
    "treino_t2024": f.se <= 202325, "alvo_t2024_principal": f.se.between(202341, 202423), "alvo_t2024_extensao": f.se.between(202341, 202440),
    "temp_med_c": f.temp_med.where(f.temp_med.notna(), f.api_temp).round(3),
    "fonte_temp": np.select([f.temp_med.notna() & f.era5_ponderado.eq(True), f.temp_med.notna(), f.api_temp.notna()],
                            ["era5_sprint_ponderado", "era5_sprint", "api_infodengue"], default=""),
    "temp_min_c": f.temp_min.round(3), "temp_max_c": f.temp_max.round(3),
    "casos_sprint_ref": f.sprint.astype("Int64"),
    "regime_sprint": np.select([f.sprint.isna(), f.se <= 201953, f.se <= 202353], ["sem_dado", "notificacoes", "casprov"], default="retrato_2024"),
    "api_casprov_ref": f.api_casprov.astype("Int64"), "api_casos_ref": f.api_casos.astype("Int64"),
    "snapshot_sinan": SNAP_SINAN, "snapshot_api": SNAP_API,
})
assert not d.duplicated(["geocode", "se"]).any()
assert d.groupby("geocode").size().eq(627).all()
d.to_csv(OUT / "casos_clima_semanal.csv", index=False)

s = pd.read_csv(PROCESSED / "sprint_setores_candidatos.csv", dtype=str).rename(columns={"v0001": "pessoas", "v0002": "domicilios_total", "v0007": "domicilios_part_ocupados", "CD_MUN": "geocode", "CD_SETOR": "cd_setor"})
s.to_csv(OUT / "setores_censo2022.csv", index=False)
meta = {
    "gerado_por": "scripts/27_sprint_conjunto_final.py", "snapshot_sinan": SNAP_SINAN, "snapshot_api_infodengue": SNAP_API,
    "sprint": {"doi": "10.5281/zenodo.13328231", "md5": "66ab6e5efe7566afca390f51a160310a"},
    "censo": "Agregados_por_setores_basico_BR_20260520.zip",
    "protocolo": {"t2023": "treino até SE 25/2022; alvo SE 41/2022 a SE 40/2023", "t2024_principal": "treino até SE 25/2023; alvo SE 41/2023 a SE 23/2024",
                  "t2024_extensao": "treino até SE 25/2023; alvo SE 41/2023 a SE 40/2024"},
}
(OUT / "metadados.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

print("linhas", len(d), "| setores", len(s), "| semanas sem temperatura:\n", d[d.fonte_temp == ""].groupby("municipio").size().to_string())
print(d.groupby(["municipio", "fonte_temp"]).size().unstack(fill_value=0).to_string())
t = []
for rot, col in {"t2023": "alvo_t2023", "t2024_principal": "alvo_t2024_principal", "t2024_extensao": "alvo_t2024_extensao"}.items():
    g = d[d[col]].groupby("municipio", sort=False)
    r = g[["casos_provaveis", "casos_sprint_ref", "api_casprov_ref", "api_casos_ref"]].sum().astype(int).reset_index()
    r["semanas"] = g.size().values
    r["semanas_sem_temp"] = g.fonte_temp.apply(lambda x: (x == "").sum()).values
    r.insert(1, "alvo", rot)
    t.append(r)
t = pd.concat(t).assign(snapshot_sinan=SNAP_SINAN)
t.to_csv(OUTPUTS / "sprint" / "candidatos_alvos_fontes.csv", index=False)
print(t.drop(columns="snapshot_sinan").to_string(index=False))
g = d[(d.geocode == 5208707) & d.se.isin([202151, 202152, 202201, 202202, 202251, 202252, 202301, 202302, 202351, 202352, 202401, 202402])]
print(g[["se", "casos_provaveis", "casos_sprint_ref", "api_casprov_ref"]].to_string(index=False))
