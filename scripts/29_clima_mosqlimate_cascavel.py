"""Clima diário de Cascavel (PR) pela API da Mosqlimate, de 2014 a outubro de 2026, e agregação por SE.

A API exige chave pessoal (cabeçalho X-UID-Key; gerada em https://mosqlimate.org/profile/auth). O script lê a chave da
variável de ambiente MOSQLIMATE_KEY ou, se ela não existir, do arquivo .env na raiz do repositório (fora do git).
A chave nunca é gravada nas saídas.

Saídas:
  data/raw/mosqlimate/clima_4104808_<ano>.json   respostas brutas da API, registradas no manifesto
  outputs/cascavel/clima_cascavel_diario.csv      um dia por linha
  outputs/cascavel/clima_cascavel_semanal.csv     médias por semana epidemiológica

Uso: python scripts/29_clima_mosqlimate_cascavel.py
"""
import csv
import json
import os
import time
from collections import defaultdict

import requests

from common import OUTPUTS, RAW, ROOT, UA, log_manifest

GEOCODE = 4104808  # Cascavel (PR)
API = "https://api.mosqlimate.org/api/datastore/climate/"
ANOS = range(2014, 2027)
FIM_2026 = "2026-10-31"
CAMPOS = ["date", "epiweek", "geocodigo", "temp_min", "temp_med", "temp_max", "precip_tot", "umid_med"]


def chave() -> str:
    if os.environ.get("MOSQLIMATE_KEY"):
        return os.environ["MOSQLIMATE_KEY"]
    env = ROOT / ".env"
    if env.exists():
        for linha in env.read_text(encoding="utf-8").splitlines():
            if linha.startswith("MOSQLIMATE_KEY="):
                return linha.split("=", 1)[1].strip()
    raise SystemExit("Defina MOSQLIMATE_KEY (variável de ambiente ou .env na raiz do repositório).")


def baixar_ano(ano: int, key: str) -> list[dict]:
    destino = RAW / "mosqlimate" / f"clima_{GEOCODE}_{ano}.json"
    destino.parent.mkdir(parents=True, exist_ok=True)
    if destino.exists():
        return json.loads(destino.read_text(encoding="utf-8"))
    fim = f"{ano}-12-31" if ano < 2026 else FIM_2026
    itens, pagina = [], 1
    while True:
        params = {"page": pagina, "per_page": 100, "start": f"{ano}-01-01", "end": fim, "geocode": GEOCODE}
        for tentativa in range(4):
            try:
                r = requests.get(API, params=params, headers={**UA, "X-UID-Key": key}, timeout=90)
                r.raise_for_status()
                break
            except requests.RequestException:
                if tentativa == 3:
                    raise
                time.sleep(3)
        d = r.json()
        itens += d["items"]
        if pagina >= d["pagination"]["total_pages"]:
            break
        pagina += 1
    destino.write_text(json.dumps(itens, ensure_ascii=False), encoding="utf-8")
    log_manifest(f"{API}?geocode={GEOCODE}&start={ano}-01-01&end={fim}", destino)
    return itens


def main() -> None:
    key = chave()
    dias = []
    for ano in ANOS:
        dias += baixar_ano(ano, key)
        print(ano, len(dias), flush=True)
    dias.sort(key=lambda r: r["date"])
    datas = [r["date"] for r in dias]
    assert len(datas) == len(set(datas)), "datas duplicadas"
    saida = OUTPUTS / "cascavel"
    saida.mkdir(parents=True, exist_ok=True)
    with open(saida / "clima_cascavel_diario.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS, extrasaction="ignore")
        w.writeheader()
        w.writerows(dias)
    semanas = defaultdict(list)
    for r in dias:
        semanas[r["epiweek"]].append(r)
    with open(saida / "clima_cascavel_semanal.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["epiweek", "dias", "inicio", "temp_min", "temp_med", "temp_max", "umid_med"])
        for se in sorted(semanas):
            g = semanas[se]
            media = lambda c: round(sum(x[c] for x in g) / len(g), 2)
            w.writerow([se, len(g), g[0]["date"], media("temp_min"), media("temp_med"), media("temp_max"), media("umid_med")])
    print(f"{len(dias)} dias, {len(semanas)} semanas -> {saida}")


if __name__ == "__main__":
    main()
