"""I17: refaz a triagem a partir dos brutos, com os critérios como o relatório os descreve (seção 5.1).

Universo: municípios com ≥ 100 mil habitantes no Censo 2022.
C1: SINAN com registros nos 12 anos de 2014-2025 e API com as 627 semanas.
C2: algum ano com incidência > 300/100 mil e pico semanal ≥ 20.
C3: nenhum ano, com casprov ≥ 100, em que SINAN/casprov < 0,5.
C4: bairros ou subdistritos (mais de um) cobrindo ≥ 95% da população.
Informa também o recorte nos estados do IMDC (AM, CE, GO, MG, PR).
Saídas: saidas/i17_triagem.csv, saidas/i17_resumo.csv
"""
import io
import zipfile
from pathlib import Path

from caminhos import DATA_DIR, PESQUISA_DIR, RAW, REVAL_DIR, TMP_DIR, usar_pylib  # noqa: F401

import pandas as pd

IBGE = RAW / "ibge"
API = RAW / "infodengue_grandes"
AGG = REVAL_DIR / "sinan_agg"
OUT = Path(__file__).parent / "saidas"
IMDC = {"AM", "CE", "GO", "MG", "PR"}
UF_COD = {"13": "AM", "23": "CE", "52": "GO", "31": "MG", "41": "PR"}


def le(arq, cols):
    z = zipfile.ZipFile(arq)
    t = pd.read_csv(io.BytesIO(z.read([n for n in z.namelist() if n.lower().endswith(".csv")][0])), sep=";", dtype=str, encoding="latin-1", usecols=lambda k: k.upper() in cols)
    t.columns = [k.upper() for k in t.columns]
    t["V0001"] = pd.to_numeric(t.V0001, errors="coerce")
    return t


st = le(IBGE / "Agregados_por_setores_basico_BR_20260520.zip", {"CD_SETOR", "CD_MUN", "CD_SUBDIST", "NM_MUN", "V0001"})
br = le(IBGE / "Agregados_por_bairros_basico_BR_20260520.zip", {"CD_BAIRRO", "V0001"})
pop = st.groupby("CD_MUN").V0001.sum()
u = pop[pop >= 100_000]
print("universo", len(u))
nome = st.drop_duplicates("CD_MUN").set_index("CD_MUN").NM_MUN
sub = st.groupby("CD_MUN").CD_SUBDIST.nunique()
pop_b = br.assign(CD_MUN=br.CD_BAIRRO.str[:7]).groupby("CD_MUN").V0001.sum()

sn = pd.concat(pd.read_parquet(AGG / f"agg_{a}.parquet") for a in range(2014, 2026))
sn = sn[sn.classi != "5"].copy()
sn["se"] = pd.to_numeric(sn.se, errors="coerce")
sn = sn[sn.se.between(201401, 202553)].groupby(["ibge6", "se"]).registros.sum().rename("sinan").reset_index()
linhas = []
for cod, p in u.items():
    s = sn[sn.ibge6 == cod[:6]].assign(ano=lambda t: t.se // 100)
    anos = s[s.sinan > 0].ano.nunique()
    arq = API / f"{cod}.csv"
    if arq.exists():
        a = pd.read_csv(arq, usecols=["SE", "casprov"]).drop_duplicates("SE")
        a = a[a.SE.between(201401, 202553)]
    else:
        a = pd.DataFrame({"SE": [], "casprov": []})
    an = s.groupby("ano").sinan.agg(["sum", "max"])
    c2 = bool(((1e5 * an["sum"] / p > 300) & (an["max"] >= 20)).any())
    cp = a.assign(ano=a.SE // 100).groupby("ano").casprov.sum()
    rz = (an["sum"].reindex(cp.index).fillna(0) / cp)[cp >= 100]
    cob_b = 100 * pop_b.get(cod, 0) / p
    linhas.append({
        "cd_mun": cod, "municipio": nome[cod], "uf_imdc": UF_COD.get(cod[:2], ""), "pop": int(p), "anos_sinan": int(anos), "semanas_api": len(a), "C1": anos == 12 and len(a) == 627, "C2": c2,
        "razao_min": round(rz.min(), 3) if len(rz) else None, "C3": bool((rz >= 0.5).all()) if len(rz) else True,
        "cob_bairros": round(cob_b, 1), "subdistritos": int(sub[cod]), "C4": bool(cob_b >= 95 or sub[cod] > 1),
        "C4_sem_exigir_mais_de_um": True, "temporadas": int(((1e5 * an["sum"] / p > 300) & (an["max"] >= 20)).sum()),
    })
t = pd.DataFrame(linhas)
t["C1C2"] = t.C1 & t.C2
t["C1C2C3"] = t.C1C2 & t.C3
t["C1C2C3C4"] = t.C1C2C3 & t.C4
t.to_csv(OUT / "i17_triagem.csv", index=False)
i = t[t.uf_imdc != ""]
res = pd.DataFrame({
    "nacional": [len(t), int(t.C1.sum()), int(t.C2.sum()), int(t.C1C2.sum()), int(t.C1C2C3.sum()), int(t.C1C2C3C4.sum())],
    "estados_imdc": [len(i), int(i.C1.sum()), int(i.C2.sum()), int(i.C1C2.sum()), int(i.C1C2C3.sum()), int(i.C1C2C3C4.sum())],
}, index=["universo", "C1", "C2", "C1 e C2", "C1 a C3", "C1 a C4"])
res.to_csv(OUT / "i17_resumo.csv")
print(res.to_string())
print(i.groupby("uf_imdc")[["C1C2C3C4"]].agg(["size", "sum"]).to_string())
print(i[i.C1C2C3C4][["municipio", "uf_imdc", "pop", "temporadas", "razao_min", "subdistritos", "cob_bairros"]].sort_values("pop", ascending=False).to_string(index=False))
print(t[t.municipio.isin(["Belo Horizonte", "Campinas", "Belém", "Manaus", "Goiânia", "Brasília"])][["municipio", "C1", "C2", "razao_min", "C3", "C4", "C1C2C3C4"]].to_string(index=False))
