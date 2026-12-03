"""Prováveis do SINAN por município, SE de sintomas e semana de digitação, para os candidatos.

Serve para separar, em 2024, o atraso de notificação (registros digitados depois do corte do sprint)
do que resta sem explicação. Usa os .dbc já baixados (snapshot de 05/10/2026), sem novo download.
Só grava contagens agregadas: nenhuma linha individual sai deste script.

Saída: data/processed/sinan_digitacao_candidatos.parquet (fora do git)
"""
import importlib.util
import os
from pathlib import Path

import pandas as pd
import pyreaddbc

from common import PROCESSED, RAW, SINAN_TMP

spec = importlib.util.spec_from_file_location("s04", Path(__file__).with_name("04_sinan_ftp.py"))
s04 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s04)
ALVOS = {"520870", "530010", "314610", "354990", "261160", "330420"}
s04.ALVOS = {a.encode() for a in ALVOS}

TMP = SINAN_TMP  # antes: padrão D:/poc-dados-data/tmp
TMP.mkdir(parents=True, exist_ok=True)
partes = []
for ano in (2022, 2023, 2024, 2025):
    dbc = RAW / "sinan_ftp" / f"DENGBR{str(ano)[-2:]}.dbc"
    dbf = TMP / dbc.with_suffix(".dbf").name
    pyreaddbc.dbc2dbf(str(dbc), str(dbf))
    df, *_ = s04.filtra_dbf(dbf)
    dbf.unlink()
    df = df[df.ID_MN_RESI.isin(ALVOS)]
    dig = pd.to_datetime(df.DT_DIGITA, format="%Y%m%d", errors="coerce")
    enc = pd.to_datetime(df.DT_ENCERRA, format="%Y%m%d", errors="coerce")
    t = pd.DataFrame({
        "ibge6": df.ID_MN_RESI, "se_sintomas": pd.to_numeric(df.SEM_PRI, errors="coerce"),
        "semana_digitacao": dig - pd.to_timedelta((dig.dt.dayofweek + 1) % 7, unit="D"),
        "semana_encerramento": enc - pd.to_timedelta((enc.dt.dayofweek + 1) % 7, unit="D"),
        "classi_fin": df.CLASSI_FIN.replace("", "vazio"), "arquivo": ano,
    })
    g = t.groupby(["ibge6", "se_sintomas", "semana_digitacao", "semana_encerramento", "classi_fin", "arquivo"], dropna=False).size().rename("registros").reset_index()
    partes.append(g)
    print(ano, len(df), "registros;", "DT_DIGITA vazio:", int(dig.isna().sum()), "; DT_ENCERRA vazio:", int(enc.isna().sum()),
          "; DT_DIGITA", dig.min(), dig.max(), flush=True)
r = pd.concat(partes, ignore_index=True)
r.to_parquet(PROCESSED / "sinan_digitacao_candidatos.parquet", index=False)
print(r.groupby("ibge6").registros.sum())
