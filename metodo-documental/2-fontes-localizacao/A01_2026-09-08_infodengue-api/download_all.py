import requests, json, time, os, csv, sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
API = "https://info.dengue.mat.br/api/alertcity"

STATES = [("SP", 35), ("MG", 31)]

manifest_path = os.path.join(BASE_DIR, "manifest.csv")
fieldnames = ["uf", "geocode", "nome", "status_code", "elapsed_s", "bytes", "error", "n_rows"]

# resume support: load already-processed geocodes
done = set()
if os.path.exists(manifest_path):
    with open(manifest_path, "r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            done.add((row["uf"], row["geocode"]))

manifest_file = open(manifest_path, "a", encoding="utf-8", newline="")
writer = csv.DictWriter(manifest_file, fieldnames=fieldnames)
if manifest_file.tell() == 0:
    writer.writeheader()

t_start = time.time()
total_processed = 0
total_bytes = 0

for uf, uf_code in STATES:
    with open(os.path.join(BASE_DIR, f"municipios_{uf}.json"), encoding="utf-8") as f:
        municipios = json.load(f)
    out_dir = os.path.join(BASE_DIR, uf)
    os.makedirs(out_dir, exist_ok=True)
    print(f"=== {uf}: {len(municipios)} municipios ===", flush=True)
    for i, m in enumerate(municipios, start=1):
        geocode = str(m["id"])
        nome = m["nome"]
        if (uf, geocode) in done:
            continue
        params = dict(geocode=geocode, disease="dengue", format="csv",
                      ew_start=1, ew_end=53, ey_start=2014, ey_end=2024)
        row = {"uf": uf, "geocode": geocode, "nome": nome, "status_code": "",
               "elapsed_s": "", "bytes": "", "error": "", "n_rows": ""}
        try:
            t0 = time.time()
            r = requests.get(API, params=params, timeout=60)
            dt = time.time() - t0
            row["status_code"] = r.status_code
            row["elapsed_s"] = round(dt, 3)
            row["bytes"] = len(r.content)
            outpath = os.path.join(out_dir, f"{geocode}.csv")
            with open(outpath, "wb") as fh:
                fh.write(r.content)
            n_lines = r.content.count(b"\n")
            row["n_rows"] = max(n_lines - 1, 0)
            total_bytes += len(r.content)
        except Exception as e:
            row["error"] = repr(e)
        writer.writerow(row)
        manifest_file.flush()
        total_processed += 1
        if total_processed % 50 == 0:
            elapsed = time.time() - t_start
            print(f"  [{uf}] {i}/{len(municipios)} processados nesta UF | total_geral={total_processed} | "
                  f"tempo_decorrido={elapsed:.1f}s | bytes_totais={total_bytes}", flush=True)

elapsed_total = time.time() - t_start
print(f"CONCLUIDO. total_processado={total_processed} tempo_total_s={elapsed_total:.1f} bytes_totais={total_bytes}", flush=True)
manifest_file.close()
