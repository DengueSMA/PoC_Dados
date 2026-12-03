"""Teste rápido do ambiente Python da PoC de dados (roda em segundos, sem rede).

Uso: docker compose run --rm poc            (ou: python docker/smoke_test.py)

Confere:
1. importação de cada biblioteca do pipeline e versão igual à fixada nos requirements;
2. bibliotecas nativas (GDAL, PROJ, GEOS) com um ciclo GPKG + reprojeção + Parquet + DuckDB;
3. caminhos de scripts/common.py e revalidacao/caminhos.py e permissão de escrita nas
   pastas montadas;
4. ausência de caminhos fixos de Windows (ex.: "D:/...", "C:\\Users") no código executável
   de scripts/ e revalidacao/r* (revalidacao/cego/ fica de fora: registro histórico).
Sai com código 1 se algo falhar.
"""
from __future__ import annotations

import importlib
import importlib.metadata as md
import os
import platform
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
falhas: list[str] = []


def ok(msg: str) -> None:
    print(f"[ok]    {msg}")


def falha(msg: str) -> None:
    print(f"[FALHA] {msg}")
    falhas.append(msg)


print(f"Python {sys.version.split()[0]} | {platform.platform()} | TZ={os.environ.get('TZ', '-')}")

# 1. Importação e versões -----------------------------------------------------------
print("\n1. Bibliotecas")
MODULOS = [  # (módulo importado, distribuição no PyPI)
    ("pandas", "pandas"), ("numpy", "numpy"), ("pyarrow", "pyarrow"), ("requests", "requests"),
    ("duckdb", "duckdb"), ("dbfread", "dbfread"), ("pyreaddbc", "pyreaddbc"), ("pysus", "pysus"),
    ("geopandas", "geopandas"), ("pyogrio", "pyogrio"), ("shapely", "shapely"), ("pyproj", "pyproj"),
    ("matplotlib", "matplotlib"), ("scipy", "scipy"), ("openpyxl", "openpyxl"), ("pypdf", "pypdf"),
    ("fitz", "pymupdf"),
]
for mod, dist in MODULOS:
    try:
        importlib.import_module(mod)
        ok(f"import {mod:<11} {md.version(dist)}")
    except Exception as e:  # noqa: BLE001
        falha(f"import {mod}: {e!r}")

fixadas: dict[str, str] = {}
for req in ("requirements.txt", "revalidacao/requirements.txt"):
    for linha in (ROOT / req).read_text(encoding="utf-8").splitlines():
        m = re.match(r"^([A-Za-z0-9_.-]+)==(\S+)", linha)
        if m:
            fixadas[m.group(1).lower()] = m.group(2)
diverge = [f"{d}=={v} (instalada {md.version(d)})" for d, v in sorted(fixadas.items()) if md.version(d) != v]
if diverge:
    falha("versões diferentes das fixadas: " + "; ".join(diverge))
else:
    ok(f"{len(fixadas)} versões fixadas nos requirements = versões instaladas")

# 2. Bibliotecas nativas -------------------------------------------------------------
print("\n2. GDAL / PROJ / GEOS / Parquet / DuckDB")
try:
    import duckdb
    import geopandas as gpd
    import pandas as pd
    import pyogrio
    import pyproj
    import pyreaddbc
    import shapely

    ok(f"GDAL {pyogrio.__gdal_version_string__} | PROJ {pyproj.proj_version_str} | GEOS {shapely.geos_version_string}")
    with tempfile.TemporaryDirectory() as t:
        g = gpd.GeoDataFrame({"id": [1]}, geometry=[shapely.Point(-49.25, -16.68)], crs=4674)  # Goiânia, SIRGAS 2000
        g.to_file(Path(t) / "x.gpkg")
        g2 = gpd.read_file(Path(t) / "x.gpkg").to_crs(31982)  # SIRGAS 2000 / UTM 22S
        assert g2.crs.to_epsg() == 31982 and len(g2) == 1
        pd.DataFrame({"a": [1, 2]}).to_parquet(Path(t) / "x.parquet")
        soma = duckdb.sql(f"select sum(a) from read_parquet('{(Path(t) / 'x.parquet').as_posix()}')").fetchone()[0]
        assert soma == 3
    assert callable(pyreaddbc.dbc2dbf)
    ok("GPKG (EPSG:4674) -> UTM 22S, Parquet -> DuckDB e pyreaddbc.dbc2dbf disponíveis")
except Exception as e:  # noqa: BLE001
    falha(f"bibliotecas nativas: {e!r}")

# 3. Caminhos e permissão de escrita ---------------------------------------------------
print("\n3. Caminhos")
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "revalidacao"))
import caminhos  # noqa: E402
import common  # noqa: E402

for nome, p in [("DATA_DIR", common.DATA_DIR), ("RAW", common.RAW), ("PROCESSED", common.PROCESSED),
                ("OUTPUTS", common.OUTPUTS), ("SINAN_TMP", common.SINAN_TMP), ("SPRINT_DIR", common.SPRINT_DIR),
                ("TMP_DIR (reval.)", caminhos.TMP_DIR), ("REVAL_DIR (reval.)", caminhos.REVAL_DIR),
                ("PESQUISA_DIR (reval.)", caminhos.PESQUISA_DIR),
                ("PYSUS_CACHEPATH", Path(os.environ.get("PYSUS_CACHEPATH", "~/pysus")))]:
    print(f"        {nome:<22} {p}")
    if re.match(r"^[A-Za-z]:", str(p)) and os.name != "nt":
        falha(f"{nome} aponta para caminho de Windows: {p}")

for pasta in (common.DATA_DIR, common.OUTPUTS, ROOT / "revalidacao" / "saidas", ROOT / "docs" / "figuras"):
    teste = pasta / ".smoke_test_escrita"
    try:
        pasta.mkdir(parents=True, exist_ok=True)
        teste.write_text("ok", encoding="utf-8")
        teste.unlink()
        ok(f"escrita em {pasta}")
    except Exception as e:  # noqa: BLE001
        falha(f"sem permissão de escrita em {pasta}: {e!r} (no Linux, crie a pasta no host antes: mkdir data)")

# 4. Caminhos fixos de Windows no código executável -----------------------------------
print("\n4. Caminhos fixos de Windows (fora de revalidacao/cego/)")
padrao = re.compile(r"""["'][A-Za-z]:[/\\]|[A-Za-z]:\\\\?Users""")
arquivos = sorted([*(ROOT / "scripts").rglob("*.py"), *(ROOT / "scripts").rglob("*.R"),
                   *(ROOT / "revalidacao").glob("r*.py"), *(ROOT / "revalidacao").glob("r*.R")])
achados = [f"{a.relative_to(ROOT)}:{i}" for a in arquivos
           for i, linha in enumerate(a.read_text(encoding="utf-8").splitlines(), 1)
           if padrao.search(linha) and not linha.lstrip().startswith("#")]
if achados:
    falha("caminhos de Windows em: " + ", ".join(achados))
else:
    ok(f"nenhum caminho fixo de Windows em {len(arquivos)} arquivos")

print()
if falhas:
    print(f"RESULTADO: {len(falhas)} falha(s)")
    sys.exit(1)
print("RESULTADO: tudo ok")
