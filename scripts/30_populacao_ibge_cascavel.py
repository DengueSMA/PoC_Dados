"""População total de Cascavel (PR) por ano, pela API de agregados do IBGE.

Fontes: Censo 2010 (tabela 202), Censo 2022 (tabela 4709) e estimativas anuais (tabela 6579, variável 9324).
2023 não tem estimativa publicada: é interpolado entre 2022 e 2024 (marcado na coluna "fonte").

Saída: outputs/cascavel/populacao_anual.csv
Uso: python scripts/30_populacao_ibge_cascavel.py
"""
import csv

import requests

from common import OUTPUTS, UA

GEOCODE = 4104808
API = "https://servicodados.ibge.gov.br/api/v3/agregados"
CONSULTAS = [
    ("censo_2010", f"{API}/202/periodos/2010/variaveis/93"),
    ("censo_2022", f"{API}/4709/periodos/2022/variaveis/93"),
    ("estimativa", f"{API}/6579/periodos/2014|2015|2016|2017|2018|2019|2020|2021|2024|2025/variaveis/9324"),
]


def serie(url: str) -> dict[str, int]:
    r = requests.get(url, params={"localidades": f"N6[{GEOCODE}]"}, headers=UA, timeout=60)
    r.raise_for_status()
    return {ano: int(v) for ano, v in r.json()[0]["resultados"][0]["series"][0]["serie"].items()}


def main() -> None:
    linhas = {}
    for fonte, url in CONSULTAS:
        for ano, v in serie(url).items():
            linhas[int(ano)] = (v, fonte, url)
    if 2022 in linhas and 2024 in linhas and 2023 not in linhas:
        linhas[2023] = (round((linhas[2022][0] + linhas[2024][0]) / 2), "interpolado 2022-2024", "")
    saida = OUTPUTS / "cascavel"
    saida.mkdir(parents=True, exist_ok=True)
    with open(saida / "populacao_anual.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ano", "populacao", "fonte", "consulta"])
        for ano in sorted(linhas):
            w.writerow([ano, *linhas[ano]])
    for ano in sorted(linhas):
        print(ano, linhas[ano][0], linhas[ano][1])


if __name__ == "__main__":
    main()
