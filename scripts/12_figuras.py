"""Figuras do relatório (PNG em docs/figuras/)."""
import geopandas as gpd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from common import OUTPUTS, PROCESSED, ROOT  # noqa: E402

FIG = ROOT / "docs" / "figuras"
FIG.mkdir(parents=True, exist_ok=True)
AZUL, LARANJA = "#2a78d6", "#eb6834"
SUP, TXT, TXT2, GRADE = "#fcfcfb", "#0b0b0b", "#52514e", "#e6e5e0"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": GRADE, "axes.labelcolor": TXT2, "xtick.color": TXT2,
                     "ytick.color": TXT2, "axes.facecolor": SUP, "figure.facecolor": SUP, "axes.grid": True,
                     "grid.color": GRADE, "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False})

# ---- Figura 1: SJC semanal, notificados (InfoDengue = Moreira R1) x prováveis (SINAN público) ----
s = pd.read_csv(OUTPUTS / "comparacao" / "semanal_todas_fontes.csv")
s = s[(s.municipio == "sao_jose_dos_campos") & (s.SE <= 202552)].copy()
s["data"] = pd.to_datetime(pd.read_csv(PROCESSED / "infodengue_sao_jose_dos_campos.csv").set_index("SE")
                           .loc[s.SE, "data_iniSE"].values, unit="ms", errors="coerce")
if s["data"].isna().all():
    s["data"] = pd.to_datetime(pd.read_csv(PROCESSED / "infodengue_sao_jose_dos_campos.csv").set_index("SE").loc[s.SE, "data_iniSE"].values)
fig, ax = plt.subplots(figsize=(10, 4.2))
ax.plot(s.data, s.info_casos.clip(lower=0.5), color=AZUL, lw=1.6, label="Notificados (InfoDengue `casos` = Moreira R1)")
ax.plot(s.data, s.sinan_pri_registros.clip(lower=0.5), color=LARANJA, lw=1.6, label="Prováveis (SINAN público, SE de sintomas)")
ax.set_yscale("log")
ax.set_ylabel("casos por semana (escala log)")
ax.set_title("São José dos Campos, 2014–2025: notificados vs. prováveis", loc="left", color=TXT, fontsize=12)
x_lab = s.data.iloc[int(len(s) * 0.27)]
ax.annotate("notificados", (x_lab, s.info_casos.iloc[int(len(s) * 0.27)]), xytext=(0, 10), textcoords="offset points", color=TXT2)
ax.annotate("prováveis", (x_lab, max(s.sinan_pri_registros.iloc[int(len(s) * 0.27)], 1)), xytext=(0, -14), textcoords="offset points", color=TXT2)
ax.legend(frameon=False, loc="upper left")
fig.tight_layout()
fig.savefig(FIG / "fig1_sjc_notificados_vs_provaveis.png", dpi=150)
plt.close(fig)

# ---- Figura 2: Recife, incidência de prováveis por bairro, temporada 2015 ----
rb = pd.read_csv(PROCESSED / "recife_bairro_semana.csv")
rb = rb[(rb.SE_PRI // 100 == 2015) & rb.CD_BAIRRO.notna()]
por_bairro = rb.groupby("CD_BAIRRO").provaveis.sum()
g = gpd.read_file(PROCESSED / "ibge" / "recife_bairros.gpkg")
g["CD_BAIRRO"] = g.CD_BAIRRO.astype("int64")
por_bairro.index = por_bairro.index.astype("int64")
g = g.dissolve(by="CD_BAIRRO", aggfunc={"NM_BAIRRO": "first", "v0001": "first"}).reset_index()
g["provaveis"] = g.CD_BAIRRO.map(por_bairro).fillna(0)
g["inc"] = 1e5 * g.provaveis / pd.to_numeric(g.v0001)
fig, ax = plt.subplots(figsize=(6.5, 7.5))
# O bairro "Recife" (centro antigo, ~540 hab.) tem incidência ~25 mil/100 mil, provável
# efeito de endereços inespecíficos; a escala é limitada no percentil 95 para não achatar o resto.
vmax = g.inc.quantile(0.95)
g.plot(column="inc", cmap="Blues", vmin=0, vmax=vmax, edgecolor=SUP, linewidth=0.5, legend=True, ax=ax,
       legend_kwds={"label": "prováveis por 100 mil hab. (2015; escala cortada no p95)", "shrink": 0.6})
ax.set_axis_off()
ax.set_title("Recife, 2015: incidência de dengue por bairro\n(portal municipal agregado; população Censo 2022)", loc="left", color=TXT, fontsize=11)
fig.tight_layout()
fig.savefig(FIG / "fig2_recife_incidencia_bairro_2015.png", dpi=150)
plt.close(fig)
g[["CD_BAIRRO", "NM_BAIRRO", "v0001", "provaveis", "inc"]].sort_values("inc", ascending=False).to_csv(OUTPUTS / "recife" / "incidencia_bairro_2015.csv", index=False)
print("ok", list(FIG.iterdir()))
