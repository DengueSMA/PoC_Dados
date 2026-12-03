"""P18: população, domicílios e setores, direto do zip do Censo 2022 e da malha.

Goiânia e DF estão no escopo. Ouro Preto fica só para documentar a falha 202 × 201 setores.
Saída: saidas/p18_censo.csv
"""
import io
import zipfile
from pathlib import Path

from caminhos import DATA_DIR, PESQUISA_DIR, RAW, REVAL_DIR, TMP_DIR, usar_pylib  # noqa: F401

import pandas as pd
import pyogrio

IBGE = RAW / "ibge"
OUT = Path(__file__).parent / "saidas"
MUN = {"5208707": ("Goiânia", "GO"), "5300108": ("Brasília", "DF"), "3146107": ("Ouro Preto (só registro de falha)", "MG")}
z = zipfile.ZipFile(IBGE / "Agregados_por_setores_basico_BR_20260520.zip")
nome = [n for n in z.namelist() if n.lower().endswith(".csv")][0]
a = pd.read_csv(io.BytesIO(z.read(nome)), sep=";", dtype=str, encoding="latin-1", usecols=lambda c: c.upper() in ("CD_SETOR", "CD_MUN", "V0001", "V0002"))
a.columns = [c.upper() for c in a.columns]
print("setores no Brasil", len(a), "únicos", a.CD_SETOR.nunique())
linhas = []
for cod, (nm, uf) in MUN.items():
    x = a[a.CD_MUN == cod]
    m = pyogrio.read_dataframe(IBGE / "malhas" / f"{uf}_setores_CD2022.gpkg", where=f"CD_MUN = '{cod}'", columns=["CD_SETOR"], read_geometry=False)
    linhas.append({
        "municipio": nm, "pop_soma_v0001": int(pd.to_numeric(x.V0001, errors="coerce").sum()), "domicilios_v0002": int(pd.to_numeric(x.V0002, errors="coerce").sum()),
        "setores_agregados": len(x), "setores_unicos_agregados": x.CD_SETOR.nunique(), "linhas_malha": len(m), "setores_unicos_malha": m.CD_SETOR.nunique(),
        "setores_repetidos_malha": ";".join(sorted(m.CD_SETOR[m.CD_SETOR.duplicated()].unique())),
    })
t = pd.DataFrame(linhas)
t.to_csv(OUT / "p18_censo.csv", index=False)
print(t.T.to_string())
