"""Lê do zero os .dbc do SINAN (2014-2026) e agrega por município, SE e classificação.

Referência independente para auditar o sprint; não é entrada do modelo.
Leitura em blocos com numpy e checkpoint por arquivo: pode ser interrompida e retomada.
Não importa nada dos scripts antigos. Prováveis = CLASSI_FIN != 5. Grava só contagens.
Saídas:
  $REVAL_DIR/sinan_agg/agg_<ano>.parquet (antes D:/poc-dados-data/revalidacao) (arquivo, ibge6, se, classi, registros)
  saidas/i8_sinan_arquivos.csv, saidas/i8_classi_fin.csv, saidas/i8_campos.txt
"""
import hashlib
import json
import struct
from collections import Counter
from pathlib import Path

from caminhos import DATA_DIR, PESQUISA_DIR, RAW, REVAL_DIR, TMP_DIR, usar_pylib  # noqa: F401

import numpy as np
import pandas as pd
import pyreaddbc

RAW = RAW / "sinan_ftp"
TMP = TMP_DIR / "rev"
AGG = REVAL_DIR / "sinan_agg"
for d in (TMP, AGG):
    d.mkdir(parents=True, exist_ok=True)
OUT = Path(__file__).parent / "saidas"
QUATRO = [b"354990", b"314610", b"330420", b"261160"]  # municípios da afirmação sobre linhas idênticas (I8)
ESPACIAIS = ("BAIRRO", "LOGRAD", "CEP", "ENDER", "COORD", "LATI", "LONG", "DISTRIT", "GEO")
BLOCO = 300_000


def campos(dbf):
    with open(dbf, "rb") as f:
        h = f.read(32)
        n, hl, rl = struct.unpack("<IHH", h[4:12])
        out, off = {}, 1
        while True:
            d = f.read(32)
            if d[0] == 0x0D:
                break
            out[d[:11].split(b"\0")[0].decode("ascii")] = (off, d[16])
            off += d[16]
    return n, hl, rl, out


for dbc in sorted(RAW.glob("DENGBR*.dbc")):
    ano = 2000 + int(dbc.stem[-2:])
    chk = AGG / f"meta_{ano}.json"
    if chk.exists():
        continue
    dbf = TMP / f"{dbc.stem}.dbf"
    pyreaddbc.dbc2dbf(str(dbc), str(dbf))
    n, hl, rl, c = campos(dbf)
    tipo = np.dtype({
        "names": ["d", "res", "noti", "sem", "cls"],
        "formats": ["S1", "S6", "S6", f"S{c['SEM_PRI'][1]}", f"S{c['CLASSI_FIN'][1]}"],
        "offsets": [0, c["ID_MN_RESI"][0], c["ID_MUNICIP"][0], c["SEM_PRI"][0], c["CLASSI_FIN"][0]],
        "itemsize": rl,
    })
    cont, dup, apagados, reg4 = Counter(), Counter(), 0, 0
    with open(dbf, "rb") as f:
        f.seek(hl)
        for ini in range(0, n, BLOCO):
            buf = f.read(rl * min(BLOCO, n - ini))
            b = np.frombuffer(buf, dtype=tipo)
            ok = b["d"] != b"*"
            apagados += int((~ok).sum())
            quadro = pd.DataFrame({"r": b["res"][ok], "s": b["sem"][ok], "c": b["cls"][ok]})
            for (r, s, k), q in quadro.groupby(["r", "s", "c"]).size().items():
                cont[(r.decode("latin-1"), s.decode("latin-1").strip(), k.decode("latin-1").strip())] += int(q)
            sel = np.flatnonzero(np.isin(b["res"], QUATRO) | np.isin(b["noti"], QUATRO))
            reg4 += len(sel)
            for i in sel.tolist():
                dup[hashlib.md5(buf[i * rl:(i + 1) * rl]).digest()] += 1
            del b, buf, quadro
    g = pd.DataFrame([(ano, *k, v) for k, v in cont.items()], columns=["arquivo", "ibge6", "se", "classi", "registros"])
    g.to_parquet(AGG / f"agg_{ano}.parquet", index=False)
    meta = {"arquivo": ano, "registros_dbf": n, "apagados": apagados, "colunas": len(c), "bytes_dbf": dbf.stat().st_size,
            "colunas_espaciais": [k for k in c if any(p in k for p in ESPACIAIS)], "campos": list(c),
            "classi": g.groupby("classi").registros.sum().to_dict(), "registros_4_mun": reg4,
            "linhas_excedentes_4_mun": sum(v - 1 for v in dup.values())}
    dbf.unlink()
    chk.write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
    print({k: v for k, v in meta.items() if k != "campos"}, flush=True)

ms = [json.loads((AGG / f"meta_{a}.json").read_text(encoding="utf-8")) for a in range(2014, 2027)]
pd.DataFrame([{k: v for k, v in m.items() if k not in ("campos", "classi")} for m in ms]).to_csv(OUT / "i8_sinan_arquivos.csv", index=False)
pd.DataFrame([{"arquivo": m["arquivo"], **{f"classi_{k or 'vazio'}": v for k, v in m["classi"].items()}} for m in ms]).to_csv(OUT / "i8_classi_fin.csv", index=False)
(OUT / "i8_campos.txt").write_text("\n".join(f"{m['arquivo']}: {','.join(m['campos'])}" for m in ms), encoding="utf-8")
r = pd.concat(pd.read_parquet(AGG / f"agg_{a}.parquet") for a in range(2014, 2027))
print("total", r.registros.sum(), "prováveis", r[r.classi != "5"].registros.sum())
