"""Teste independente de P1 em Recife: o `casos` do sprint antes de 2020 é notificação (com descartados)?

O portal de dados abertos do Recife publica os registros com a classificação final, inclusive os descartados.
Aqui só se leem as colunas de semana de sintomas, município de residência e classificação, em memória;
o arquivo bruto não é gravado (os CSVs do portal têm dados pessoais, LGPD).

Compara por semana: notificações de residentes, prováveis (classificação ≠ descartado), sprint e API.
Saídas: saidas/r13_recife_semanal.csv, saidas/r13_recife_anual.csv, saidas/r13_recife_recursos.csv
"""
import datetime as dt
import gzip
import io
import zipfile
from pathlib import Path

from caminhos import DATA_DIR, PESQUISA_DIR, RAW, REVAL_DIR, TMP_DIR, usar_pylib  # noqa: F401

import pandas as pd
import requests

OUT = Path(__file__).parent / "saidas"
Z = RAW / "sprint/infodengue_sprint_24-25.zip"
API = RAW / "infodengue_snapshots/2026-11-02/2611606.csv"
UA = {"User-Agent": "revalidacao-TCC-dengue"}
SINONIMOS = {
    "SEM_PRI": ["SEM_PRI", "ds_semana_sintoma"],
    "ID_MN_RESI": ["ID_MN_RESI", "co_municipio_residencia"],
    "CLASSI_FIN": ["CLASSI_FIN", "tp_classificacao_final"],
    "NU_ANO": ["NU_ANO", "notificacao_ano"],
}
quando = dt.datetime.now().isoformat(timespec="minutes")
pacote = requests.get("https://dados.recife.pe.gov.br/api/3/action/package_show", params={"id": "casos-de-dengue-zika-e-chikungunya"}, headers=UA, timeout=120).json()["result"]
recursos = [r for r in pacote["resources"] if r.get("format", "").lower() == "csv" and "dengue" in r["name"].lower()]
partes, inv = [], []
for r in recursos:
    cont = requests.get(r["url"], headers=UA, timeout=300).content
    for enc in ("utf-8", "latin-1"):
        try:
            txt = cont.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    del cont
    cab = txt.splitlines()[0]
    sep = ";" if cab.count(";") > cab.count(",") else ","
    colunas = [c.strip().strip('"') for c in cab.split(sep)]
    baixo = {c.lower(): c for c in colunas}  # o arquivo de 2023 usa nomes em minúsculas
    uso = {k: next((baixo[c.lower()] for c in v if c.lower() in baixo), None) for k, v in SINONIMOS.items()}
    linha = {"recurso": r["name"], "url": r["url"], "consulta": quando, **{f"col_{k}": v for k, v in uso.items()}}
    if not all(uso[k] for k in ("SEM_PRI", "ID_MN_RESI", "CLASSI_FIN")):
        linha["lido"] = False
        inv.append(linha)
        print("sem colunas necessárias:", r["name"], colunas[:8])
        continue
    d = pd.read_csv(io.StringIO(txt), sep=sep, dtype=str, usecols=[c for c in uso.values() if c])
    del txt
    d = d.rename(columns={v: k for k, v in uso.items() if v})
    d["recurso"] = r["name"]
    linha.update({"lido": True, "linhas": len(d), "classi_valores": d.CLASSI_FIN.fillna("vazio").str.strip().value_counts().head(12).to_dict(), "sem_exemplo": d.SEM_PRI.dropna().head(3).tolist()})
    inv.append(linha)
    partes.append(d)
    print(r["name"], len(d), linha["classi_valores"], linha["sem_exemplo"])
pd.DataFrame(inv).to_csv(OUT / "r13_recife_recursos.csv", index=False)

d = pd.concat(partes, ignore_index=True)
d["res"] = d.ID_MN_RESI.astype(str).str.replace(r"\.0$", "", regex=True).str.strip().str[:6]
d = d[d.res == "261160"].copy()
d["se"] = pd.to_numeric(d.SEM_PRI.astype(str).str.replace(r"\.0$", "", regex=True).str.strip(), errors="coerce")
d["cls"] = d.CLASSI_FIN.astype(str).str.replace(r"\.0$", "", regex=True).str.strip()
d = d[d.se.between(201001, 202553)]
d["descartado"] = d.cls == "5"
sem = d.groupby("se").agg(notificacoes=("cls", "size"), descartados=("descartado", "sum")).reset_index()
sem["provaveis"] = sem.notificacoes - sem.descartados

with zipfile.ZipFile(Z) as z:
    s = pd.read_csv(io.BytesIO(gzip.decompress(z.read("dengue.csv.gz"))), usecols=["epiweek", "geocode", "casos"])
s = s[s.geocode == 2611606].rename(columns={"epiweek": "se", "casos": "sprint"})[["se", "sprint"]]
a = pd.read_csv(API, usecols=["SE", "casos", "casprov"]).drop_duplicates("SE").rename(columns={"SE": "se", "casos": "api_casos", "casprov": "api_casprov"})
m = s.merge(sem, on="se", how="left").merge(a, on="se", how="left").fillna({"notificacoes": 0, "descartados": 0, "provaveis": 0})
m["ano"] = m.se // 100
m["periodo"] = pd.cut(m.se, [0, 201953, 202353, 202423], labels=["até 2019", "2020-2023", "2024 até SE23"])
m.assign(consulta_portal=quando).to_csv(OUT / "r13_recife_semanal.csv", index=False)


def resumo(g):
    return pd.Series({
        "semanas": len(g), "sprint": int(g.sprint.sum()), "portal_notificacoes": int(g.notificacoes.sum()), "portal_provaveis": int(g.provaveis.sum()),
        "portal_descartados": int(g.descartados.sum()), "api_casos": g.api_casos.sum(), "api_casprov": g.api_casprov.sum(),
        "sprint/notif": round(g.sprint.sum() / max(g.notificacoes.sum(), 1), 3), "sprint/prov": round(g.sprint.sum() / max(g.provaveis.sum(), 1), 3),
        "r_sprint_notif": round(g.sprint.corr(g.notificacoes), 4), "r_sprint_prov": round(g.sprint.corr(g.provaveis), 4),
        "semanas_iguais_notif_pct": round(100 * (g.sprint == g.notificacoes).mean(), 1), "semanas_iguais_prov_pct": round(100 * (g.sprint == g.provaveis).mean(), 1),
    })


an = m.groupby("ano")[list(m.columns)].apply(resumo).reset_index()
pe = m.groupby("periodo", observed=True)[list(m.columns)].apply(resumo).reset_index()
pd.concat([an.assign(nivel="ano"), pe.rename(columns={"periodo": "ano"}).assign(nivel="periodo")]).assign(consulta_portal=quando).to_csv(OUT / "r13_recife_anual.csv", index=False)
pd.set_option("display.width", 250, "display.max_columns", 20)
print(an.to_string(index=False))
print(pe.to_string(index=False))
