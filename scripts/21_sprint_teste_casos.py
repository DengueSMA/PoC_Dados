"""Teste eliminatório: a coluna `casos` do sprint é `casprov` (prováveis) ou `casos`
(notificações, com descartados) do InfoDengue?

Compara o sprint, semana a semana, com a API do InfoDengue (snapshot local de 05/10/2026),
contando só as semanas informativas (em que `casos` e `casprov` da API diferem), e com os
prováveis do SINAN público (2014 em diante). Universo: municípios com ≥ 100 mil habitantes
já baixados, mais Ouro Preto e os demais candidatos.

Saídas em outputs/sprint/:
- teste_casos_nacional_ano.csv: por ano, % de semanas informativas iguais a cada coluna da API
- teste_casos_candidatos_ano.csv: idem por candidato, com totais anuais e SINAN
- teste_casos_transicao.csv: última semana igual a `casos` e primeira igual a `casprov`
"""
import os
from pathlib import Path

import pandas as pd

from common import OUTPUTS, PROCESSED, RAW

DIR = Path(os.environ.get("SPRINT_DIR", "D:/poc-dados-data/raw/sprint")) / "extraido"
OUT = OUTPUTS / "sprint"
ULTIMA_SE_SPRINT = 202424
CANDIDATOS = {
    5208707: "Goiânia", 5300108: "Brasília", 3146107: "Ouro Preto", 3549904: "São José dos Campos",
    3304201: "Resende", 2611606: "Recife",
}
ARQ_NOMEADOS = {
    3146107: RAW / "infodengue" / "ouro_preto_2026-10-05.csv",
    3549904: RAW / "infodengue" / "sao_jose_dos_campos_2026-10-05.csv",
    3304201: RAW / "infodengue" / "resende_2026-10-05.csv",
    2611606: RAW / "infodengue" / "recife_2026-10-05.csv",
}


def le_api(caminho: Path, geo: int) -> pd.DataFrame:
    a = pd.read_csv(caminho, usecols=["SE", "casos", "casprov"]).drop_duplicates("SE")
    a = a.rename(columns={"SE": "epiweek", "casos": "api_casos", "casprov": "api_casprov"})
    a["geocode"] = geo
    return a


arquivos = {int(p.stem): p for p in (RAW / "infodengue_grandes").glob("*.csv")}
arquivos.update(ARQ_NOMEADOS)
api = pd.concat([le_api(p, g) for g, p in arquivos.items()], ignore_index=True)

d = pd.read_csv(DIR / "dengue.csv.gz", usecols=["epiweek", "geocode", "casos"])
print("linhas sprint", len(d), "municipios", d.geocode.nunique(), "SE", d.epiweek.min(), d.epiweek.max())
m = d.merge(api, on=["epiweek", "geocode"])
m["ano"] = m.epiweek // 100
m = m[m.api_casprov.notna()].copy()
m["informativa"] = m.api_casos != m.api_casprov
m["igual_casos"] = m.casos == m.api_casos
m["igual_casprov"] = m.casos == m.api_casprov


def resumo(g: pd.DataFrame) -> pd.Series:
    i = g[g.informativa]
    return pd.Series({
        "semanas": len(g),
        "semanas_informativas": len(i),
        "pct_igual_casos": round(100 * i.igual_casos.mean(), 2) if len(i) else None,
        "pct_igual_casprov": round(100 * i.igual_casprov.mean(), 2) if len(i) else None,
        "pct_nenhuma": round(100 * (~i.igual_casos & ~i.igual_casprov).mean(), 2) if len(i) else None,
        "sprint": int(g.casos.sum()),
        "api_casos": int(g.api_casos.sum()),
        "api_casprov": int(g.api_casprov.sum()),
    })


nac = m.groupby("ano")[list(m.columns)].apply(resumo).reset_index()
nac.to_csv(OUT / "teste_casos_nacional_ano.csv", index=False)
print(f"\nNACIONAL ({m.geocode.nunique()} municípios)\n", nac.to_string(index=False))

sn = pd.read_parquet(PROCESSED / "sinan_nacional_mun_se.parquet")
sn = sn.assign(geo6=sn.ibge6.astype(str), ano=sn.se_codigo // 100)
cand = []
for geo, nome in CANDIDATOS.items():
    r = m[m.geocode == geo].groupby("ano")[list(m.columns)].apply(resumo).reset_index()
    s = sn[(sn.geo6 == str(geo)[:6]) & (sn.se_codigo <= ULTIMA_SE_SPRINT)].groupby("ano").provaveis.sum()
    r["sinan_provaveis"] = r.ano.map(s)
    r.insert(0, "municipio", nome)
    cand.append(r)
cand = pd.concat(cand)
cand.to_csv(OUT / "teste_casos_candidatos_ano.csv", index=False)
print("\nCANDIDATOS\n", cand.to_string(index=False))

inf = m[m.informativa]
trans = pd.DataFrame({
    "ultima_se_igual_casos": inf[inf.igual_casos & ~inf.igual_casprov].groupby("geocode").epiweek.max(),
    "primeira_se_igual_casprov": inf[inf.igual_casprov & ~inf.igual_casos].groupby("geocode").epiweek.min(),
}).reset_index()
trans.to_csv(OUT / "teste_casos_transicao.csv", index=False)
print("\nTRANSIÇÃO: semanas mais frequentes")
print(trans.ultima_se_igual_casos.value_counts().head(6).to_string())
print(trans.primeira_se_igual_casprov.value_counts().head(6).to_string())
print(trans[trans.geocode.isin(CANDIDATOS)].to_string(index=False))

print("\n2024 até a SE 24, por faixa de semana (nacional)")
a24 = m[m.ano == 2024].copy()
a24["faixa"] = pd.cut(a24.epiweek % 100, [0, 8, 16, 20, 24])
print(a24.groupby("faixa", observed=True)[list(m.columns)].apply(resumo).to_string())
