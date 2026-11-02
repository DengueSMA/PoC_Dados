"""Compara os candidatos nas temporadas 2023 e 2024 e levanta o ambiente espacial (Censo 2022).

Candidatos: Goiânia, Brasília, Ouro Preto, SJC e Recife. Usa SINAN (snapshot de 05/10/2026), agregados do
Censo 2022 já baixados e malhas de setores/bairros de GO e DF (baixadas se faltarem). Não usa CNEFE.
Para Recife, avalia os dados por bairro do portal municipal nas temporadas 2023 e 2024.

Saídas em outputs/sprint/: candidatos_temporadas.csv, candidatos_serie.csv, candidatos_espacial.csv,
recife_bairros_temporadas.csv, recife_portal_x_sinan.csv
"""
import io
import re
import zipfile

import geopandas as gpd
import pandas as pd
import requests

from common import OUTPUTS, PROCESSED, RAW, UA, download

OUT = OUTPUTS / "sprint"
SNAP_SINAN = "2026-10-05"
CAND = {
    "Goiânia": ("GO", 5208707), "Brasília": ("DF", 5300108), "Ouro Preto": ("MG", 3146107),
    "São José dos Campos": ("SP", 3549904), "Recife": ("PE", 2611606),
}
IMDC_UF = {"AM", "CE", "GO", "MG", "PR"}
TEMPORADAS = {
    "2023": (202241, 202340), "2024_principal": (202341, 202423), "2024_extensao": (202341, 202440),
}
AGR = RAW / "ibge" / "Agregados_por_setores_basico_BR_20260520.zip"
AGB = RAW / "ibge" / "Agregados_por_bairros_basico_BR_20260520.zip"
GEO = "https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_de_setores_censitarios__divisoes_intramunicipais/censo_2022/"
pd.set_option("display.width", 230, "display.max_columns", 40, "display.max_rows", 200)


def le_zip_csv(path):
    with zipfile.ZipFile(path) as z:
        nome = [n for n in z.namelist() if n.lower().endswith(".csv")][0]
        raw = z.read(nome)
    for enc in ("utf-8", "latin-1"):
        try:
            return pd.read_csv(io.StringIO(raw.decode(enc)), sep=";", dtype=str)
        except UnicodeDecodeError:
            continue


def num(s):
    return pd.to_numeric(s.astype(str).str.replace(",", ".", regex=False), errors="coerce")


def malha(uf, nivel):
    url = f"{GEO}{nivel}/gpkg/UF/{uf}/"
    locais = list((RAW / "ibge" / "malhas").glob(f"{uf}_{nivel}_*.gpkg"))
    if locais:
        return locais[0]
    resp = requests.get(url, headers=UA, timeout=60)
    if resp.status_code == 404:  # o DF não tem malha de bairros: a divisão interna são as RAs (subdistritos)
        return None
    html = resp.text
    arq = [a for a in re.findall(r'href="([^"]+)"', html) if a.endswith((".gpkg", ".zip"))][0]
    dest = download(url + arq, RAW / "ibge" / "malhas" / arq)
    if dest.suffix == ".zip":
        with zipfile.ZipFile(dest) as z:
            gp = [n for n in z.namelist() if n.endswith(".gpkg")][0]
            z.extract(gp, dest.parent)
            dest = dest.parent / gp
    return dest


ag = le_zip_csv(AGR)
agb = le_zip_csv(AGB)
ag.columns = [c.lower() if c.lower().startswith("v0") else c for c in ag.columns]
agb.columns = [c.lower() if c.lower().startswith("v0") else c for c in agb.columns]
print("colunas setores", list(ag.columns)[:30])

sn = pd.read_parquet(PROCESSED / "sinan_nacional_mun_se.parquet")
esp, tem, ser = [], [], []
setores_out = []
for nome, (uf, cod) in CAND.items():
    a = ag[ag.CD_MUN == str(cod)].copy()
    pop = int(num(a.v0001).sum())
    dom = int(num(a.v0002).sum())
    dpo = int(num(a.v0007).sum())
    s_g = gpd.read_file(malha(uf, "setores"), where=f"CD_MUN = '{cod}'", columns=["CD_SETOR", "CD_MUN", "CD_SIT", "AREA_KM2", "CD_SUBDIST", "NM_SUBDIST"])
    m_b = malha(uf, "bairros")
    b_g = gpd.read_file(m_b, where=f"CD_MUN = '{cod}'", columns=["CD_BAIRRO", "NM_BAIRRO"]) if m_b else pd.DataFrame()
    pop_b = num(agb[agb.CD_BAIRRO.str[:7] == str(cod)].v0001).sum() if "CD_BAIRRO" in agb else 0
    pop_setor = num(a.v0001)
    esp.append({
        "municipio": nome, "uf": uf, "uf_no_imdc": uf in IMDC_UF, "pop_2022": pop, "domicilios_total": dom, "domicilios_part_ocupados": dpo,
        "setores_agregados": len(a), "setores_malha": len(s_g), "setores_sem_agregado": int(len(set(s_g.CD_SETOR) - set(a.CD_SETOR))),
        "setores_urbanos_malha": int(s_g.CD_SIT.astype(str).isin(["1", "2", "3"]).sum()),
        "pop_mediana_setor": round(pop_setor.median(), 0), "pop_p95_setor": round(pop_setor.quantile(0.95), 0),
        "subdistritos": int(s_g.CD_SUBDIST.nunique()), "bairros_malha": len(b_g), "cobertura_pop_bairros_pct": round(100 * pop_b / pop, 1),
    })
    setores_out.append(a.assign(municipio=nome)[["municipio", "CD_MUN", "CD_SETOR", "v0001", "v0002", "v0007"]])

    # Série e temporadas (o parquet só tem semanas com pelo menos um registro no SINAN)
    x = sn[sn.ibge6 == str(cod)[:6]].set_index("se_codigo").provaveis
    for rot, (i, f) in TEMPORADAS.items():
        h = x[(x.index >= i) & (x.index <= f)]
        total = int(h.sum())
        pico = int(h.max()) if len(h) else 0
        inc = round(1e5 * total / pop, 1)
        # Semanas consecutivas de 2023 e 2024 para medir o quanto a curva se destaca do início da temporada
        tem.append({
            "municipio": nome, "temporada": rot, "provaveis": total, "incidencia_100mil": inc, "pico_semanal": pico,
            "se_pico": int(h.idxmax()) if len(h) else None, "semanas_com_registro": len(h),
            "sinal_claro": bool(inc > 300 and pico >= 20), "razao_pico_mediana": round(pico / max(h.median(), 1), 1),
        })
    hist = x[(x.index >= 201401) & (x.index <= 202553)]
    ser.append({
        "municipio": nome, "semanas_2014_2025_com_registro": len(hist), "semanas_2014_2025": 627,
        "semanas_zero_pct": round(100 * (1 - len(hist[hist > 0]) / 627), 1), "total_2014_2025": int(hist.sum()),
    })
esp = pd.DataFrame(esp)
tem = pd.DataFrame(tem).assign(snapshot_sinan=SNAP_SINAN)
ser = pd.DataFrame(ser).assign(snapshot_sinan=SNAP_SINAN)
esp.to_csv(OUT / "candidatos_espacial.csv", index=False)
tem.to_csv(OUT / "candidatos_temporadas.csv", index=False)
ser.to_csv(OUT / "candidatos_serie.csv", index=False)
pd.concat(setores_out).to_csv(PROCESSED / "sprint_setores_candidatos.csv", index=False)
print(esp.T.to_string())
print(tem.drop(columns="snapshot_sinan").to_string(index=False))
print(ser.drop(columns="snapshot_sinan").to_string(index=False))

# --- Recife por bairro
r = pd.read_csv(PROCESSED / "recife_bairro_semana.csv")
r = r[r.SE_PRI.notna()]
rs = sn[sn.ibge6 == "261160"].set_index("se_codigo").provaveis
linhas, comp = [], []
for rot, (i, f) in TEMPORADAS.items():
    h = r[r.SE_PRI.between(i, f)]
    v = h[h.CD_BAIRRO.notna()]
    n_sem = v.SE_PRI.nunique()
    tot_bairro = v.groupby("CD_BAIRRO").provaveis.sum()
    sem = v.pivot_table(index="CD_BAIRRO", columns="SE_PRI", values="provaveis", aggfunc="sum").fillna(0)
    linhas.append({
        "temporada": rot, "notificados_portal": int(h.notificados.sum()), "provaveis_portal": int(h.provaveis.sum()), "provaveis_com_bairro": int(v.provaveis.sum()),
        "sem_bairro_pct": round(100 * (1 - v.provaveis.sum() / max(h.provaveis.sum(), 1)), 1), "bairros_com_prov": int((tot_bairro > 0).sum()), "semanas": n_sem,
        "mediana_prov_por_bairro_temporada": float(tot_bairro.median()), "celulas_bairro_semana_zero_pct": round(100 * (sem.values == 0).mean(), 1),
        "pico_bairro_semana": int(sem.values.max()) if sem.size else 0, "sinan_provaveis": int(rs[(rs.index >= i) & (rs.index <= f)].sum()),
    })
    comp.append({"temporada": rot})
rb = pd.DataFrame(linhas).assign(snapshot_sinan=SNAP_SINAN, razao_portal_sinan=lambda x: (x.provaveis_portal / x.sinan_provaveis).round(3))
rb.to_csv(OUT / "recife_bairros_temporadas.csv", index=False)
print(rb.T.to_string())
par = pd.read_csv(OUTPUTS / "recife" / "pareamento_bairros_ibge.csv")
print("pareamento bairros: portal", len(par), "com CD_BAIRRO", int(par.CD_BAIRRO.notna().sum()), "notificações sem par", int(par[par.CD_BAIRRO.isna()].notificacoes.sum()), "de", int(par.notificacoes.sum()))
