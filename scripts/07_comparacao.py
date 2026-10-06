"""Validação cruzada: Moreira et al. (v1/v2) x InfoDengue (API, hoje) x SINAN
(microdados públicos do FTP, extração própria) e checagem das ferramentas
(extração própria x PySUS x microdatasus) no recorte SJC/2015.

Definições usadas para o SINAN público (município de residência):
  - "registros": todas as linhas do arquivo. O arquivo público NÃO contém
    descartados (CLASSI_FIN=5), logo equivale a casos prováveis + inconclusivos
    + em investigação (CLASSI_FIN vazio).
  - "confirmados": CLASSI_FIN em {1,2,3,4 (fichas antigas), 10, 11, 12}.
  - "conf_lab": confirmados com CRITERIO=1.
  - "autoctones": TPAUTOCTO=1.

Saídas em outputs/comparacao/.
"""
import json

import numpy as np
import pandas as pd

from common import MUNICIPIOS, OUTPUTS, PROCESSED, RECORTE_ANO, RECORTE_MUNICIPIO, ibge6

OUT = OUTPUTS / "comparacao"
OUT.mkdir(parents=True, exist_ok=True)
CONF = {"1", "2", "3", "4", "10", "11", "12"}
ANOS = range(2014, 2027)


def carrega_sinan():
    partes = []
    for ano in ANOS:
        p = PROCESSED / "sinan_ftp" / f"DENG_{ano}_municipios.parquet"
        if p.exists():
            partes.append(pd.read_parquet(p).assign(arquivo_ano=ano))
    df = pd.concat(partes, ignore_index=True)
    cols = [c for c in df.columns if c != "arquivo_ano"]
    dup_entre_arquivos = int(df.duplicated(subset=cols).sum())
    return df, dup_entre_arquivos


sinan, dup_entre_arquivos = carrega_sinan()
sinan["confirmado"] = sinan.CLASSI_FIN.isin(CONF)
sinan["conf_lab"] = sinan.confirmado & (sinan.CRITERIO == "1")
sinan["autoctone"] = sinan.TPAUTOCTO == "1"
sinan["crit1"] = sinan.CRITERIO == "1"
sinan["crit2"] = sinan.CRITERIO == "2"
sinan["hosp1"] = sinan.HOSPITALIZ == "1"
sinan["evo1"] = sinan.EVOLUCAO == "1"
sinan["obito_dengue"] = sinan.EVOLUCAO == "2"
sinan["obito_outras_invest"] = sinan.EVOLUCAO.isin(["3", "4"])
sinan["SE_PRI"] = pd.to_numeric(sinan.SEM_PRI, errors="coerce")
sinan["SE_NOT"] = pd.to_numeric(sinan.SEM_NOT, errors="coerce")

resumo = {"duplicatas_identicas_entre_arquivos_anuais": dup_entre_arquivos}
anual_all, semanal_all, metricas = [], [], []

for mun, m in MUNICIPIOS.items():
    cod = ibge6(m["ibge7"])
    s = sinan[sinan.ID_MN_RESI == cod]

    # ---------- séries semanais SINAN ----------
    def semanal(col):
        g = s.groupby(col)
        return pd.DataFrame({
            "registros": g.size(), "confirmados": g.confirmado.sum(),
            "conf_lab": g.conf_lab.sum(), "autoctones": g.autoctone.sum(),
        })
    pri = semanal("SE_PRI").add_prefix("sinan_pri_")
    notif = semanal("SE_NOT").add_prefix("sinan_not_")

    info = pd.read_csv(PROCESSED / f"infodengue_{mun}.csv").set_index("SE")
    mor = pd.read_csv(PROCESSED / "moreira_r1_v1_v2_com_se.csv")
    mor = mor[mor.municipio == mun]
    mor["SE"] = mor.ano * 100 + mor.se
    mv1 = mor[mor.versao == "v1"].set_index("SE")["cases"].rename("moreira_v1")
    mv2 = mor[mor.versao == "v2"].set_index("SE")["cases"].rename("moreira_v2")

    w = info[["casos", "casprov", "casos_est", "pop", "tempmed"]].rename(columns={
        "casos": "info_casos", "casprov": "info_casprov", "casos_est": "info_casos_est",
        "pop": "info_pop", "tempmed": "info_tempmed"})
    w = w.join([mv1, mv2, pri, notif], how="left")
    w.index.name = "SE"
    w = w[(w.index >= 201401)]
    w["ano"] = w.index // 100
    for c in [c for c in w.columns if c.startswith("sinan_")]:
        w[c] = w[c].fillna(0).astype(int)
    w.insert(0, "municipio", mun)
    semanal_all.append(w.reset_index())

    # ---------- métricas semanais (2014-2024, período comum completo) ----------
    def met(a, b, nome_a, nome_b, faixa=(201401, 202452)):
        x = w.loc[(w.index >= faixa[0]) & (w.index <= faixa[1]), [a, b]].dropna()
        d = x[a] - x[b]
        return {"municipio": mun, "serie_a": nome_a, "serie_b": nome_b, "semanas": len(x),
                "semanas_diferentes": int((d != 0).sum()), "soma_a": int(x[a].sum()), "soma_b": int(x[b].sum()),
                "MAE": round(float(d.abs().mean()), 2), "max_abs_diff": int(d.abs().max()),
                "SE_max_diff": int(d.abs().idxmax()), "pearson": round(float(x[a].corr(x[b])), 4)}
    metricas += [
        met("moreira_v2", "info_casos", "Moreira v2 R1", "InfoDengue casos (hoje)"),
        met("moreira_v1", "moreira_v2", "Moreira v1 R1", "Moreira v2 R1"),
        met("info_casprov", "sinan_pri_registros", "InfoDengue casprov", "SINAN público por SE início sintomas"),
        met("info_casprov", "sinan_not_registros", "InfoDengue casprov", "SINAN público por SE notificação"),
        met("info_casos", "sinan_pri_registros", "InfoDengue casos", "SINAN público por SE início sintomas"),
        met("moreira_v2", "sinan_pri_registros", "Moreira v2 R1", "SINAN público por SE início sintomas"),
    ]

    # ---------- totais anuais ----------
    r21 = pd.read_csv(PROCESSED / f"moreira_v2_r21_{mun}.csv").set_index("year")
    r22 = pd.read_csv(PROCESSED / f"moreira_v2_r22_{mun}.csv")
    r23 = pd.read_csv(PROCESSED / f"moreira_v2_r23_{mun}.csv")
    g_arq = s.groupby("arquivo_ano")
    a = pd.DataFrame({
        "moreira_v2_R1": w.groupby("ano").moreira_v2.sum(min_count=1),
        "info_casos": w.groupby("ano").info_casos.sum(),
        "info_casprov": w.groupby("ano").info_casprov.sum(),
        "sinan_registros_arquivo": g_arq.size(),
        "sinan_registros_por_ano_SE_PRI": s.groupby(s.SE_PRI // 100).size(),
        "sinan_confirmados_arquivo": g_arq.confirmado.sum(),
        "sinan_conf_lab_arquivo": g_arq.conf_lab.sum(),
        "moreira_v2_R21_autoc": r21.cases_autoc,
        "sinan_autoctones_arquivo": g_arq.autoctone.sum(),
        "moreira_v2_R21_clinical": r21.cases_clinical,
        "sinan_criterio2_arquivo": g_arq.crit2.sum(),
        "moreira_v2_R21_laboratory": r21.cases_laboratory,
        "sinan_criterio1_arquivo": g_arq.crit1.sum(),
        "moreira_v2_R22_hosp1": r22[r22.hospitalization == 1].set_index("year").quantity,
        "sinan_hospitaliz1_arquivo": g_arq.hosp1.sum(),
        "moreira_v2_R23_status1": r23[r23.status == 1].set_index("year").quantity,
        "sinan_evolucao1_arquivo": g_arq.evo1.sum(),
        "moreira_v2_R23_status0": r23[r23.status == 0].set_index("year").quantity,
        "sinan_obito_dengue_arquivo": g_arq.obito_dengue.sum(),
        "sinan_obito_outras_ou_invest_arquivo": g_arq.obito_outras_invest.sum(),
    })
    a = a.loc[[i for i in a.index if 2014 <= i <= 2026]]
    a.index.name = "ano"
    a.insert(0, "municipio", mun)
    a["pct_sinan_sobre_info_casos"] = (100 * a.sinan_registros_arquivo / a.info_casos).round(1)
    a["pct_sinan_sobre_info_casprov"] = (100 * a.sinan_registros_arquivo / a.info_casprov).round(1)
    a["dif_R21autoc_menos_sinan"] = a.moreira_v2_R21_autoc - a.sinan_autoctones_arquivo
    anual_all.append(a.reset_index())

semanal = pd.concat(semanal_all, ignore_index=True)

# Inconsistência lógica: prováveis não podem exceder notificados na mesma semana.
incons = semanal[(semanal.SE // 100 <= 2025) & ((semanal.info_casprov > semanal.info_casos) |
                                           (semanal.sinan_pri_registros > semanal.info_casos))]
incons[["municipio", "SE", "info_casos", "moreira_v2", "info_casprov", "sinan_pri_registros"]].to_csv(
    OUT / "semanas_provaveis_maior_que_notificados.csv", index=False)
resumo["semanas_provaveis_maior_que_notificados"] = incons.groupby("municipio").size().to_dict()
resumo["semanas_notificados_zero_com_provaveis"] = incons[incons.info_casos == 0][["municipio", "SE"]].values.tolist()
anual = pd.concat(anual_all, ignore_index=True)
metr = pd.DataFrame(metricas)
semanal.to_csv(OUT / "semanal_todas_fontes.csv", index=False)
anual.to_csv(OUT / "anual_todas_fontes.csv", index=False)
metr.to_csv(OUT / "metricas_semanais.csv", index=False)

# ---------- checagem das ferramentas no recorte ----------
cod = ibge6(MUNICIPIOS[RECORTE_MUNICIPIO]["ibge7"])
py = json.load(open(OUTPUTS / "sinan" / f"pysus_{RECORTE_ANO}_{cod}_contagens.json", encoding="utf-8"))
md = json.load(open(OUTPUTS / "sinan" / f"microdatasus_{RECORTE_ANO}_{cod}_contagens.json", encoding="utf-8"))
own = sinan[(sinan.arquivo_ano == RECORTE_ANO)]
own_r = own[own.ID_MN_RESI == cod]
inv = pd.read_csv(OUTPUTS / "sinan" / "ftp_inventario.csv").set_index("ano")


def norm(d):
    return {("" if k in ("NA", None) else str(k)): int(v) for k, v in d.items()}


linhas = [("registros Brasil", inv.loc[RECORTE_ANO, "registros_brasil"], py["catalogo"]["registros_brasil"], md["registros_brasil"]),
          ("residência (ID_MN_RESI)", len(own_r), py["catalogo"]["residencia_total"], md["residencia_total"]),
          ("notificação (ID_MUNICIP)", int((own.ID_MUNICIP == cod).sum()), py["catalogo"]["notificacao_total"], md["notificacao_total"])]
for c in ["CLASSI_FIN", "CRITERIO", "TPAUTOCTO", "HOSPITALIZ", "EVOLUCAO", "SEM_PRI", "SEM_NOT", "NU_ANO"]:
    o = norm(own_r[c].value_counts().to_dict())
    p = norm(py["catalogo"][f"residencia_{c}"])
    r = norm(md[f"residencia_{c}"])
    linhas.append((f"tabela de frequência {c} ({len(o)} categorias)", "idêntica" if o == p == r else "DIFERENTE",
                   "idêntica" if p == o else "DIFERENTE", "idêntica" if r == o else "DIFERENTE"))
chk = pd.DataFrame(linhas, columns=["medida", "extracao_propria_ftp", "pysus", "microdatasus"])
chk.to_csv(OUT / "checagem_ferramentas_recorte.csv", index=False)

resumo["checagem_ferramentas"] = chk.to_dict("records")
with open(OUT / "resumo.json", "w", encoding="utf-8") as f:
    json.dump(resumo, f, ensure_ascii=False, indent=1, default=str)

pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 40)
print(resumo)
print(chk.to_string(index=False))
print(metr.to_string(index=False))
cols = ["municipio", "ano", "moreira_v2_R1", "info_casos", "info_casprov", "sinan_registros_arquivo", "sinan_registros_por_ano_SE_PRI",
        "sinan_confirmados_arquivo", "sinan_conf_lab_arquivo", "pct_sinan_sobre_info_casos", "pct_sinan_sobre_info_casprov"]
print(anual[cols].to_string(index=False))
cols2 = ["municipio", "ano", "moreira_v2_R21_autoc", "sinan_autoctones_arquivo", "moreira_v2_R21_clinical", "sinan_criterio2_arquivo",
         "moreira_v2_R21_laboratory", "sinan_criterio1_arquivo", "moreira_v2_R22_hosp1", "sinan_hospitaliz1_arquivo",
         "moreira_v2_R23_status1", "sinan_evolucao1_arquivo", "moreira_v2_R23_status0", "sinan_obito_dengue_arquivo", "sinan_obito_outras_ou_invest_arquivo"]
print(anual[cols2].to_string(index=False))
