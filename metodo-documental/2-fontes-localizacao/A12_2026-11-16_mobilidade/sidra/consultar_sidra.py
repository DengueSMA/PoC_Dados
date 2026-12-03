"""Consulta o SIDRA (Censo 2022, deslocamentos para trabalho) para os municípios do estudo e gera resumo.csv.

Tabelas:
  10329 - ocupados por local de exercício do trabalho principal (c469) e retorno 3+ dias/semana (c2087)
  10331 - tempo habitual de deslocamento casa-trabalho (c537)
Uso:  python consultar_sidra.py     (grava t10329_local_retorno.json, t10331_tempo.json e resumo.csv nesta pasta)
"""
import csv
import json
import urllib.request
from pathlib import Path

AQUI = Path(__file__).resolve().parent
MUNICIPIOS = {"3549904": "São José dos Campos (SP)", "3146107": "Ouro Preto (MG)", "3304201": "Resende (RJ)"}
COD = ",".join(MUNICIPIOS)
CONSULTAS = {
    "t10329_local_retorno.json": f"https://apisidra.ibge.gov.br/values/t/10329/n6/{COD}/v/all/p/all/c469/all/c2087/all?formato=json",
    "t10331_tempo.json": f"https://apisidra.ibge.gov.br/values/t/10331/n6/{COD}/v/all/p/all/c537/all?formato=json",
}


def baixa(nome, url):
    with urllib.request.urlopen(url, timeout=120) as r:
        (AQUI / nome).write_bytes(r.read())


def linhas(nome):
    dados = json.loads((AQUI / nome).read_text(encoding="utf-8"))
    cab = dados[0]
    # mapeia o nome da dimensão (ex.: "Local de exercício...") para a chave do nome (ex.: "D4N")
    nomes = {v: k for k, v in cab.items() if k.startswith("D") and k.endswith("N")}
    return nomes, dados[1:]


def main():
    for nome, url in CONSULTAS.items():
        baixa(nome, url)
    saida = []
    nomes, rows = linhas("t10329_local_retorno.json")
    k_local = next(k for n, k in nomes.items() if n.startswith("Local de exerc"))
    k_ret = next(k for n, k in nomes.items() if n.startswith("Retornam"))
    for r in rows:
        if r[k_ret] == "Total" or r[k_local] == "Outro município":
            saida.append(["10329", r["D1N"], r[k_local], "retorno 3+ dias: " + r[k_ret], r["MN"], r["V"]])
    nomes, rows = linhas("t10331_tempo.json")
    k_tempo = next(k for n, k in nomes.items() if n.startswith("Tempo habitual"))
    for r in rows:
        saida.append(["10331", r["D1N"], r[k_tempo], "", r["MN"], r["V"]])
    with open(AQUI / "resumo.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["tabela", "municipio", "categoria", "detalhe", "unidade", "valor"])
        w.writerows(saida)
    print(f"resumo.csv: {len(saida)} linhas")


if __name__ == "__main__":
    main()
