"""Protótipo do conjunto final consumido pelo simulador (ver docs/DICIONARIO_DADOS.md).

Gera, para os cenários "SJC (município)" e "Recife (bairro)":
  outputs/final/casos_semanais.csv   - casos por unidade espacial x semana epidemiológica
  outputs/final/populacao.csv        - população Censo 2022 por unidade espacial
  outputs/final/clima_semanal.csv    - temperatura/umidade semanais (InfoDengue), opcional
  outputs/final/malha_<cenario>.gpkg - polígonos das unidades (EPSG:4674)
  outputs/final/metadados.json       - proveniência, datas de extração, definições
Somente dados agregados; nenhuma informação individual é gravada.
"""
import datetime as dt
import json

import geopandas as gpd
import pandas as pd

from common import OUTPUTS, PROCESSED, TODOS_MUNICIPIOS, epiweek_start, ibge6

OUT = OUTPUTS / "final"
OUT.mkdir(parents=True, exist_ok=True)
SE_INI, SE_FIM = 201401, 202552
CONF = ["1", "2", "3", "4", "10", "11", "12"]


def calendario():
    linhas = []
    for ano in range(SE_INI // 100, SE_FIM // 100 + 1):
        w = 1
        while epiweek_start(ano, w) < epiweek_start(ano + 1, 1):
            linhas.append({"ano_epi": ano, "se_epi": w, "se_codigo": ano * 100 + w, "data_inicio_se": epiweek_start(ano, w).isoformat()})
            w += 1
    return pd.DataFrame(linhas)


cal = calendario()
sinan = pd.concat([pd.read_parquet(p) for p in sorted((PROCESSED / "sinan_ftp").glob("DENG_*_municipios.parquet"))], ignore_index=True)
sinan["se_codigo"] = pd.to_numeric(sinan.SEM_PRI, errors="coerce")

casos, pops, climas = [], [], []

# ---------- Cenário A: São José dos Campos, unidade = município ----------
m = TODOS_MUNICIPIOS["sao_jose_dos_campos"]
s = sinan[sinan.ID_MN_RESI == ibge6(m["ibge7"])]
g = s.groupby("se_codigo")
sem = pd.DataFrame({"provaveis": g.size(), "confirmados": g.CLASSI_FIN.apply(lambda x: x.isin(CONF).sum()),
                    "confirmados_lab": g.apply(lambda x: (x.CLASSI_FIN.isin(CONF) & (x.CRITERIO == "1")).sum(), include_groups=False)})
info = pd.read_csv(PROCESSED / "infodengue_sao_jose_dos_campos.csv").set_index("SE")
a = cal.merge(sem, left_on="se_codigo", right_index=True, how="left").fillna({"provaveis": 0, "confirmados": 0, "confirmados_lab": 0})
a["notificados"] = a.se_codigo.map(info.casos)
a = a.assign(cenario="sjc_municipio", cod_municipio_ibge7=m["ibge7"], tipo_unidade="municipio", cod_unidade=str(m["ibge7"]),
             data_referencia="inicio_sintomas", fonte_provaveis="SINAN/DATASUS FTP (DENGBRaa.dbc)",
             fonte_notificados="InfoDengue API alertcity (casos)")
casos.append(a)
clim = info.loc[info.index.isin(cal.se_codigo), ["tempmin", "tempmed", "tempmax", "umidmed"]].reset_index().rename(columns={"SE": "se_codigo"})
climas.append(clim.assign(cenario="sjc_municipio", cod_municipio_ibge7=m["ibge7"], fonte="InfoDengue API alertcity"))
set_ = gpd.read_file(PROCESSED / "ibge" / "sao_jose_dos_campos_setores.gpkg")
pops.append(pd.DataFrame({"cenario": "sjc_municipio", "cod_municipio_ibge7": m["ibge7"], "tipo_unidade": "setor_censitario",
                          "cod_unidade": set_.CD_SETOR.astype(str), "nome_unidade": None,
                          "populacao_2022": pd.to_numeric(set_.v0001, errors="coerce").astype("Int64"),
                          "area_km2": set_.to_crs(5880).area / 1e6}))
set_[["CD_SETOR", "CD_MUN", "CD_DIST", "SITUACAO", "v0001", "geometry"]].to_file(OUT / "malha_sjc_setores.gpkg", driver="GPKG")

# ---------- Cenário B: Recife, unidade = bairro ----------
m = TODOS_MUNICIPIOS["recife"]
rb = pd.read_csv(PROCESSED / "recife_bairro_semana.csv").rename(columns={"SE_PRI": "se_codigo"})
rb = rb[rb.CD_BAIRRO.notna()]
rb["CD_BAIRRO"] = rb.CD_BAIRRO.astype("int64").astype(str)
bai = gpd.read_file(PROCESSED / "ibge" / "recife_bairros.gpkg")
bai["CD_BAIRRO"] = bai.CD_BAIRRO.astype(str)
bai = bai.dissolve(by="CD_BAIRRO", aggfunc={"NM_BAIRRO": "first", "v0001": "first"}).reset_index()
grade = cal.merge(bai[["CD_BAIRRO"]], how="cross")
b = grade.merge(rb[["CD_BAIRRO", "se_codigo", "notificados", "provaveis", "confirmados"]],
                left_on=["CD_BAIRRO", "se_codigo"], right_on=["CD_BAIRRO", "se_codigo"], how="left")
b[["notificados", "provaveis", "confirmados"]] = b[["notificados", "provaveis", "confirmados"]].fillna(0)
b = b.rename(columns={"CD_BAIRRO": "cod_unidade"}).assign(
    cenario="recife_bairro", cod_municipio_ibge7=m["ibge7"], tipo_unidade="bairro", confirmados_lab=pd.NA,
    data_referencia="inicio_sintomas", fonte_provaveis="Portal de Dados Abertos do Recife (agregado por bairro)",
    fonte_notificados="Portal de Dados Abertos do Recife (inclui descartados)")
casos.append(b)
info_r = pd.read_csv(PROCESSED / "infodengue_recife.csv").set_index("SE")
clim = info_r.loc[info_r.index.isin(cal.se_codigo), ["tempmin", "tempmed", "tempmax", "umidmed"]].reset_index().rename(columns={"SE": "se_codigo"})
climas.append(clim.assign(cenario="recife_bairro", cod_municipio_ibge7=m["ibge7"], fonte="InfoDengue API alertcity"))
pops.append(pd.DataFrame({"cenario": "recife_bairro", "cod_municipio_ibge7": m["ibge7"], "tipo_unidade": "bairro",
                          "cod_unidade": bai.CD_BAIRRO, "nome_unidade": bai.NM_BAIRRO,
                          "populacao_2022": pd.to_numeric(bai.v0001, errors="coerce").astype("Int64"),
                          "area_km2": bai.to_crs(5880).area / 1e6}))
bai[["CD_BAIRRO", "NM_BAIRRO", "v0001", "geometry"]].to_file(OUT / "malha_recife_bairros.gpkg", driver="GPKG")

cols = ["cenario", "cod_municipio_ibge7", "tipo_unidade", "cod_unidade", "ano_epi", "se_epi", "se_codigo", "data_inicio_se",
        "data_referencia", "notificados", "provaveis", "confirmados", "confirmados_lab"]
c = pd.concat(casos, ignore_index=True)[cols]
for k in ["notificados", "provaveis", "confirmados", "confirmados_lab"]:
    c[k] = pd.to_numeric(c[k], errors="coerce").astype("Int64")
c.to_csv(OUT / "casos_semanais.csv", index=False)
p = pd.concat(pops, ignore_index=True)
p["area_km2"] = p.area_km2.round(4)
p.to_csv(OUT / "populacao.csv", index=False)
cl = pd.concat(climas, ignore_index=True)
for k in ["tempmin", "tempmed", "tempmax", "umidmed"]:
    cl[k] = pd.to_numeric(cl[k], errors="coerce").round(2)
cl.to_csv(OUT / "clima_semanal.csv", index=False)

meta = {
    "gerado_em": dt.datetime.now().isoformat(timespec="seconds"),
    "periodo": [SE_INI, SE_FIM],
    "definicoes": {
        "notificados": "todas as notificações de dengue (inclui descartadas). SJC: InfoDengue `casos`; Recife: portal municipal.",
        "provaveis": "notificações não descartadas (CLASSI_FIN != 5), inclui inconclusivas (8) e em investigação (vazio). "
                     "SJC: microdado público do SINAN (que já exclui descartados); Recife: portal municipal.",
        "confirmados": "CLASSI_FIN em {1,2,3,4,10,11,12}",
        "confirmados_lab": "confirmados com CRITERIO=1 (laboratório); só no cenário SJC",
        "data_referencia": "semana epidemiológica de início dos sintomas (SEM_PRI), residência do paciente",
    },
    "fontes_por_cenario": {
        "sjc_municipio": {"notificados": "InfoDengue API alertcity, coluna `casos`",
                          "provaveis/confirmados": "SINAN/DATASUS FTP DENGBRaa.dbc (residência = 354990)",
                          "populacao/malha": "IBGE Censo 2022, agregados e malha por setor censitário"},
        "recife_bairro": {"notificados/provaveis/confirmados": "Portal de Dados Abertos do Recife, agregado por bairro",
                          "populacao/malha": "IBGE Censo 2022, agregados e malha por bairro"},
        "clima": "InfoDengue API alertcity (tempmin/tempmed/tempmax/umidmed)",
    },
    "inventario_sinan": pd.read_csv(OUTPUTS / "sinan" / "ftp_inventario.csv")[["ano", "arquivo", "pasta_ftp", "data_arquivo_ftp"]].to_dict("records"),
}
json.dump(meta, open(OUT / "metadados.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(c.groupby("cenario").agg(linhas=("se_codigo", "size"), unidades=("cod_unidade", "nunique"),
                               provaveis=("provaveis", "sum"), notificados=("notificados", "sum")))
print(p.groupby(["cenario", "tipo_unidade"]).agg(n=("cod_unidade", "size"), pop=("populacao_2022", "sum")))
print(cl.groupby("cenario").size())
