"""Validação cruzada do sprint contra Moreira et al. (v2), API do InfoDengue e SINAN público.

Os períodos são sempre separados: até 2019 (`casos` do sprint = notificações), 2020–2023 (= casprov)
e a temporada 2024. O SINAN é o snapshot de 05/10/2026; o histórico começa em 2014.

Temporadas (protocolo IMDC):
- 2023: SE 41/2022 a SE 40/2023
- 2024 principal: SE 41/2023 a SE 23/2024 (o que o sprint cobre e o IMDC avaliou; Fig. S1)
- 2024 extensão: SE 41/2023 a SE 40/2024 (só SINAN e API)

Saídas em outputs/sprint/ (todas com snapshot_sinan):
  validacao_periodos.csv, validacao_anual.csv, validacao_maiores_divergencias.csv, validacao_se01.csv,
  temporada_2024_decomposicao.csv, temporada_2024_corte.csv, api_mudanca_snapshots.csv,
  clima_comparacao.csv, clima_duplicatas.csv, clima_semana_anomala.csv
"""
import datetime as dt
import os
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from common import OUTPUTS, PROCESSED, RAW, UA

DIR = Path(os.environ.get("SPRINT_DIR", "D:/poc-dados-data/raw/sprint")) / "extraido"
OUT = OUTPUTS / "sprint"
SNAP_SINAN = "2026-10-05"
SNAP_API_ANTIGA = "2026-10-05"
CAND = {
    5208707: "Goiânia", 5300108: "Brasília", 3146107: "Ouro Preto", 3549904: "São José dos Campos",
    2611606: "Recife", 3304201: "Resende",
}
MOREIRA = {3549904: "sao_jose_dos_campos", 3146107: "ouro_preto", 3304201: "resende"}
ANTIGOS = {
    3146107: RAW / "infodengue" / "ouro_preto_2026-10-05.csv", 3549904: RAW / "infodengue" / "sao_jose_dos_campos_2026-10-05.csv",
    3304201: RAW / "infodengue" / "resende_2026-10-05.csv", 2611606: RAW / "infodengue" / "recife_2026-10-05.csv",
    5208707: RAW / "infodengue_grandes" / "5208707.csv", 5300108: RAW / "infodengue_grandes" / "5300108.csv",
}
pd.set_option("display.width", 230, "display.max_columns", 40, "display.max_rows", 300)


def periodo(se: pd.Series) -> pd.Series:
    return np.select([se <= 201953, se <= 202353], ["2014-2019", "2020-2023"], default="2024")


# --- API: cópia nova só se ainda não houver snapshot além de 05/10
existentes = sorted((RAW / "infodengue_snapshots").glob("*")) if (RAW / "infodengue_snapshots").exists() else []
if existentes:
    pasta_api = existentes[-1]
else:
    pasta_api = RAW / "infodengue_snapshots" / dt.date.today().isoformat()
    pasta_api.mkdir(parents=True)
    for geo in CAND:
        r = requests.get("https://info.dengue.mat.br/api/alertcity", headers=UA, timeout=120, params=dict(
            geocode=geo, disease="dengue", format="csv", ew_start=1, ew_end=53, ey_start=2014, ey_end=2026))
        r.raise_for_status()
        (pasta_api / f"{geo}.csv").write_bytes(r.content)
        time.sleep(1)
SNAP_API = pasta_api.name
print("snapshot API", SNAP_API)


def le_api(p: Path) -> pd.DataFrame:
    a = pd.read_csv(p).drop_duplicates("SE").sort_values("SE")
    return a.rename(columns={"SE": "se"})[["se", "casos", "casos_est", "casprov", "tempmed", "umidmed"]]


d = pd.read_csv(DIR / "dengue.csv.gz", usecols=["epiweek", "geocode", "casos"])
d = d[d.geocode.isin(CAND)].rename(columns={"epiweek": "se", "casos": "sprint"})
sn = pd.read_parquet(PROCESSED / "sinan_nacional_mun_se.parquet").rename(columns={"se_codigo": "se", "provaveis": "sinan"})
mor = pd.read_csv(PROCESSED / "moreira_r1_v1_v2_com_se.csv")
mor = mor[mor.versao == "v2"].assign(se=lambda x: x.ano * 100 + x.se)

base = []
for geo, nome in CAND.items():
    a = le_api(pasta_api / f"{geo}.csv").rename(columns={"casos": "api_casos", "casprov": "api_casprov", "casos_est": "api_casos_est", "tempmed": "api_temp"})
    old = le_api(ANTIGOS[geo])[["se", "casos", "casprov"]].rename(columns={"casos": "api0_casos", "casprov": "api0_casprov"})
    s = d[d.geocode == geo][["se", "sprint"]]
    v = sn[sn.ibge6 == str(geo)[:6]][["se", "sinan"]]
    m = a[(a.se >= 201401) & (a.se <= 202553)].merge(s, on="se", how="left").merge(v, on="se", how="left").merge(old, on="se", how="left")
    m["sinan"] = m.sinan.fillna(0)
    if geo in MOREIRA:
        x = mor[mor.municipio == MOREIRA[geo]][["se", "cases", "avg_temp"]].rename(columns={"cases": "moreira", "avg_temp": "moreira_temp"})
        m = m.merge(x, on="se", how="left")
    m.insert(0, "municipio", nome)
    m.insert(1, "geocode", geo)
    base.append(m)
b = pd.concat(base, ignore_index=True)
b["periodo"] = periodo(b.se)
b["ano"] = b.se // 100

# --- Comparação por período, com o sprint como referência
linhas = []
com_sprint = b[b.sprint.notna()]
for (nome, per), g in com_sprint.groupby(["municipio", "periodo"], sort=False):
    for fonte in ["sinan", "api_casprov", "api_casos", "moreira"]:
        if fonte not in g or g[fonte].notna().sum() == 0:
            continue
        h = g[g[fonte].notna()]
        linhas.append({
            "municipio": nome, "periodo": per, "fonte": fonte, "semanas": len(h), "total_sprint": int(h.sprint.sum()), "total_fonte": int(h[fonte].sum()),
            "razao_sprint_fonte": round(h.sprint.sum() / max(h[fonte].sum(), 1), 3), "pearson_semanal": round(h.sprint.corr(h[fonte]), 4),
            "semanas_iguais_pct": round(100 * (h.sprint == h[fonte]).mean(), 1), "maior_dif_abs": int((h.sprint - h[fonte]).abs().max()),
        })
per = pd.DataFrame(linhas).assign(snapshot_sinan=SNAP_SINAN, snapshot_api=SNAP_API)
per.to_csv(OUT / "validacao_periodos.csv", index=False)
print(per.drop(columns=["snapshot_sinan", "snapshot_api"]).to_string(index=False))

an = com_sprint.groupby(["municipio", "ano"], sort=False)[["sprint", "sinan", "api_casprov", "api_casos"]].sum().astype(int).reset_index()
mo = com_sprint[com_sprint.get("moreira").notna()].groupby(["municipio", "ano"]).moreira.sum().astype(int).rename("moreira_v2").reset_index()
an = an.merge(mo, how="left", on=["municipio", "ano"])
an["sprint_sobre_sinan"] = (an.sprint / an.sinan.replace(0, np.nan)).round(2)
an["snapshot_sinan"] = SNAP_SINAN
an.to_csv(OUT / "validacao_anual.csv", index=False)

top = []
for (nome, per_), g in com_sprint.groupby(["municipio", "periodo"], sort=False):
    t = g.assign(dif=g.sprint - g.sinan).reindex((g.sprint - g.sinan).abs().sort_values(ascending=False).index).head(3)
    for _, r in t.iterrows():
        top.append({"municipio": nome, "periodo": per_, "se": int(r.se), "sprint": int(r.sprint), "sinan": int(r.sinan), "api_casprov": r.api_casprov, "api_casos": r.api_casos})
pd.DataFrame(top).assign(snapshot_sinan=SNAP_SINAN).to_csv(OUT / "validacao_maiores_divergencias.csv", index=False)

# --- Salto na SE 01: presente só no sprint ou também nas outras fontes?
sal = []
for nome, g in com_sprint.groupby("municipio", sort=False):
    g = g.sort_values("se")
    for c in ["sprint", "sinan", "api_casprov", "api_casos"]:
        ant = g[c].shift(1)
        se01 = (g.se % 100 == 1) & (g.ano < 2024)
        sal.append({"municipio": nome, "fonte": c, "razao_mediana_se01_sobre_anterior": round(((g[c] + 1) / (ant + 1))[se01].median(), 2),
                    "razao_max": round(((g[c] + 1) / (ant + 1))[se01].max(), 2)})
sal = pd.DataFrame(sal).assign(snapshot_sinan=SNAP_SINAN)
sal.to_csv(OUT / "validacao_se01.csv", index=False)
print("\nSE 01\n", sal.drop(columns="snapshot_sinan").to_string(index=False))

# --- Temporada 2024: sprint × snapshot atual
JANELAS = {"principal_SE41-2023_SE23-2024": (202341, 202423), "extensao_SE41-2023_SE40-2024": (202341, 202440)}
dig = pd.read_parquet(PROCESSED / "sinan_digitacao_candidatos.parquet")
CORTES = {"fim_SE23_2024-06-08": "2024-06-08", "fim_SE24_2024-06-15": "2024-06-15", "zenodo_2024-08-15": "2024-08-15"}
dec = []
for geo, nome in CAND.items():
    g = b[(b.geocode == geo) & b.se.between(*JANELAS["principal_SE41-2023_SE23-2024"])]
    x = dig[(dig.ibge6 == str(geo)[:6]) & dig.se_sintomas.between(202341, 202423)]
    linha = {
        "municipio": nome, "sprint": int(g.sprint.sum()), "sinan_atual": int(g.sinan.sum()), "api_casprov_atual": int(g.api_casprov.sum()),
        "api_casos_atual": int(g.api_casos.sum()), "dif_sinan_menos_sprint": int((g.sinan - g.sprint).sum()),
        "soma_semanas_sinan_acima": int((g.sinan - g.sprint).clip(lower=0).sum()),
        "soma_semanas_sprint_acima": int((g.sprint - g.sinan).clip(lower=0).sum()),
        "registros_digitacao": int(x.registros.sum()),
        "pct_sem_data_digitacao": round(100 * x[x.semana_digitacao.isna()].registros.sum() / max(x.registros.sum(), 1), 2),
    }
    for rot, c in CORTES.items():
        depois = x[x.semana_digitacao > pd.Timestamp(c)].registros.sum()
        linha[f"sinan_digitados_depois_{rot}"] = int(depois)
        # sobra: o que estava no sprint e não aparece hoje no SINAN digitado até o corte
        linha[f"sobra_sprint_{rot}"] = int(g.sprint.sum() - (x.registros.sum() - depois))
    # Mesmo pipeline nos dois lados (sprint e casprov atual), só nas semanas de 2024: elimina a diferença
    # estrutural contra o SINAN. É líquido por semana, então entradas e saídas são limites inferiores.
    h = g[g.se >= 202401]
    linha["api_entradas_liquidas_2024"] = int((h.api_casprov - h.sprint).clip(lower=0).sum())
    linha["api_saidas_liquidas_2024"] = int((h.sprint - h.api_casprov).clip(lower=0).sum())
    linha["diferenca_estrutural_SE41-52_2023"] = int(g[g.se < 202401].sprint.sum() - g[g.se < 202401].sinan.sum())
    aberto = x[x.semana_encerramento.isna() | (x.semana_encerramento > pd.Timestamp("2024-08-15"))].registros.sum()
    linha["pct_encerrados_ou_abertos_depois_2024-08-15"] = round(100 * aberto / max(x.registros.sum(), 1), 1)
    aberto = x[x.semana_encerramento.isna() | (x.semana_encerramento > pd.Timestamp("2024-06-15"))].registros.sum()
    linha["pct_encerrados_ou_abertos_depois_2024-06-15"] = round(100 * aberto / max(x.registros.sum(), 1), 1)
    dec.append(linha)
dec = pd.DataFrame(dec).assign(snapshot_sinan=SNAP_SINAN, snapshot_api=SNAP_API)
dec.to_csv(OUT / "temporada_2024_decomposicao.csv", index=False)
print("\nDECOMPOSIÇÃO 2024 (janela principal)\n", dec.drop(columns=["snapshot_sinan", "snapshot_api"]).T.to_string())

# Qual data de digitação reproduz melhor o sprint, semana a semana?
datas = pd.date_range("2024-05-05", "2024-09-29", freq="W-SUN")
cortes = []
for geo, nome in CAND.items():
    s = d[(d.geocode == geo) & d.se.between(202341, 202423)].set_index("se").sprint
    x = dig[(dig.ibge6 == str(geo)[:6]) & dig.se_sintomas.between(202341, 202423)]
    melhor = None
    for c in datas:
        v = x[x.semana_digitacao <= c].groupby("se_sintomas").registros.sum().reindex(s.index).fillna(0)
        erro = (v - s).abs().sum()
        if melhor is None or erro < melhor[1]:
            melhor = (c, erro, int(v.sum()))
    cortes.append({"municipio": nome, "melhor_semana_digitacao": melhor[0].date(), "erro_abs": int(melhor[1]), "total_reconstruido": melhor[2], "sprint": int(s.sum())})
cortes = pd.DataFrame(cortes).assign(snapshot_sinan=SNAP_SINAN)
cortes.to_csv(OUT / "temporada_2024_corte.csv", index=False)
print(cortes.drop(columns="snapshot_sinan").to_string(index=False))

# Por faixa de semana, para ver onde o atraso se concentra
fx = []
for geo, nome in CAND.items():
    g = b[(b.geocode == geo) & b.se.between(202341, 202423)]
    faixa = np.select([g.se >= 202419, g.se >= 202411, g.se >= 202401], ["SE19-23/2024", "SE11-18/2024", "SE01-10/2024"], default="SE41-52/2023")
    t = g.groupby(faixa)[["sprint", "sinan", "api_casprov"]].sum().astype(int).reset_index(names="faixa")
    t["sprint_sobre_sinan"] = (t.sprint / t.sinan.replace(0, np.nan)).round(2)
    t.insert(0, "municipio", nome)
    fx.append(t)
fx = pd.concat(fx).assign(snapshot_sinan=SNAP_SINAN)
fx.to_csv(OUT / "temporada_2024_faixas.csv", index=False)
print(fx.drop(columns="snapshot_sinan").to_string(index=False))

# Por UF: o déficit das últimas semanas é local ou estadual? (as cinco UFs do IMDC vêm marcadas)
todos = pd.read_csv(DIR / "dengue.csv.gz", usecols=["epiweek", "geocode", "uf", "casos"])
todos = todos[todos.epiweek.between(202401, 202423)]
todos["ibge6"] = (todos.geocode // 10).astype(str)
ufmap = todos.drop_duplicates("ibge6").set_index("ibge6").uf
s24 = sn[sn.se.between(202401, 202423)].assign(uf=lambda x: x.ibge6.map(ufmap)).dropna(subset=["uf"])
faixas = {"SE01-10": (202401, 202410), "SE11-18": (202411, 202418), "SE19-23": (202419, 202423)}
uf_l = []
for uf in sorted(todos.uf.unique()):
    linha = {"uf": uf, "uf_no_imdc": uf in {"AM", "CE", "GO", "MG", "PR"}}
    for rot, (i, f) in faixas.items():
        a_ = todos[(todos.uf == uf) & todos.epiweek.between(i, f)].casos.sum()
        z_ = s24[(s24.uf == uf) & s24.se.between(i, f)].sinan.sum()
        linha[f"sprint_{rot}"], linha[f"sinan_{rot}"] = int(a_), int(z_)
        linha[f"razao_{rot}"] = round(a_ / max(z_, 1), 2)
    uf_l.append(linha)
uf_t = pd.DataFrame(uf_l).assign(snapshot_sinan=SNAP_SINAN)
uf_t.to_csv(OUT / "temporada_2024_uf.csv", index=False)
print(uf_t[["uf", "uf_no_imdc", "razao_SE01-10", "razao_SE11-18", "razao_SE19-23", "sprint_SE19-23", "sinan_SE19-23"]].to_string(index=False))

# --- Mudança da API entre os snapshots
mud = []
for (nome,), g in b.groupby(["municipio"], sort=False):
    for rot, (a, z) in {"2023": (202241, 202340), "2024_ext": (202341, 202440), "2025": (202441, 202540)}.items():
        h = g[g.se.between(a, z)]
        mud.append({"municipio": nome, "temporada": rot, "casprov_antigo": int(h.api0_casprov.sum()), "casprov_novo": int(h.api_casprov.sum()),
                    "casos_antigo": int(h.api0_casos.sum()), "casos_novo": int(h.api_casos.sum())})
mud = pd.DataFrame(mud).assign(snapshot_antigo=SNAP_API_ANTIGA, snapshot_novo=SNAP_API)
mud.to_csv(OUT / "api_mudanca_snapshots.csv", index=False)
print(mud.to_string(index=False))

# --- Clima: duplicatas da virada do ano, comparação com a API e semana anômala
c = pd.read_csv(DIR / "climate.csv.gz", usecols=["date", "epiweek", "geocode", "temp_min", "temp_med", "temp_max", "precip_tot", "rainy_days", "rel_humid_med"])
c = c[c.geocode.isin(CAND)].rename(columns={"epiweek": "se"})
dups = []
for geo, nome in CAND.items():
    x = c[c.geocode == geo]
    api = b[b.geocode == geo].set_index("se").api_temp
    for se, g in x[x.duplicated("date", keep=False)].groupby("se"):
        ini = pd.Timestamp(g.date.iloc[0])
        dias_ano_antigo = (pd.Timestamp(year=ini.year, month=12, day=31) - ini).days + 1
        p, q = g.temp_med.iloc[0], g.temp_med.iloc[1]
        pond = (p * dias_ano_antigo + q * (7 - dias_ano_antigo)) / 7
        dups.append({"municipio": nome, "se": se, "date": g.date.iloc[0], "dias_no_ano_antigo": dias_ano_antigo, "primeira": p, "segunda": q,
                     "ponderada": round(pond, 3), "api_tempmed": api.get(se, np.nan)})
dups = pd.DataFrame(dups)
dups.to_csv(OUT / "clima_duplicatas.csv", index=False)
v = dups.dropna(subset=["api_tempmed"])
print("\nDuplicatas: erro absoluto médio contra a API", {k: round((v[k] - v.api_tempmed).abs().mean(), 3) for k in ["primeira", "segunda", "ponderada"]}, "n", len(v))

# Sem duplicatas: média ponderada pelos dias nas semanas que cruzam o ano civil
res = []
for geo, nome in CAND.items():
    x = c[(c.geocode == geo) & (~c.duplicated(["geocode", "date"], keep=False))][["se", "temp_med"]]
    y = dups[dups.municipio == nome][["se", "ponderada"]].rename(columns={"ponderada": "temp_med"})
    t = pd.concat([x, y]).merge(b[b.geocode == geo][["se", "api_temp"]], on="se").sort_values("se")
    m_ = b[b.geocode == geo][["se", "moreira_temp"]] if "moreira_temp" in b else None
    t = t.merge(m_, on="se", how="left") if m_ is not None else t
    for rot, h in {"2014-2019": t[t.se <= 201953], "2020-2023": t[t.se.between(202001, 202353)], "2024": t[t.se >= 202401]}.items():
        ok = h.dropna(subset=["api_temp"])
        res.append({
            "municipio": nome, "periodo": rot, "semanas": len(h), "semanas_api_sem_temp": int(h.api_temp.isna().sum()),
            "pearson_sprint_api": round(ok.temp_med.corr(ok.api_temp), 4), "vies_sprint_menos_api_C": round((ok.temp_med - ok.api_temp).mean(), 3),
            "eam_C": round((ok.temp_med - ok.api_temp).abs().mean(), 3), "max_abs_C": round((ok.temp_med - ok.api_temp).abs().max(), 2),
            "pearson_sprint_moreira": round(h.temp_med.corr(h.moreira_temp), 4) if h.moreira_temp.notna().any() else None,
        })
res = pd.DataFrame(res)
res.to_csv(OUT / "clima_comparacao.csv", index=False)
print(res.to_string(index=False))
ano = c[c.date.isin(["2023-03-19", "2023-03-26", "2023-04-02"])].merge(b[["geocode", "se", "api_temp"]], on=["geocode", "se"], how="left").merge(pd.Series(CAND, name="municipio"), left_on="geocode", right_index=True)
ano[["municipio", "date", "se", "temp_med", "api_temp", "precip_tot", "rainy_days"]].to_csv(OUT / "clima_semana_anomala.csv", index=False)
print(ano[["municipio", "date", "se", "temp_med", "api_temp", "precip_tot", "rainy_days"]].sort_values(["municipio", "date"]).to_string(index=False))
b.drop(columns=["ano"]).assign(snapshot_sinan=SNAP_SINAN, snapshot_api=SNAP_API).to_csv(PROCESSED / "sprint_base_validacao.csv", index=False)
