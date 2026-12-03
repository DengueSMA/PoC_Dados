"""Prováveis do SINAN por município de NOTIFICAÇÃO e de RESIDÊNCIA, 2014-2023, em municípios de teste.

Hipótese a testar: o `casos` da API (e do sprint até 2019) conta pelo município de notificação.
Leitura em blocos, só das colunas necessárias; grava só contagens.
Saída: saidas/r14_notificacao_residencia.csv
"""
import struct
from pathlib import Path

from caminhos import DATA_DIR, PESQUISA_DIR, RAW, REVAL_DIR, TMP_DIR, usar_pylib  # noqa: F401

import numpy as np
import pandas as pd
import pyreaddbc

RAW = RAW / "sinan_ftp"
TMP = TMP_DIR / "rev"
TMP.mkdir(parents=True, exist_ok=True)
OUT = Path(__file__).parent / "saidas"
ALVO = {b"261160": "Recife", b"354990": "São José dos Campos", b"520870": "Goiânia", b"530010": "Brasília", b"330420": "Resende"}
linhas = []
for ano in range(2014, 2024):
    dbc = RAW / f"DENGBR{str(ano)[-2:]}.dbc"
    dbf = TMP / f"r14_{dbc.stem}.dbf"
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
        tipo = np.dtype({"names": ["res", "noti"], "formats": ["S6", "S6"], "offsets": [cp["ID_MN_RESI"][0], cp["ID_MUNICIP"][0]], "itemsize": rl})
        f.seek(hl)
        cont = {k: [0, 0, 0] for k in ALVO}
        for ini in range(0, n, 300_000):
            b = np.frombuffer(f.read(rl * min(300_000, n - ini)), dtype=tipo)
            for k in ALVO:
                r, t = b["res"] == k, b["noti"] == k
                cont[k][0] += int(r.sum())
                cont[k][1] += int(t.sum())
                cont[k][2] += int((r & t).sum())
    dbf.unlink()
    for k, nome in ALVO.items():
        linhas.append({"ano": ano, "municipio": nome, "por_residencia": cont[k][0], "por_notificacao": cont[k][1], "residentes_notificados_no_proprio": cont[k][2]})
    print(ano, {ALVO[k]: v for k, v in cont.items()}, flush=True)
t = pd.DataFrame(linhas)
t.to_csv(OUT / "r14_notificacao_residencia.csv", index=False)
