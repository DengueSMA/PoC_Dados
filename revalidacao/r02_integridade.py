"""Integridade: MD5, tamanho e data de todo arquivo bruto, comparados com manifest.jsonl.

Não usa common.py nem nenhum script antigo. Saída: saidas/integridade_brutos.csv
"""
import datetime as dt
import hashlib
import json
from pathlib import Path

from caminhos import DATA_DIR, PESQUISA_DIR, RAW, REVAL_DIR, TMP_DIR, usar_pylib  # noqa: F401

import pandas as pd

RAIZ = DATA_DIR
SAIDA = Path(__file__).parent / "saidas"
man = {}
for l in (RAIZ / "raw" / "manifest.jsonl").read_text(encoding="utf-8").splitlines():
    r = json.loads(l)
    man[r["arquivo"].replace("data/raw/", "").replace("\\", "/")] = r  # a última ocorrência vale
linhas = []
for p in sorted(x for x in RAIZ.rglob("*") if x.is_file() and "/tmp/" not in x.as_posix() and "/cego/" not in x.as_posix() and "/extraido/" not in x.as_posix()):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    rel = p.relative_to(RAIZ / "raw").as_posix() if (RAIZ / "raw") in p.parents else p.relative_to(RAIZ).as_posix()
    m = man.get(rel)
    linhas.append({
        "arquivo": rel, "bytes": p.stat().st_size, "md5": h.hexdigest(),
        "modificado": dt.datetime.fromtimestamp(p.stat().st_mtime).isoformat(timespec="seconds"),
        "no_manifesto": bool(m), "md5_manifesto_confere": (m["md5"] == h.hexdigest()) if m else None,
        "bytes_manifesto_confere": (m["bytes"] == p.stat().st_size) if m else None,
        "origem": m["url"] if m else "", "baixado_em": m["baixado_em"] if m else "",
    })
t = pd.DataFrame(linhas)
t.to_csv(SAIDA / "integridade_brutos.csv", index=False)
t["pasta"] = t.arquivo.str.split("/").str[:2].str.join("/").where(t.arquivo.str.count("/") > 1, t.arquivo.str.split("/").str[0])
print(t.groupby("pasta").agg(arquivos=("arquivo", "size"), mb=("bytes", lambda s: round(s.sum() / 1e6, 1)), no_manifesto=("no_manifesto", "sum"), md5_ok=("md5_manifesto_confere", lambda s: int((s == True).sum())), md5_ruim=("md5_manifesto_confere", lambda s: int((s == False).sum()))).to_string())
print("manifesto sem arquivo em disco:", sorted(set(man) - set(t.arquivo)))
print("zip sprint:", t[t.arquivo.str.endswith("infodengue_sprint_24-25.zip")][["bytes", "md5", "modificado"]].to_dict("records"))
