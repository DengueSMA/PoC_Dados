"""Confere no TabNet/DATASUS os prováveis de Goiânia por SE de sintomas nos arquivos 2022 a 2024.

Mesma checagem feita em SJC (script 08), porque a recomendação passou a ser Goiânia.
Saída: outputs/sprint/tabnet_goiania.csv
"""
import html
import re

import pandas as pd
import requests

from common import OUTPUTS, PROCESSED, RAW

DEF = "sinannet/cnv/denguebgo.def"
form = requests.get(f"http://tabnet.datasus.gov.br/cgi/deftohtm.exe?{DEF}", timeout=120).content.decode("latin-1")
sel = {}
for m in re.finditer(r"<SELECT([^>]*)>(.*?)</SELECT>", form, re.S | re.I):
    nome = re.search(r'NAME="([^"]+)"', m.group(1), re.I).group(1)
    sel[nome] = re.findall(r'VALUE="([^"]*)"[^>]*>\s*([^<\n]*)', m.group(2), re.I)
campo_mun = [k for k in sel if "resid" in k.lower() and "Munic" in k and k.startswith("S")][0]
goiania = [v for v, l in sel[campo_mun] if "520870" in l][0]
linha = [v for v, l in sel["Coluna"] + sel["Linha"] if "Sem" in html.unescape(l) and "Sintoma" in html.unescape(l)]
print(campo_mun, goiania, linha[:3], [v for v, _ in sel["Incremento"]][:3], [v for v, _ in sel["Arquivos"]][:4])
res = []
for aa in ("22", "23", "24"):
    arq = [v for v, l in sel["Arquivos"] if v.lower().endswith(f"{aa}.dbf")]
    campos = [("Linha", linha[0]), ("Coluna", "--Não-Ativa--"), ("Incremento", sel["Incremento"][0][0]), ("Arquivos", arq[0]), (campo_mun, goiania), ("formato", "prn"), ("mostre", "Mostra")]
    q = lambda s: requests.utils.quote(s, encoding="latin-1")
    corpo = "&".join(f"{q(k)}={q(v)}" for k, v in campos)
    r = requests.post(f"http://tabnet.datasus.gov.br/cgi/tabcgi.exe?{DEF}", data=corpo.encode("ascii"), headers={"Content-Type": "application/x-www-form-urlencoded"}, timeout=180)
    t = r.content.decode("latin-1")
    pre = re.search(r"<PRE>(.*?)</PRE>", t, re.S | re.I)
    linhas = [html.unescape(l) for l in pre.group(1).strip().splitlines()] if pre else []
    for l in linhas[1:]:
        p = [x.strip().strip('"') for x in l.split(";")]
        m = re.search(r"(\d{4})\D*(\d{2})", p[0])
        if m and len(p) > 1 and p[-1].replace(".", "").isdigit():
            res.append({"arquivo": 2000 + int(aa), "se": int(m.group(1)) * 100 + int(m.group(2)), "tabnet": int(p[-1].replace(".", ""))})
    print(aa, r.status_code, len(linhas), linhas[:2], linhas[-1:] if linhas else re.sub(r"\s+", " ", re.sub("<[^>]+>", " ", t))[:200])
t = pd.DataFrame(res).groupby("se").tabnet.sum().reset_index()
sn = pd.read_parquet(PROCESSED / "sinan_nacional_mun_se.parquet")
s = sn[sn.ibge6 == "520870"][["se_codigo", "provaveis"]].rename(columns={"se_codigo": "se"})
c = t.merge(s, on="se", how="inner")
for rot, (i, f) in {"t2023": (202241, 202340), "t2024_principal": (202341, 202423), "t2024_extensao": (202341, 202440)}.items():
    g = c[c.se.between(i, f)]
    print(rot, "semanas", len(g), "tabnet", g.tabnet.sum(), "extração", g.provaveis.sum(), "semanas iguais", int((g.tabnet == g.provaveis).sum()))
c.to_csv(OUTPUTS / "sprint" / "tabnet_goiania.csv", index=False)
