"""Extração própria do SINAN-Dengue a partir do FTP oficial do DATASUS.

Para cada ano: baixa DENGBRaa.dbc (FINAIS ou PRELIM), descomprime para .dbf
(pyreaddbc) e filtra, sem carregar o Brasil inteiro em memória, os registros
cujo município de residência (ID_MN_RESI) OU de notificação (ID_MUNICIP) é um
dos municípios de interesse. Todas as colunas são preservadas como texto.

Uso:  python 04_sinan_ftp.py 2014 2015 ...   (padrão: 2014-2025)
Saída: data/processed/sinan_ftp/DENG_<ano>_municipios.parquet
       outputs/sinan/ftp_inventario.csv
"""
import json
import os
import struct
from collections import Counter
import sys
import time
from ftplib import FTP
from pathlib import Path

import pandas as pd
import pyreaddbc

from common import OUTPUTS, PROCESSED, RAW, TODOS_MUNICIPIOS, ibge6, log_manifest

FTP_HOST = "ftp.datasus.gov.br"
FTP_DIRS = ["/dissemin/publicos/SINAN/DADOS/FINAIS", "/dissemin/publicos/SINAN/DADOS/PRELIM"]
ALVOS = {ibge6(m["ibge7"]).encode() for m in TODOS_MUNICIPIOS.values()}
OUT = PROCESSED / "sinan_ftp"
OUT.mkdir(parents=True, exist_ok=True)
(OUTPUTS / "sinan").mkdir(parents=True, exist_ok=True)


def ftp_fetch(ano: int) -> tuple[Path, str, str]:
    nome = f"DENGBR{str(ano)[-2:]}.dbc"
    dest = RAW / "sinan_ftp" / nome
    dest.parent.mkdir(parents=True, exist_ok=True)
    ftp = FTP(FTP_HOST, timeout=120)
    ftp.login()
    for d in FTP_DIRS:
        ftp.cwd(d)
        lines = []
        ftp.retrlines("LIST", lines.append)
        info = [l for l in lines if l.split()[-1] == nome]
        if info:
            size = int(info[0].split()[2])
            data_ftp = " ".join(info[0].split()[:2])
            if not (dest.exists() and dest.stat().st_size == size):
                with open(dest, "wb") as f:
                    ftp.retrbinary(f"RETR {nome}", f.write, blocksize=1 << 20)
                log_manifest(f"ftp://{FTP_HOST}{d}/{nome}", dest)
            ftp.quit()
            return dest, d.rsplit("/", 1)[-1], data_ftp
    ftp.quit()
    raise FileNotFoundError(nome)


def filtra_dbf(dbf: Path) -> tuple[pd.DataFrame, int, list[str]]:
    """Lê o cabeçalho DBF e varre os registros como bytes de largura fixa."""
    with open(dbf, "rb") as f:
        hdr = f.read(32)
        n_rec, hdr_len, rec_len = struct.unpack("<IHH", hdr[4:12])
        fields, off = [], 1  # byte 0 de cada registro = flag de deleção
        while True:
            fd = f.read(32)
            if fd[0] == 0x0D:
                break
            name = fd[:11].split(b"\x00")[0].decode("ascii")
            length = fd[16]
            fields.append((name, off, length))
            off += length
        pos = {n: (o, l) for n, o, l in fields}
        o_res, l_res = pos["ID_MN_RESI"]
        o_not, l_not = pos["ID_MUNICIP"]
        o_cls, l_cls = pos["CLASSI_FIN"]
        classi_br = Counter()  # classificação final no Brasil inteiro (documenta ausência de descartados)
        f.seek(hdr_len)
        rows = []
        chunk_recs = 50_000
        lidos = 0
        while lidos < n_rec:
            buf = f.read(rec_len * min(chunk_recs, n_rec - lidos))
            if not buf:
                break
            k = len(buf) // rec_len
            for i in range(k):
                r = buf[i * rec_len:(i + 1) * rec_len]
                if r[0:1] == b"*":
                    continue
                classi_br[r[o_cls:o_cls + l_cls].strip()] += 1
                if r[o_res:o_res + 6] in ALVOS or r[o_not:o_not + 6] in ALVOS:
                    rows.append(r)
            lidos += k
    recs = [{n: r[o:o + l].decode("latin-1").strip() for n, o, l in fields} for r in rows]
    classi = {k.decode("latin-1") or "vazio": v for k, v in sorted(classi_br.items())}
    return pd.DataFrame(recs, columns=[n for n, _, _ in fields]), n_rec, [n for n, _, _ in fields], classi


if __name__ == "__main__":
    anos = [int(a) for a in sys.argv[1:]] or list(range(2014, 2026))
    inv_path = OUTPUTS / "sinan" / "ftp_inventario.csv"
    inv = pd.read_csv(inv_path).to_dict("records") if inv_path.exists() else []
    for ano in anos:
        t0 = time.time()
        dbc, pasta, data_ftp = ftp_fetch(ano)
        t_dl = time.time() - t0
        # O .dbf descomprimido de anos grandes (2024: ~6,5 mi registros) ocupa vários GB;
        # SINAN_TMP permite apontar para um disco com mais espaço livre.
        tmp_dir = Path(os.environ.get("SINAN_TMP", dbc.parent))
        tmp_dir.mkdir(parents=True, exist_ok=True)
        dbf = tmp_dir / dbc.with_suffix(".dbf").name
        pyreaddbc.dbc2dbf(str(dbc), str(dbf))
        df, n_rec, cols, classi = filtra_dbf(dbf)
        dbf.unlink()  # o .dbf descomprimido é grande; mantemos só o .dbc original
        df.to_parquet(OUT / f"DENG_{ano}_municipios.parquet", index=False)
        inv = [r for r in inv if r["ano"] != ano] + [{
            "ano": ano, "arquivo": dbc.name, "pasta_ftp": pasta, "data_arquivo_ftp": data_ftp,
            "bytes_dbc": dbc.stat().st_size, "registros_brasil": n_rec, "n_colunas": len(cols),
            "registros_municipios_alvo": len(df), "classi_fin_brasil": json.dumps(classi),
            "seg_download": round(t_dl, 1), "seg_total": round(time.time() - t0, 1),
        }]
        print(inv[-1], flush=True)
        pd.DataFrame(inv).sort_values("ano").to_csv(inv_path, index=False)
