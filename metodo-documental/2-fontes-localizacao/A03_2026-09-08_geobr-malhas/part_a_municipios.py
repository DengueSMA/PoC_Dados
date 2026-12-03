import geobr, time, os, sys, json
import geopandas as gpd

OUT = os.path.dirname(os.path.abspath(__file__))

results = {}

for uf_code, uf_name in [(35, "SP"), (31, "MG")]:
    t0 = time.time()
    gdf = geobr.read_municipality(year=2022, code_muni=uf_code, simplified=False, show_progress=False)
    dt = time.time() - t0
    mem = gdf.memory_usage(deep=True).sum()
    n = len(gdf)
    crs = str(gdf.crs)
    cols = list(gdf.columns)

    geojson_path = os.path.join(OUT, f"municipios_{uf_name}.geojson")
    parquet_path = os.path.join(OUT, f"municipios_{uf_name}.parquet")
    gdf.to_file(geojson_path, driver="GeoJSON")
    gdf.to_parquet(parquet_path)
    geojson_size = os.path.getsize(geojson_path)
    parquet_size = os.path.getsize(parquet_path)

    results[uf_name] = {
        "n_poligonos": n,
        "crs": crs,
        "tempo_carga_s": round(dt, 3),
        "memoria_bytes": int(mem),
        "colunas": cols,
        "geojson_bytes": geojson_size,
        "parquet_bytes": parquet_size,
        "dtypes": {c: str(gdf[c].dtype) for c in cols},
    }
    print(f"{uf_name}: n={n} crs={crs} tempo={dt:.2f}s mem={mem} geojson={geojson_size} parquet={parquet_size}")
    print(f"  colunas: {cols}")

    if uf_name == "SP":
        # save a sample for column inspection
        sample = gdf.head(3).drop(columns="geometry")
        print(sample.to_string())

with open(os.path.join(OUT, "part_a_summary.json"), "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2, default=str)

print("DONE")
