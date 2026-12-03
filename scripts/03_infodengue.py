"""Baixa a série semanal do InfoDengue (API pública /api/alertcity) para os
três municípios de Moreira et al., 2010-2026, em CSV.

Documentação: https://info.dengue.mat.br/services/api
Saída: data/raw/infodengue/<municipio>_<data>.csv e data/processed/infodengue_<municipio>.csv
"""
import datetime as dt

import pandas as pd

from common import PROCESSED, RAW, TODOS_MUNICIPIOS, download

BASE = "https://info.dengue.mat.br/api/alertcity"
hoje = dt.date.today().isoformat()

for mun, m in TODOS_MUNICIPIOS.items():
    params = dict(geocode=m["ibge7"], disease="dengue", format="csv",
                  ew_start=1, ew_end=53, ey_start=2010, ey_end=2026)
    dest = RAW / "infodengue" / f"{mun}_{hoje}.csv"
    download(BASE, dest, params=params)
    df = pd.read_csv(dest)
    df = df.sort_values("SE").reset_index(drop=True)
    df.insert(0, "geocode", m["ibge7"])
    df["ano"] = df.SE // 100
    df["se"] = df.SE % 100
    df.to_csv(PROCESSED / f"infodengue_{mun}.csv", index=False)
    print(mun, df.shape, df.SE.min(), df.SE.max(), "versao_modelo:", df.versao_modelo.unique()[:3])
    print("   nulos:", {c: int(v) for c, v in df.isna().sum().items() if v})
