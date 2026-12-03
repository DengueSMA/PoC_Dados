"""Triagem nacional de municípios (>= 100 mil hab.) com os mesmos critérios
aplicados aos candidatos da seção 5 do relatório. Critérios fixados ANTES de
ver os resultados:

  C1 completude (eliminatório): SINAN com registros nos 12 anos 2014-2025 e
     InfoDengue sem semana faltando.
  C2 temporada epidêmica clara (eliminatório): >= 1 ano com incidência de
     prováveis > 300/100 mil e pico semanal >= 20 casos.
  C3 concordância (alerta): nenhum ano com casprov >= 100 em que
     SINAN/casprov < 0,5. Também reporta Pearson semanal e a razão mediana.
  C4 divisão intramunicipal com população (desejável): bairros ou subdistritos
     do IBGE cobrindo >= 95% da população.
  C5 casos abaixo do município em dados abertos: verificado à parte (manual).

Ordenação dos aprovados em C1 e C2: C3 ok, C4, nº de temporadas epidêmicas,
Pearson (nessa ordem, sem pesos).

Saídas: outputs/triagem/triagem.csv, outputs/triagem/temporadas_grandes.csv
"""
import numpy as np
import pandas as pd

from common import OUTPUTS, PROCESSED, RAW, epiweek_start

OUT = OUTPUTS / "triagem"
N_SEMANAS = (epiweek_start(2026, 1) - epiweek_start(2014, 1)).days // 7  # 627

u = pd.read_csv(OUT / "universo.csv", dtype={"CD_MUN": str})
sin = pd.read_parquet(PROCESSED / "sinan_nacional_mun_se.parquet")
sin = sin[(sin.se_codigo // 100).between(2014, 2025)]

linhas, temporadas = [], []
for r in u.itertuples():
    s = sin[sin.ibge6 == r.CD_MUN[:6]].groupby("se_codigo").provaveis.sum()
    p = RAW / "infodengue_grandes" / f"{r.CD_MUN}.csv"
    if p.exists() and p.stat().st_size > 100:
        info = pd.read_csv(p).set_index("SE")
        info = info[(info.index // 100 >= 2014) & (info.index // 100 <= 2025)]
    else:  # sem dado do InfoDengue: C1 falha
        info = pd.DataFrame({"casos": pd.Series(dtype=float), "casprov": pd.Series(dtype=float)}, index=pd.Index([], dtype="int64", name="SE"))
    w = info[["casos", "casprov"]].join(s.rename("sinan"), how="outer").fillna({"sinan": 0})
    w["ano"] = w.index // 100
    g = w.groupby("ano")
    t = pd.DataFrame({"sinan": g.sinan.sum(), "casprov": g.casprov.sum(min_count=1), "pico": g.sinan.max()})
    t["inc"] = 1e5 * t.sinan / r.pop_2022
    t["razao"] = t.sinan / t.casprov
    t["epidemica"] = (t.inc > 300) & (t.pico >= 20)
    temporadas.append(t.reset_index().assign(CD_MUN=r.CD_MUN, NM_MUN=r.NM_MUN))
    anos_sinan = int((t.sinan > 0).sum())
    sem_info = int(info.casos.notna().sum()) if len(info) else 0
    c1 = anos_sinan == 12 and sem_info == N_SEMANAS
    c2 = bool(t.epidemica.any())
    grandes = t[t.casprov >= 100]
    c3 = bool(len(grandes) and (grandes.razao >= 0.5).all())
    x = w.dropna(subset=["casprov"])
    pear = float(np.corrcoef(x.sinan, x.casprov)[0, 1]) if len(x) > 10 and x.casprov.std() > 0 else np.nan
    c4 = max(r.cob_bairros if r.n_bairros > 1 else 0, r.cob_subdistritos) >= 0.95
    ep = t[t.epidemica]
    linhas.append({
        "CD_MUN": r.CD_MUN, "NM_MUN": r.NM_MUN, "UF": r.CD_UF, "pop_2022": int(r.pop_2022), "n_setores": r.n_setores,
        "n_bairros_ibge": r.n_bairros, "cob_bairros": r.cob_bairros, "n_subdistritos": r.n_subdistritos, "cob_subdistritos": r.cob_subdistritos,
        "anos_com_sinan": anos_sinan, "semanas_infodengue": sem_info,
        "C1_completude": c1, "C2_temporada_epidemica": c2, "C3_concordancia_ok": c3, "C4_divisao_intramunicipal": c4,
        "n_temporadas_epidemicas": len(ep), "temporadas": ", ".join(f"{a} ({int(v.sinan)}; {v.inc:.0f}/100k)" for a, v in ep.iterrows()),
        "razao_sinan_casprov_mediana": round(float(t.razao.median()), 2) if t.razao.notna().any() else np.nan,
        "razao_min_anos_casprov100": round(float(grandes.razao.min()), 2) if len(grandes) else np.nan,
        "pearson_semanal": round(pear, 4),
        "provaveis_2014_2025": int(t.sinan.sum()),
    })

d = pd.DataFrame(linhas)
d["aprovado_C1_C2"] = d.C1_completude & d.C2_temporada_epidemica
d = d.sort_values(["aprovado_C1_C2", "C3_concordancia_ok", "C4_divisao_intramunicipal", "n_temporadas_epidemicas", "pearson_semanal"],
                  ascending=False).reset_index(drop=True)
d.insert(0, "posicao", np.where(d.aprovado_C1_C2, np.arange(1, len(d) + 1), np.nan))
d.to_csv(OUT / "triagem.csv", index=False)
pd.concat(temporadas).to_csv(OUT / "temporadas_grandes.csv", index=False)

pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 30)
print("universo:", len(d), "| C1:", d.C1_completude.sum(), "| C2:", d.C2_temporada_epidemica.sum(),
      "| C1&C2:", d.aprovado_C1_C2.sum(), "| +C3:", (d.aprovado_C1_C2 & d.C3_concordancia_ok).sum(),
      "| +C3+C4:", (d.aprovado_C1_C2 & d.C3_concordancia_ok & d.C4_divisao_intramunicipal).sum())
cols = ["posicao", "NM_MUN", "UF", "pop_2022", "C3_concordancia_ok", "C4_divisao_intramunicipal", "n_bairros_ibge", "n_subdistritos",
        "n_temporadas_epidemicas", "pearson_semanal", "razao_sinan_casprov_mediana", "razao_min_anos_casprov100"]
print(d[cols].head(25).to_string(index=False))
for cod in ["3549904", "2611606", "5300108", "3146107", "3304201"]:
    x = d[d.CD_MUN == cod]
    if len(x):
        print(x[["posicao"] + cols[1:] + ["C1_completude", "C2_temporada_epidemica", "temporadas"]].to_string(index=False, header=True))
