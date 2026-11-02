"""Baixa o dataset do Sprint de Dengue 2024 (Infodengue-Mosqlimate), confere o MD5
e extrai o zip, sem refazer o download se o arquivo já existir.

Zenodo: https://doi.org/10.5281/zenodo.13328231 (CC BY 4.0)
Saída: D:/poc-dados-data/raw/sprint (ou $SPRINT_DIR) e outputs/sprint/arquivos.csv
"""
import os
import zipfile
from pathlib import Path

import pandas as pd
import requests

from common import OUTPUTS, UA, md5

URL = "https://zenodo.org/api/records/13328231/files/infodengue_sprint_24-25.zip/content"
MD5_ESPERADO = "66ab6e5efe7566afca390f51a160310a"
DIR = Path(os.environ.get("SPRINT_DIR", "D:/poc-dados-data/raw/sprint"))
ZIP = DIR / "infodengue_sprint_24-25.zip"
EXTRAIDO = DIR / "extraido"
OUT = OUTPUTS / "sprint"

DIR.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)

if not ZIP.exists():
    parcial = ZIP.with_suffix(".parcial")
    with requests.get(URL, headers=UA, stream=True, timeout=120) as r:
        r.raise_for_status()
        with open(parcial, "wb") as f:
            for bloco in r.iter_content(1 << 20):
                f.write(bloco)
    parcial.rename(ZIP)

obtido = md5(ZIP)
print("md5", obtido, "OK" if obtido == MD5_ESPERADO else "DIVERGENTE")
if obtido != MD5_ESPERADO:
    raise SystemExit(f"MD5 divergente: esperado {MD5_ESPERADO}")

with zipfile.ZipFile(ZIP) as z:
    z.extractall(EXTRAIDO)
    arquivos = pd.DataFrame(
        [{"arquivo": i.filename, "bytes": i.file_size} for i in z.infolist() if not i.is_dir()]
    )
arquivos.to_csv(OUT / "arquivos.csv", index=False)
print(arquivos.to_string(index=False))
