"""Auditoria do dataset de Moreira et al. (Zenodo v1 e v2).

- Lê R1/R21/R22/R23 das duas versões para os três municípios.
- Converte o índice contínuo `epi_weeks` em (ano, SE) pelo calendário epidemiológico.
- Checa nulos, duplicatas, negativos, sequências de zeros, saltos semana a semana,
  faixas de temperatura/umidade, diferenças v1 x v2 e coerência R1 x R21.

Saídas em outputs/moreira/.
"""
import json

import numpy as np
import pandas as pd

from common import MUNICIPIOS, OUTPUTS, PROCESSED, RAW, epiweek_start

OUT = OUTPUTS / "moreira"
OUT.mkdir(parents=True, exist_ok=True)

V1_DIR = {"sao_jose_dos_campos": "sao_jose_dos_campos", "ouro_preto": "ouro_preto", "resende": "resende"}
V2_DIR = {"sao_jose_dos_campos": "Sao_Jose_dos_Campos", "ouro_preto": "Ouro_Preto", "resende": "Resende"}


def path(versao, mun, rel):
    if versao == "v1":
        return RAW / "moreira" / "v1" / "datasets" / V1_DIR[mun] / f"{rel.lower()}_{V1_DIR[mun]}.csv"
    return RAW / "moreira" / "v2" / "datasets" / V2_DIR[mun] / f"{rel.upper()}_{V2_DIR[mun]}.csv"


def read_counts_v1(p):
    """v1 grava contagens com '.' como separador de milhar (13.983 = 13983).
    Lemos como texto e removemos o ponto; registramos quantas células tinham ponto."""
    raw = pd.read_csv(p, dtype=str)
    n_dot = int(raw.drop(columns="year").apply(lambda s: s.str.contains(r"\.", na=False)).sum().sum())
    df = raw.copy()
    for c in df.columns:
        df[c] = pd.to_numeric(df[c].str.replace(".", "", regex=False), errors="coerce")
    return df, n_dot


def calendario(n_semanas, ano0=2014):
    """Lista (ano, se, inicio) das n primeiras semanas epidemiológicas a partir de ano0-SE1."""
    out, y, w = [], ano0, 1
    while len(out) < n_semanas:
        ini = epiweek_start(y, w)
        if ini >= epiweek_start(y + 1, 1):
            y, w = y + 1, 1
            continue
        out.append((y, w, ini))
        w += 1
    return out


resumo = {}
r1_all, r21_all = [], []

for mun in MUNICIPIOS:
    res = {}
    # ---------- R1 ----------
    r1v1 = pd.read_csv(path("v1", mun, "r1"), index_col=0).rename(columns={"casos": "cases", "tempmed": "avg_temp", "umidmed": "avg_humid"})
    r1v2 = pd.read_csv(path("v2", mun, "r1"))
    for versao, df in (("v1", r1v1), ("v2", r1v2)):
        cal = calendario(len(df))
        df["ano"] = [c[0] for c in cal]
        df["se"] = [c[1] for c in cal]
        df["inicio_se"] = [c[2] for c in cal]
        idx_ok = bool((df["epi_weeks"].diff().dropna() == 1).all() and df["epi_weeks"].iloc[0] == 1)
        semanas_por_ano = df.groupby("ano").size().to_dict()
        zeros = (df["cases"] == 0).astype(int)
        run = zeros.groupby((zeros != zeros.shift()).cumsum()).transform("sum") * zeros
        # salto semana a semana: razão entre semanas consecutivas, só com base >= 20 casos
        prev = df["cases"].shift(1)
        ratio = df["cases"] / prev.where(prev >= 20)
        saltos = df.loc[(ratio > 3) | (ratio < 1 / 3), ["ano", "se", "cases"]].assign(anterior=prev[(ratio > 3) | (ratio < 1 / 3)])
        res[f"r1_{versao}"] = {
            "linhas": len(df),
            "colunas": list(df.columns[:4]),
            "dtypes": {c: str(df[c].dtype) for c in df.columns[:4]},
            "indice_continuo_1_a_n": idx_ok,
            "primeira_se": f"{df.ano.iloc[0]}-{df.se.iloc[0]:02d}",
            "ultima_se": f"{df.ano.iloc[-1]}-{df.se.iloc[-1]:02d}",
            "semanas_por_ano": semanas_por_ano,
            "nulos": df[["cases", "avg_temp", "avg_humid"]].isna().sum().to_dict(),
            "duplicatas_epi_weeks": int(df["epi_weeks"].duplicated().sum()),
            "linhas_duplicadas_inteiras": int(df[["cases", "avg_temp", "avg_humid"]].duplicated().sum()),
            "casos_negativos": int((df["cases"] < 0).sum()),
            "casos_nao_inteiros": int((df["cases"] % 1 != 0).sum()),
            "semanas_com_zero": int(zeros.sum()),
            "maior_sequencia_zeros": int(run.max()),
            "temp_min_max": [float(df.avg_temp.min()), float(df.avg_temp.max())],
            "umid_min_max": [float(df.avg_humid.min()), float(df.avg_humid.max())],
            "saltos_x3_base20": len(saltos),
            "pico": {"ano": int(df.loc[df.cases.idxmax(), "ano"]), "se": int(df.loc[df.cases.idxmax(), "se"]), "casos": int(df.cases.max())},
            "total_por_ano": df.groupby("ano")["cases"].sum().astype(int).to_dict(),
        }
        saltos.to_csv(OUT / f"r1_saltos_{mun}_{versao}.csv", index=False)
        r1_all.append(df.assign(municipio=mun, versao=versao))

    # diferenças v1 x v2 nas semanas comuns
    n = min(len(r1v1), len(r1v2))
    a, b = r1v1.iloc[:n].reset_index(drop=True), r1v2.iloc[:n].reset_index(drop=True)
    diff = a["cases"] != b["cases"]
    res["r1_v1_vs_v2"] = {
        "semanas_comparadas": n,
        "semanas_casos_diferentes": int(diff.sum()),
        "detalhe": [
            {"ano": int(a.ano[i]), "se": int(a.se[i]), "v1": int(a.cases[i]), "v2": int(b.cases[i])} for i in np.where(diff)[0]
        ][:30],
        "temp_max_abs_diff": float((a.avg_temp - b.avg_temp).abs().max()),
        "umid_max_abs_diff": float((a.avg_humid - b.avg_humid).abs().max()),
    }

    # ---------- R21/R22/R23 ----------
    for rel in ("r21", "r22", "r23"):
        d1, n_dot = read_counts_v1(path("v1", mun, rel))
        d2 = pd.read_csv(path("v2", mun, rel))
        key = ["year"] if rel == "r21" else ["year", d2.columns[1]]
        m = d1.merge(d2, on=key, how="outer", suffixes=("_v1", "_v2"))
        vals = [c for c in d2.columns if c not in key]
        diffs = []
        for c in vals:
            x, y = m[f"{c}_v1"], m[f"{c}_v2"]
            bad = ~((x == y) | (x.isna() & y.isna()))
            for _, row in m[bad].iterrows():
                diffs.append({**{k: (int(row[k]) if pd.notna(row[k]) else None) for k in key}, "campo": c,
                              "v1": None if pd.isna(row[f"{c}_v1"]) else float(row[f"{c}_v1"]),
                              "v2": None if pd.isna(row[f"{c}_v2"]) else float(row[f"{c}_v2"])})
        res[f"{rel}"] = {
            "linhas_v1": len(d1), "linhas_v2": len(d2), "colunas_v2": list(d2.columns),
            "celulas_v1_com_ponto_de_milhar": n_dot,
            "nulos_v2": d2.isna().sum().to_dict(),
            "anos_v2": sorted(d2.year.unique().tolist()),
            "diferencas_v1_v2_apos_corrigir_milhar": diffs,
        }
        d2.assign(municipio=mun).to_csv(PROCESSED / f"moreira_v2_{rel}_{mun}.csv", index=False)
        if rel == "r21":
            r21_all.append(d2.assign(municipio=mun))

    # ---------- coerência R1 (InfoDengue, semanal) x R21 (SINAN, anual) ----------
    r21 = pd.read_csv(path("v2", mun, "r21")).set_index("year")
    tot = r1v2.groupby("ano")["cases"].sum()
    coer = pd.DataFrame({"r1_soma_semanal": tot, "r21_autoctones": r21["cases_autoc"],
                         "r21_clinico": r21["cases_clinical"], "r21_laboratorial": r21["cases_laboratory"]})
    coer["r21_clin_mais_lab"] = coer.r21_clinico.fillna(0) + coer.r21_laboratorial.fillna(0)
    coer["razao_r1_sobre_autoc"] = (coer.r1_soma_semanal / coer.r21_autoctones).round(2)
    coer.index.name = "ano"
    coer.to_csv(OUT / f"coerencia_r1_r21_{mun}.csv")
    res["coerencia_r1_r21"] = coer.reset_index().to_dict(orient="records")
    resumo[mun] = res

pd.concat(r1_all).to_csv(PROCESSED / "moreira_r1_v1_v2_com_se.csv", index=False)
with open(OUT / "auditoria_moreira.json", "w", encoding="utf-8") as f:
    json.dump(resumo, f, ensure_ascii=False, indent=1, default=str)

for mun, r in resumo.items():
    print("=" * 20, mun)
    for k in ("r1_v1", "r1_v2"):
        print(k, {kk: r[k][kk] for kk in r[k] if kk not in ("total_por_ano",)})
    print("v1 x v2:", r["r1_v1_vs_v2"])
    for rel in ("r21", "r22", "r23"):
        print(rel, {k: v for k, v in r[rel].items()})
    print(pd.DataFrame(r["coerencia_r1_r21"]).to_string(index=False))
