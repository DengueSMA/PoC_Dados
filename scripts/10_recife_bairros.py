"""Casos de dengue por bairro x semana em Recife (portal de dados abertos da
Prefeitura do Recife), com salvaguardas de privacidade.

Fonte: https://dados.recife.pe.gov.br/dataset/casos-de-dengue-zika-e-chikungunya
(licença ODbL). ATENÇÃO (LGPD): os CSVs publicados trazem logradouro, CEP,
data de nascimento, número da notificação e unidade/hospital. Este script:
  - lê APENAS as colunas necessárias à agregação (usecols), de modo que campos
    identificadores nunca são carregados;
  - não grava o arquivo bruto em disco (download em memória);
  - publica somente contagens agregadas por bairro x semana epidemiológica.

Saídas: data/processed/recife_bairro_semana.csv
        outputs/recife/resumo_anual.csv, outputs/recife/pareamento_bairros_ibge.csv
"""
import io
import time
import unicodedata

import geopandas as gpd
import pandas as pd
import requests

from common import OUTPUTS, PROCESSED, UA

PACOTE = "casos-de-dengue-zika-e-chikungunya"
API = "https://dados.recife.pe.gov.br/api/3/action/package_show"
COLS = {"NU_ANO", "SEM_PRI", "SEM_NOT", "CLASSI_FIN", "CRITERIO", "ID_MN_RESI", "ID_DISTRIT", "ID_BAIRRO", "NM_BAIRRO", "TPAUTOCTO"}
# Arquivos 2013-2020 usam outro esquema (nomes descritivos), documentado no recurso
# "Metadados dos Casos Confirmados de Dengue a partir de 2016". Os campos
# co_geo_campo_1/2 ("Campo para Geo-Referenciamento") NÃO são lidos.
ESQUEMA_ANTIGO = {
    "ds_semana_sintoma": "SEM_PRI", "ds_semana_notificacao": "SEM_NOT", "notificacao_ano": "NU_ANO",
    "co_municipio_residencia": "ID_MN_RESI", "co_distrito_residencia": "ID_DISTRIT",
    "co_bairro_residencia": "ID_BAIRRO", "no_bairro_residencia": "NM_BAIRRO",
    "tp_classificacao_final": "CLASSI_FIN", "tp_criterio_confirmacao": "CRITERIO",
    "tp_autoctone_residencia": "TPAUTOCTO",
}
OUT = OUTPUTS / "recife"
OUT.mkdir(parents=True, exist_ok=True)


def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper().strip()
    return " ".join(s.replace("-", " ").split())


meta = requests.get(API, params={"id": PACOTE}, headers=UA, timeout=60).json()["result"]
recursos = [r for r in meta["resources"] if "dengue" in (r.get("name") or "").lower() and r.get("format", "").upper() == "CSV"]
partes, info = [], []
def baixa(url):
    for i in range(4):  # o servidor do portal reseta conexões com frequência
        try:
            return requests.get(url, headers=UA, timeout=300).content
        except requests.RequestException as e:
            print("  tentativa", i + 1, "falhou:", repr(e)[:120])
            time.sleep(20 * (i + 1))
    raise RuntimeError(f"falha ao baixar {url}")


def coluna_util(c):
    c = c.strip()
    return c.upper() in COLS or c.lower() in ESQUEMA_ANTIGO


for r in recursos:
    raw = baixa(r["url"])
    txt = None
    for enc in ("utf-8", "latin-1"):
        try:
            txt = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    del raw
    sep = ";" if txt[:3000].count(";") > txt[:3000].count(",") else ","
    df = pd.read_csv(io.StringIO(txt), sep=sep, dtype=str, usecols=coluna_util)
    del txt
    df.columns = [ESQUEMA_ANTIGO.get(c.strip().lower(), c.strip().upper()) for c in df.columns]
    info.append({"recurso": r["name"].strip(), "linhas": len(df), "colunas_lidas": sorted(df.columns),
                 "atualizado": r.get("last_modified") or r.get("created")})
    partes.append(df.assign(recurso=r["name"].strip()))

d = pd.concat(partes, ignore_index=True)
# alguns anos (2015, 2022, 2023) gravam códigos como decimais ("10.0", "5.0", "201512.0")
for c in ["CLASSI_FIN", "CRITERIO", "TPAUTOCTO", "SEM_PRI", "SEM_NOT", "ID_MN_RESI", "ID_BAIRRO", "ID_DISTRIT"]:
    d[c] = d[c].str.strip().str.replace(r"\.0+$", "", regex=True)
d["SE_PRI"] = pd.to_numeric(d.SEM_PRI, errors="coerce")
d["ano_pri"] = d.SE_PRI // 100
d["residente_recife"] = d.ID_MN_RESI.str[:6] == "261160"
d["descartado"] = d.CLASSI_FIN == "5"
d["confirmado"] = d.CLASSI_FIN.isin(["1", "2", "3", "4", "10", "11", "12"])
d["bairro_norm"] = d.NM_BAIRRO.map(norm, na_action="ignore")

# ---- pareamento de nomes de bairro com a malha do IBGE (Censo 2022) ----
ib = gpd.read_file(PROCESSED / "ibge" / "recife_bairros.gpkg")[["CD_BAIRRO", "NM_BAIRRO", "v0001"]]
ib["bairro_norm"] = ib.NM_BAIRRO.map(norm)
r = d[d.residente_recife]
cont = r.groupby("bairro_norm").size().rename("notificacoes").reset_index()
par = cont.merge(ib, on="bairro_norm", how="left")
par.to_csv(OUT / "pareamento_bairros_ibge.csv", index=False)
casou = par.CD_BAIRRO.notna()
print(f"bairros distintos nos dados: {len(par)}; casam com IBGE: {casou.sum()} "
      f"({100 * par.notificacoes[casou].sum() / par.notificacoes.sum():.1f}% das notificações)")
print("não casados (top 15):", par[~casou].sort_values("notificacoes", ascending=False).head(15)[["bairro_norm", "notificacoes"]].values.tolist())
print("bairros IBGE sem nenhuma notificação:", sorted(set(ib.bairro_norm) - set(par.bairro_norm))[:20])

# ---- agregado bairro x semana (somente residentes em Recife) ----
r = r.merge(ib[["bairro_norm", "CD_BAIRRO"]], on="bairro_norm", how="left")
agg = (r.groupby(["CD_BAIRRO", "bairro_norm", "SE_PRI"], dropna=False)
        .agg(notificados=("CLASSI_FIN", "size"), provaveis=("descartado", lambda s: int((~s).sum())),
             confirmados=("confirmado", "sum"))
        .reset_index())
agg.to_csv(PROCESSED / "recife_bairro_semana.csv", index=False)

# ---- resumo anual ----
res = (d.groupby("ano_pri").agg(registros=("CLASSI_FIN", "size"), residentes=("residente_recife", "sum"),
                                descartados=("descartado", "sum"), confirmados=("confirmado", "sum"),
                                classi_vazio=("CLASSI_FIN", lambda s: int(s.isna().sum())),
                                bairro_vazio=("NM_BAIRRO", lambda s: int(s.isna().sum())))
       .reset_index())
res["provaveis_residentes"] = d[d.residente_recife & ~d.descartado].groupby("ano_pri").size().reindex(res.ano_pri).values
res.to_csv(OUT / "resumo_anual.csv", index=False)
xt = pd.crosstab(d.ano_pri, d.CLASSI_FIN.fillna("vazio"))
xt = xt[xt.index >= 2013]
xt.to_csv(OUT / "classi_fin_por_ano.csv")
print(xt.to_string())
pd.DataFrame(info).to_csv(OUT / "recursos_lidos.csv", index=False)
print(pd.DataFrame(info).to_string(index=False))
print(res.to_string(index=False))
