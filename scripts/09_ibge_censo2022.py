"""População e malhas do Censo 2022 (IBGE) por setor censitário e por bairro
para os municípios candidatos.

Fontes (FTP oficial do IBGE):
  - Agregados por setores / bairros, arquivo "básico" (população, domicílios):
    https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios/
  - Malhas de setores e bairros (GeoPackage por UF):
    https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_de_setores_censitarios__divisoes_intramunicipais/censo_2022/

Saída: data/processed/ibge/<municipio>_{setores,bairros}.gpkg (malha + população)
       outputs/ibge/resumo_municipios.csv
"""
import io
import re
import zipfile

import geopandas as gpd
import pandas as pd
import requests

from common import OUTPUTS, PROCESSED, RAW, UA, download

AGR = "https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios/"
GEO = "https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_de_setores_censitarios__divisoes_intramunicipais/censo_2022/"
CANDIDATOS = {
    "sao_jose_dos_campos": ("SP", 3549904),
    "ouro_preto": ("MG", 3146107),
    "resende": ("RJ", 3304201),
    "recife": ("PE", 2611606),
}
OUT = PROCESSED / "ibge"
OUT.mkdir(parents=True, exist_ok=True)
(OUTPUTS / "ibge").mkdir(parents=True, exist_ok=True)


def le_zip_csv(path):
    with zipfile.ZipFile(path) as z:
        nome = [n for n in z.namelist() if n.lower().endswith(".csv")][0]
        with z.open(nome) as f:
            raw = f.read()
    for enc in ("utf-8", "latin-1"):
        try:
            txt = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    return pd.read_csv(io.StringIO(txt), sep=";", dtype=str)


def lista(url):
    t = requests.get(url, headers=UA, timeout=60).text
    return [n for n in re.findall(r'href="([^"?][^"]*)"', t) if not n.startswith(("http", "/"))]


setor_zip = download(AGR + "Agregados_por_Setor_csv/Agregados_por_setores_basico_BR_20260520.zip", RAW / "ibge" / "Agregados_por_setores_basico_BR_20260520.zip")
bairro_zip = download(AGR + "Agregados_por_Bairro_csv/Agregados_por_bairros_basico_BR_20260520.zip", RAW / "ibge" / "Agregados_por_bairros_basico_BR_20260520.zip")
download(AGR + "dicionario_de_dados_agregados_por_setores_censitarios_20260520.xlsx", RAW / "ibge" / "dicionario_agregados_setores_20260520.xlsx")
ag_setor = le_zip_csv(setor_zip)
ag_bairro = le_zip_csv(bairro_zip)
print("agregados setor:", ag_setor.shape, list(ag_setor.columns)[:20])
print("agregados bairro:", ag_bairro.shape, list(ag_bairro.columns)[:20])

resumo = []
for mun, (uf, cod) in CANDIDATOS.items():
    linha = {"municipio": mun, "uf": uf, "ibge7": cod}
    for nivel, ag, chave in (("setores", ag_setor, "CD_SETOR"), ("bairros", ag_bairro, "CD_BAIRRO")):
        arqs = [a for a in lista(f"{GEO}{nivel}/gpkg/UF/{uf}/") if a.endswith((".gpkg", ".zip"))]
        dest = download(f"{GEO}{nivel}/gpkg/UF/{uf}/{arqs[0]}", RAW / "ibge" / "malhas" / arqs[0])
        if dest.suffix == ".zip":
            with zipfile.ZipFile(dest) as z:
                gp = [n for n in z.namelist() if n.endswith(".gpkg")][0]
                z.extract(gp, dest.parent)
                dest = dest.parent / gp
        g = gpd.read_file(dest, where=f"CD_MUN = '{cod}'")
        a = ag[ag["CD_MUN"] == str(cod)] if "CD_MUN" in ag.columns else ag[ag[chave].str[:7] == str(cod)]
        g = g.merge(a[[chave] + [c for c in a.columns if c.startswith("v0")]], on=chave, how="left")
        g.to_file(OUT / f"{mun}_{nivel}.gpkg", driver="GPKG")
        pop = pd.to_numeric(g.get("v0001"), errors="coerce")
        linha.update({
            f"n_{nivel}": len(g),
            f"pop_{nivel}_v0001": int(pop.sum()) if pop is not None else None,
            f"{nivel}_sem_populacao": int(pop.isna().sum()) if pop is not None else None,
            f"crs_{nivel}": str(g.crs),
            f"arquivo_malha_{nivel}": arqs[0],
        })
        if nivel == "bairros":
            linha["exemplos_bairros"] = "; ".join(g.sort_values("v0001", key=lambda s: -pd.to_numeric(s, errors="coerce")).get("NM_BAIRRO", pd.Series()).head(5).astype(str))
    resumo.append(linha)
    print(linha)

pd.DataFrame(resumo).to_csv(OUTPUTS / "ibge" / "resumo_municipios.csv", index=False)
