"""Baixa os anos do INMET autorizados para a revalidação, sem tocar nos arquivos anteriores."""
import datetime as dt
import hashlib
import json
from pathlib import Path

from caminhos import DATA_DIR, PESQUISA_DIR, RAW, REVAL_DIR, TMP_DIR, usar_pylib  # noqa: F401

import requests

DEST = REVAL_DIR / "inmet"
LOG = Path(__file__).parent / "saidas" / "inmet_downloads.jsonl"
with open(LOG, "a", encoding="utf-8") as saida:
    for ano in (2014, 2016, 2017, 2019, 2020, 2022):
        arq = DEST / f"{ano}.zip"
        url = f"https://portal.inmet.gov.br/uploads/dadoshistoricos/{ano}.zip"
        if not arq.exists():
            with requests.get(url, stream=True, timeout=300) as r:
                r.raise_for_status()
                with open(arq.with_suffix(".parcial"), "wb") as f:
                    for b in r.iter_content(1 << 20):
                        f.write(b)
            arq.with_suffix(".parcial").rename(arq)
        h = hashlib.md5(arq.read_bytes()).hexdigest()
        linha = {"url": url, "arquivo": str(arq), "bytes": arq.stat().st_size, "md5": h, "baixado_em": dt.datetime.now(dt.timezone.utc).isoformat()}
        saida.write(json.dumps(linha) + "\n")
        print(linha)
