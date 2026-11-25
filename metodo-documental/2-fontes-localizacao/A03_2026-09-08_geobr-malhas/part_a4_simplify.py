import geobr, os, time
from shapely.ops import unary_union

OUT = os.path.dirname(os.path.abspath(__file__))

gdf = geobr.read_municipality(year=2022, code_muni=35, simplified=False, show_progress=False)
print("CRS:", gdf.crs, "(unidades: graus, pois é geografico EPSG:4674)")

union_before = unary_union(gdf.geometry.values)
area_before = union_before.area
print("area unary_union ANTES da simplificacao (graus^2):", area_before)
print("geometria valida antes?", union_before.is_valid)

tolerances = [0.0001, 0.001, 0.01]
results = []
for tol in tolerances:
    t0 = time.time()
    simplified_geoms = gdf.geometry.simplify(tolerance=tol, preserve_topology=True)
    dt = time.time() - t0
    gdf_s = gdf.copy()
    gdf_s["geometry"] = simplified_geoms
    path = os.path.join(OUT, f"municipios_SP_simplify_{tol}.geojson")
    gdf_s.to_file(path, driver="GeoJSON")
    size = os.path.getsize(path)

    union_after = unary_union(simplified_geoms.values)
    area_after = union_after.area
    valid_after = union_after.is_valid
    diff = area_after - area_before
    pct_diff = (diff / area_before) * 100

    print(f"tol={tol}: tempo={dt:.3f}s tamanho_geojson={size} area_depois={area_after} "
          f"diff_area={diff} diff_pct={pct_diff:.6f}% valido={valid_after}")
    results.append((tol, dt, size, area_after, diff, pct_diff, valid_after))

print()
print("RESUMO:")
print(f"{'tol':>10} {'tempo_s':>10} {'tamanho_bytes':>15} {'diff_area_pct':>15} {'valido':>8}")
for tol, dt, size, area_after, diff, pct_diff, valid_after in results:
    print(f"{tol:>10} {dt:>10.3f} {size:>15} {pct_diff:>15.6f} {str(valid_after):>8}")
