"""CNES: ID_MUNICIP do SINAN é o município da unidade de saúde que notificou?

Cruza ID_UNIDADE (código CNES da unidade notificadora) dos registros de 2019 e 2023 com o município da
unidade no cadastro CNES (arquivos ST de dezembro, PE e GO). Mede também, em Recife e Goiânia, quanto das
notificações feitas no município é de não residentes. Só contagens.
Saídas: saidas/r15_cnes.csv, saidas/r15_cnes_downloads.jsonl
"""
import datetime as dt
import hashlib
import json
import struct
from ftplib import FTP
from pathlib import Path

from caminhos import DATA_DIR, PESQUISA_DIR, RAW, REVAL_DIR, TMP_DIR, usar_pylib  # noqa: F401

import numpy as np
import pandas as pd
import pyreaddbc

RAW = RAW / "sinan_ftp"
CN = REVAL_DIR / "cnes"
TMP = TMP_DIR / "rev"
OUT = Path(__file__).parent / "saidas"
for d in (CN, TMP):
    d.mkdir(parents=True, exist_ok=True)
ALVO = {"261160": "Recife", "520870": "Goiânia"}


def le_dbf(dbf, cols):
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
    tipo = np.dtype({"names": cols, "formats": [f"S{cp[c][1]}" for c in cols], "offsets": [cp[c][0] for c in cols], "itemsize": rl})
    m = np.memmap(dbf, dtype=tipo, mode="r", offset=hl, shape=(n,))
    return m


log = []
f = FTP("ftp.datasus.gov.br", timeout=300)
f.login()
f.cwd("/dissemin/publicos/CNES/200508_/Dados/ST")
cnes = []
for arq in ["STPE1912.dbc", "STGO1912.dbc", "STPE2312.dbc", "STGO2312.dbc"]:
    p = CN / arq
    if not p.exists():
        with open(p, "wb") as o:
            f.retrbinary(f"RETR {arq}", o.write, blocksize=1 << 20)
    log.append({"url": f"ftp://ftp.datasus.gov.br/dissemin/publicos/CNES/200508_/Dados/ST/{arq}", "bytes": p.stat().st_size,
                "md5": hashlib.md5(p.read_bytes()).hexdigest(), "baixado_em": dt.datetime.now().isoformat(timespec="minutes")})
    dbf = TMP / arq.replace(".dbc", ".dbf")
    pyreaddbc.dbc2dbf(str(p), str(dbf))
    m = le_dbf(dbf, ["CNES", "CODUFMUN"])
    cnes.append(pd.DataFrame({"cnes": np.char.decode(m["CNES"]).astype(str), "mun_unidade": np.char.decode(m["CODUFMUN"]).astype(str), "ano": 2000 + int(arq[4:6])}))
    del m
    dbf.unlink()
f.quit()
(OUT / "r15_cnes_downloads.jsonl").write_text("\n".join(json.dumps(x) for x in log), encoding="utf-8")
cnes = pd.concat(cnes).drop_duplicates(["cnes", "ano"])

linhas = []
for ano in (2019, 2023):
    dbc = RAW / f"DENGBR{str(ano)[-2:]}.dbc"
    dbf = TMP / f"r15_{dbc.stem}.dbf"
    pyreaddbc.dbc2dbf(str(dbc), str(dbf))
    m = le_dbf(dbf, ["ID_MUNICIP", "ID_MN_RESI", "ID_UNIDADE"])
    sel = np.isin(m["ID_MUNICIP"], [k.encode() for k in ALVO]) | np.isin(m["ID_MN_RESI"], [k.encode() for k in ALVO])
    d = pd.DataFrame({k: np.char.decode(m[k][sel]).astype(str) for k in ["ID_MUNICIP", "ID_MN_RESI", "ID_UNIDADE"]})
    del m
    dbf.unlink()
    d["ID_UNIDADE"] = d.ID_UNIDADE.str.strip().str.zfill(7)
    d = d.merge(cnes[cnes.ano == ano], left_on="ID_UNIDADE", right_on="cnes", how="left")
    for cod, nome in ALVO.items():
        no = d[d.ID_MUNICIP == cod]
        achou = no[no.mun_unidade.notna()]
        res = d[d.ID_MN_RESI == cod]
        linhas.append({
            "ano": ano, "municipio": nome, "notificados_no_municipio": len(no),
            "unidade_achada_no_cnes_pct": round(100 * len(achou) / max(len(no), 1), 1),
            "unidade_no_mesmo_municipio_pct": round(100 * (achou.mun_unidade == cod).mean(), 2) if len(achou) else None,
            "notificados_nao_residentes": int((no.ID_MN_RESI != cod).sum()),
            "pct_nao_residentes": round(100 * (no.ID_MN_RESI != cod).mean(), 1),
            "residentes_total": len(res), "residentes_notificados_fora": int((res.ID_MUNICIP != cod).sum()),
            "registros_dbf_prov": "todos são prováveis (arquivo público sem descartados)",
        })
t = pd.DataFrame(linhas)
t.to_csv(OUT / "r15_cnes.csv", index=False)
print(t.drop(columns="registros_dbf_prov").to_string(index=False))
