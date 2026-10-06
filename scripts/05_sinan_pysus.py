"""Extração do SINAN-Dengue com PySUS para o recorte de checagem e
contagens equivalentes às do script R (microdatasus) e da extração própria.

Uso: python 05_sinan_pysus.py [ano] [ibge6]
Saídas (outputs/sinan/):
  pysus_<ano>_<ibge6>_contagens.json
  pysus_<ano>_<ibge6>_registros.csv
"""
import json
import shutil
import sys
import time
import warnings

import duckdb

from common import OUTPUTS, RAW, md5

warnings.filterwarnings("ignore")
import pysus  # noqa: E402

ano = int(sys.argv[1]) if len(sys.argv) > 1 else 2015
mun = sys.argv[2] if len(sys.argv) > 2 else "354990"
OUT = OUTPUTS / "sinan"
OUT.mkdir(parents=True, exist_ok=True)
res = {"ferramenta": f"pysus {pysus.get_version()}", "ano_arquivo": ano, "municipio_ibge6": mun}

# 1) API "ftp" documentada: em 2.11.6 retorna lista vazia para DENG, sem erro.
res["pysus.ftp.sinan_download_False"] = str(pysus.ftp.sinan("DENG", ano, download=False))

# 2) Catálogo: há duas cópias do mesmo arquivo (origens FTP e DadosGov).
cat = pysus.list_files("SINAN")
cat = cat[cat["name"].astype(str).str.contains(f"DENGBR{str(ano)[-2:]}.parquet", regex=False)]
res["catalogo_arquivos"] = [{"path": str(r.path), "modify": str(r.modify)} for r in cat.itertuples()]

# 3) Filtrar por origem não funciona para DENG em 2.11.6: qualquer `origin=`
#    (FTP/DadosGov, source catalog/origin) devolve lista vazia. Sem `origin`,
#    pysus.sinan baixa as duas cópias do catálogo para o MESMO caminho local,
#    em paralelo; o arquivo que sobra não é determinístico. Registramos o md5
#    e validamos o conteúdo contra a extração direta do FTP (04_sinan_ftp.py).
for origem in ("FTP", "DadosGov"):
    res[f"pysus.sinan_origin_{origem}_download_False"] = str(pysus.sinan("DENG", ano, origin=origem, download=False))
res["pysus.sinan_sem_origin_download_False"] = pysus.sinan("DENG", ano, download=False)
t0 = time.time()
paths = pysus.sinan("DENG", ano, show_progress=False)
res["seg_download"] = round(time.time() - t0, 1)
res["caminhos_locais_retornados"] = [str(p) for p in paths]
dest = RAW / "pysus" / f"DENGBR{str(ano)[-2:]}.parquet"
dest.parent.mkdir(parents=True, exist_ok=True)
shutil.copyfile(paths[0], dest)
res["md5_arquivo_local"] = md5(dest)
copias = {"catalogo": dest}

freq_cols = ["NU_ANO", "CLASSI_FIN", "CRITERIO", "TPAUTOCTO", "HOSPITALIZ", "EVOLUCAO", "SEM_PRI", "SEM_NOT"]
con = duckdb.connect()
for origem, p in copias.items():
    q = f"read_parquet('{p.as_posix()}')"
    tipos = dict(con.execute(f"DESCRIBE SELECT * FROM {q}").fetchall() and
                 [(r[0], r[1]) for r in con.execute(f"DESCRIBE SELECT * FROM {q}").fetchall()])
    r = {
        "registros_brasil": con.execute(f"SELECT count(*) FROM {q}").fetchone()[0],
        "n_colunas": len(tipos),
        "tipo_ID_MN_RESI": tipos.get("ID_MN_RESI"),
        "tipo_DT_SIN_PRI": tipos.get("DT_SIN_PRI"),
        "residencia_total": con.execute(f"SELECT count(*) FROM {q} WHERE CAST(ID_MN_RESI AS VARCHAR) = '{mun}'").fetchone()[0],
        "notificacao_total": con.execute(f"SELECT count(*) FROM {q} WHERE CAST(ID_MUNICIP AS VARCHAR) = '{mun}'").fetchone()[0],
        "CLASSI_FIN_brasil": dict(con.execute(f"SELECT CAST(CLASSI_FIN AS VARCHAR), count(*) FROM {q} GROUP BY 1 ORDER BY 1").fetchall()),
    }
    for c in freq_cols:
        r[f"residencia_{c}"] = dict(con.execute(
            f"SELECT coalesce(CAST({c} AS VARCHAR), 'NA'), count(*) FROM {q} WHERE CAST(ID_MN_RESI AS VARCHAR) = '{mun}' GROUP BY 1 ORDER BY 1").fetchall())
    res[origem] = r
    if origem == "catalogo":
        con.execute(f"COPY (SELECT * FROM {q} WHERE CAST(ID_MN_RESI AS VARCHAR) = '{mun}') TO '{(OUT / f'pysus_{ano}_{mun}_registros.csv').as_posix()}' (HEADER)")

with open(OUT / f"pysus_{ano}_{mun}_contagens.json", "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=1, default=str)
print(json.dumps({k: v for k, v in res.items() if k != "catalogo"}, ensure_ascii=False, indent=1, default=str))
for o in copias:
    print(o, {k: v for k, v in res[o].items() if not k.startswith("residencia_SEM")})
