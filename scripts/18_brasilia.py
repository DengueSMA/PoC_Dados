"""Brasília (DF): mesmos indicadores calculados para SJC na seção 5 do relatório,
a partir do SINAN público (residência 530010), para o documento docs/BRASILIA.md.

Reaproveita os .dbc em cache e a varredura por bytes do script 04.
Saída: outputs/brasilia/indicadores_anuais.csv
"""
import importlib.util
import os
from pathlib import Path

import pandas as pd
import pyreaddbc

from common import OUTPUTS, RAW

spec = importlib.util.spec_from_file_location("s04", Path(__file__).with_name("04_sinan_ftp.py"))
s04 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s04)
s04.ALVOS = {b"530010"}

OUT = OUTPUTS / "brasilia"
OUT.mkdir(parents=True, exist_ok=True)
TMP = Path(os.environ.get("SINAN_TMP", RAW / "sinan_ftp"))
CONF = ["1", "2", "3", "4", "10", "11", "12"]
linhas = []
for ano in range(2014, 2026):
    dbc = RAW / "sinan_ftp" / f"DENGBR{str(ano)[-2:]}.dbc"
    dbf = TMP / dbc.with_suffix(".dbf").name
    pyreaddbc.dbc2dbf(str(dbc), str(dbf))
    df, *_ = s04.filtra_dbf(dbf)
    dbf.unlink()
    r = df[df.ID_MN_RESI == "530010"]
    conf = r.CLASSI_FIN.isin(CONF)
    linhas.append({
        "arquivo_ano": ano, "provaveis": len(r), "confirmados": int(conf.sum()),
        "conf_lab": int((conf & (r.CRITERIO == "1")).sum()), "conf_clin_epid": int((conf & (r.CRITERIO == "2")).sum()),
        "autoctones": int((r.TPAUTOCTO == "1").sum()), "inconclusivos": int((r.CLASSI_FIN == "8").sum()),
        "sem_classificacao": int((r.CLASSI_FIN == "").sum()),
        "obitos_dengue": int((r.EVOLUCAO == "2").sum()),
        "notif_fora_do_df": int((r.ID_MUNICIP != "530010").sum()),
    })
    print(linhas[-1], flush=True)
a = pd.DataFrame(linhas)
a["pct_lab_entre_conf"] = (100 * a.conf_lab / a.confirmados).round(1)
a["pct_autoctones"] = (100 * a.autoctones / a.provaveis).round(1)
a.to_csv(OUT / "indicadores_anuais.csv", index=False)
print(a.to_string(index=False))
