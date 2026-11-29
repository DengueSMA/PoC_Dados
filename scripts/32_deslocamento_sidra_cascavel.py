"""Deslocamento para o trabalho em Cascavel (PR), Censo 2022, pelo SIDRA: mesma consulta da ficha A12, para Cascavel.

Tabelas:
  10329 - ocupados por local de exercício do trabalho principal (c469) e retorno 3+ dias por semana (c2087)
  10331 - tempo habitual de deslocamento casa-trabalho (c537)

Saídas: data/raw/sidra/cascavel_t10329.json, data/raw/sidra/cascavel_t10331.json (no manifesto) e
        outputs/cascavel/deslocamento_cascavel.csv
Uso: python scripts/32_deslocamento_sidra_cascavel.py
"""
import csv
import json

from common import OUTPUTS, RAW, download

COD = "4104808"
CONSULTAS = {
    "cascavel_t10329.json": f"https://apisidra.ibge.gov.br/values/t/10329/n6/{COD}/v/all/p/all/c469/all/c2087/all?formato=json",
    "cascavel_t10331.json": f"https://apisidra.ibge.gov.br/values/t/10331/n6/{COD}/v/all/p/all/c537/all?formato=json",
}


def main() -> None:
    saida = []
    for nome, url in CONSULTAS.items():
        dados = json.loads(download(url, RAW / "sidra" / nome).read_text(encoding="utf-8"))
        cab, linhas = dados[0], dados[1:]
        nomes = {v: k for k, v in cab.items() if k.startswith("D") and k.endswith("N")}
        dims = [k for n, k in nomes.items() if not n.startswith(("Município", "Variável", "Ano"))]
        for r in linhas:
            saida.append([nome.split("_")[1].split(".")[0], r["D2N"] if "D2N" in r else "", " | ".join(r[k] for k in dims),
                          r["MN"], r["V"]])
    destino = OUTPUTS / "cascavel" / "deslocamento_cascavel.csv"
    destino.parent.mkdir(parents=True, exist_ok=True)
    with open(destino, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["tabela", "variavel", "categorias", "unidade", "valor"])
        w.writerows(saida)
    print(f"{len(saida)} linhas -> {destino}")


if __name__ == "__main__":
    main()
