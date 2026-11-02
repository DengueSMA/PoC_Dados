"""P15 e P16: consultas web refeitas, com data registrada. Saída: saidas/web_consultas.json"""
import datetime as dt
import json
import re
from pathlib import Path

import requests

OUT = Path(__file__).parent / "saidas"
UA = {"User-Agent": "revalidacao-TCC-dengue"}
res = {"consulta": dt.datetime.now().isoformat(timespec="minutes")}


def tenta(nome, f):
    try:
        res[nome] = f()
    except Exception as e:
        res[nome] = {"erro": repr(e)[:300]}
    print(nome, json.dumps(res[nome], ensure_ascii=False)[:1200])


def bdc():
    out = {"site_status": requests.get("https://brazildatacommons.com.br", headers=UA, timeout=60).status_code}
    r = requests.post("https://brazildatacommons.com.br/core/api/v2/observation", headers=UA, timeout=180,
                      json={"select": ["variable", "entity"], "entity": {"dcids": ["wikidataId/Q172455"]}})
    out["obs_status"] = r.status_code
    out["amostra_resposta"] = r.text[:200]
    if r.ok:
        v = list(r.json().get("byVariable", {}))
        out["entidade"] = "wikidataId/Q172455 (Goiânia; identificador conferido só por esta consulta)"
        out["variaveis"] = len(v)
        out["com_dengue"] = [x for x in v if "dengue" in x.lower()]
        out["saude_exemplo"] = [x for x in v if any(k in x.lower() for k in ("disease", "medicalcondition", "incidence"))][:10]
    return out


def bd():
    r = requests.get("https://basedosdados.org/dataset/f51134c2-5ab9-4bbc-882f-f1034603147a", headers=UA, timeout=60)
    t = r.text.lower()
    return {"status": r.status_code, "menciona_bigquery": "bigquery" in t, "menciona_download": "download" in t,
            "trechos_login": re.findall(r".{60}(?:fa[çc]a login|entrar|login).{60}", t)[:3]}


def ibge():
    b = "https://geoftp.ibge.gov.br/recortes_para_fins_estatisticos/grade_estatistica/censo_2022/"
    r = requests.get(b, headers=UA, timeout=60)
    h = requests.head(b + "Notas_metodologicas_grade_estatistica_2022.pdf", headers=UA, timeout=60)
    return {"url": b, "status": r.status_code, "itens": re.findall(r'href="([^"?/][^"]*)"', r.text),
            "nota_status": h.status_code, "nota_bytes": h.headers.get("content-length"), "nota_data": h.headers.get("last-modified")}


tenta("brazil_data_commons", bdc)
tenta("base_dos_dados_pagina", bd)
tenta("ibge_grade", ibge)
(OUT / "web_consultas.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
