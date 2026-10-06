"""Contagem nacional do SINAN-Dengue por município de residência x semana de
início de sintomas (2014-2025), para a triagem de municípios (tarefa 4 ampliada).

Reaproveita os .dbc baixados por 04_sinan_ftp.py, descomprime em SINAN_TMP e
varre os registros em blocos com numpy, lendo só ID_MN_RESI, SEM_PRI e
CLASSI_FIN. Nenhum dado individual é gravado: só contagens agregadas.

Saída: data/processed/sinan_nacional_mun_se.parquet
       (ibge6, se_codigo, provaveis, confirmados)
"""
import os
import struct
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import pyreaddbc

from common import PROCESSED, RAW

ANOS = [int(a) for a in sys.argv[1:]] or list(range(2014, 2026))
TMP = Path(os.environ.get("SINAN_TMP", RAW / "sinan_ftp"))
TMP.mkdir(parents=True, exist_ok=True)
CONF = {b"10", b"11", b"12", b"1", b"2", b"3", b"4"}


def campos(f):
    hdr = f.read(32)
    n_rec, hdr_len, rec_len = struct.unpack("<IHH", hdr[4:12])
    pos, off = {}, 1
    while True:
        fd = f.read(32)
        if fd[0] == 0x0D:
            break
        pos[fd[:11].split(b"\x00")[0].decode("ascii")] = (off, fd[16])
        off += fd[16]
    return n_rec, hdr_len, rec_len, pos


def conta(dbf: Path) -> pd.DataFrame:
    partes = []
    with open(dbf, "rb") as f:
        n_rec, hdr_len, rec_len, pos = campos(f)
        f.seek(hdr_len)
        (o_m, l_m), (o_s, l_s), (o_c, l_c) = pos["ID_MN_RESI"], pos["SEM_PRI"], pos["CLASSI_FIN"]
        lidos, bloco = 0, 400_000
        while lidos < n_rec:
            k = min(bloco, n_rec - lidos)
            buf = f.read(rec_len * k)
            k = len(buf) // rec_len
            a = np.frombuffer(buf[: k * rec_len], dtype=np.uint8).reshape(k, rec_len)
            vivo = a[:, 0] != ord("*")
            mun = a[vivo, o_m:o_m + 6].copy().view("S6").ravel()
            se = a[vivo, o_s:o_s + l_s].copy().view(f"S{l_s}").ravel()
            cls = np.char.strip(a[vivo, o_c:o_c + l_c].copy().view(f"S{l_c}").ravel())
            conf = np.isin(cls, list(CONF))
            df = pd.DataFrame({"ibge6": mun, "se": se, "conf": conf})
            partes.append(df.groupby(["ibge6", "se"]).agg(provaveis=("conf", "size"), confirmados=("conf", "sum")))
            lidos += k
    out = pd.concat(partes).groupby(level=[0, 1]).sum().reset_index()
    out["ibge6"] = out.ibge6.str.decode("ascii").str.strip()
    out["se_codigo"] = pd.to_numeric(out.se.str.decode("ascii").str.strip(), errors="coerce")
    return out.drop(columns="se")


todos = []
for ano in ANOS:
    t0 = time.time()
    dbc = RAW / "sinan_ftp" / f"DENGBR{str(ano)[-2:]}.dbc"
    dbf = TMP / dbc.with_suffix(".dbf").name
    pyreaddbc.dbc2dbf(str(dbc), str(dbf))
    c = conta(dbf)
    dbf.unlink()
    todos.append(c)
    print(ano, len(c), int(c.provaveis.sum()), f"{time.time() - t0:.0f}s", flush=True)

res = pd.concat(todos).groupby(["ibge6", "se_codigo"], as_index=False)[["provaveis", "confirmados"]].sum()
res.to_parquet(PROCESSED / "sinan_nacional_mun_se.parquet", index=False)
print(res.shape, res.provaveis.sum())
