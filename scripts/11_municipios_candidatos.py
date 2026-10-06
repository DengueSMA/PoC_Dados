"""Comparação dos municípios candidatos (tarefa 4): SJC, Ouro Preto, Resende
(Moreira et al.) e Recife (único com casos por bairro em dados abertos).

Para cada município e temporada (ano epidemiológico por SE de início de sintomas):
  - prováveis no SINAN público (residência) e no InfoDengue (casprov);
  - pico semanal e incidência acumulada por 100 mil (pop. Censo 2022);
  - semanas com dado faltante.
Para Recife, compara o portal municipal (agregado por bairro) com o SINAN público.

Saídas: outputs/municipios/temporadas.csv, outputs/municipios/resumo.csv,
        outputs/municipios/recife_portal_vs_sinan.csv
"""
import pandas as pd

from common import OUTPUTS, PROCESSED, TODOS_MUNICIPIOS, epiweek_start, ibge6

# número de semanas epidemiológicas de 2014-01 a 2025-53 (2014, 2020 e 2025 têm 53)
N_SEMANAS = (epiweek_start(2026, 1) - epiweek_start(2014, 1)).days // 7

OUT = OUTPUTS / "municipios"
OUT.mkdir(parents=True, exist_ok=True)

sinan = pd.concat([pd.read_parquet(p) for p in sorted((PROCESSED / "sinan_ftp").glob("DENG_*_municipios.parquet"))], ignore_index=True)
sinan["SE_PRI"] = pd.to_numeric(sinan.SEM_PRI, errors="coerce")
ibge = pd.read_csv(OUTPUTS / "ibge" / "resumo_municipios.csv").set_index("municipio")

temporadas, resumo = [], []
for mun, m in TODOS_MUNICIPIOS.items():
    s = sinan[sinan.ID_MN_RESI == ibge6(m["ibge7"])]
    sem = s.groupby("SE_PRI").size().rename("sinan_provaveis")
    info = pd.read_csv(PROCESSED / f"infodengue_{mun}.csv").set_index("SE")
    w = info[["casos", "casprov"]].join(sem, how="left").fillna({"sinan_provaveis": 0})
    w = w[(w.index >= 201401) & (w.index // 100 <= 2025)]
    w["ano"] = w.index // 100
    pop = ibge.loc[mun, "pop_setores_v0001"]
    g = w.groupby("ano")
    t = pd.DataFrame({
        "semanas": g.size(),
        "info_notificados": g.casos.sum(), "info_provaveis": g.casprov.sum(), "sinan_provaveis": g.sinan_provaveis.sum(),
        "pico_semanal_sinan": g.sinan_provaveis.max(),
        "se_pico": g.sinan_provaveis.idxmax(),
    })
    t["incid_100k_sinan"] = (1e5 * t.sinan_provaveis / pop).round(1)
    t["pico_100k_semana"] = (1e5 * t.pico_semanal_sinan / pop).round(1)
    t["razao_sinan_info_prov"] = (t.sinan_provaveis / t.info_provaveis).round(2)
    t.insert(0, "municipio", mun)
    temporadas.append(t.reset_index())
    # "temporada epidêmica clara": incidência anual > 300/100 mil (limiar de alta incidência
    # usado pelo Ministério da Saúde para dengue) e pico semanal >= 20 casos.
    epid = t[(t.incid_100k_sinan > 300) & (t.pico_semanal_sinan >= 20)]
    resumo.append({
        "municipio": mun, "uf": m["uf"], "pop_2022": int(pop),
        "n_setores": int(ibge.loc[mun, "n_setores"]), "n_bairros_ibge": int(ibge.loc[mun, "n_bairros"]),
        "pop_coberta_bairros_ibge": int(ibge.loc[mun, "pop_bairros_v0001"]),
        "semanas_infodengue_faltando_2014_2025": int(N_SEMANAS - len(w)),
        "sinan_provaveis_2014_2025": int(t.sinan_provaveis.sum()),
        "info_provaveis_2014_2025": int(t.info_provaveis.sum()),
        "razao_sinan_info_mediana": float(t.razao_sinan_info_prov.median()),
        "temporadas_epidemicas": ", ".join(f"{a} ({int(r.sinan_provaveis)}; {r.incid_100k_sinan}/100k)" for a, r in epid.iterrows()),
        "casos_abaixo_do_municipio": "sim (bairro, portal municipal)" if mun == "recife" else "não (só município nos dados públicos)",
    })

temp = pd.concat(temporadas, ignore_index=True)
temp.to_csv(OUT / "temporadas.csv", index=False)
res = pd.DataFrame(resumo)
res.to_csv(OUT / "resumo.csv", index=False)

# ---- Recife: portal municipal x SINAN público (prováveis, residência, por ano de SE de sintomas) ----
rb = pd.read_csv(PROCESSED / "recife_bairro_semana.csv")
rb["ano"] = rb.SE_PRI // 100
portal = rb.groupby("ano").agg(portal_notificados=("notificados", "sum"), portal_provaveis=("provaveis", "sum"),
                               portal_confirmados=("confirmados", "sum"))
rec = temp[temp.municipio == "recife"].set_index("ano")[["sinan_provaveis", "info_provaveis", "info_notificados"]]
cmp_ = rec.join(portal, how="left")
cmp_["portal_prov_sobre_sinan"] = (cmp_.portal_provaveis / cmp_.sinan_provaveis).round(3)
cmp_["portal_notif_sobre_info_notif"] = (cmp_.portal_notificados / cmp_.info_notificados).round(3)
cmp_.to_csv(OUT / "recife_portal_vs_sinan.csv")

pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 30)
print(res.to_string(index=False))
print(temp.to_string(index=False))
print(cmp_.to_string())
