"""Casos prováveis de Cascavel (PR) por temporada (SE 41 a SE 40), com a população do ano e a classificação.

Entrada: data/processed/sinan_nacional_mun_se.parquet (gerado por 14_sinan_nacional.py; o SINAN público não tem
descartados, então a contagem é de casos prováveis, por município de residência e SE de início dos sintomas) e
outputs/cascavel/populacao_anual.csv (30_populacao_ibge_cascavel.py).

A incidência usa a população do ano em que a temporada termina (o ano das SE 1 a 40, onde fica o pico).
Epidemia: incidência > 300 por 100 mil e pico semanal >= 20, o mesmo critério da triagem (16_triagem.py).

Saídas: outputs/cascavel/temporadas_cascavel.csv e outputs/cascavel/casos_semanais_cascavel.csv
Uso: python scripts/31_temporadas_cascavel.py
"""
import csv

import pandas as pd

from common import OUTPUTS, PROCESSED

IBGE6 = "410480"
ANO_INI, ANO_FIM = 2014, 2025  # anos com arquivo DENGBR extraído por 14_sinan_nacional.py


def main() -> None:
    df = pd.read_parquet(PROCESSED / "sinan_nacional_mun_se.parquet")
    c = df[(df.ibge6 == IBGE6) & df.se_codigo.notna()].copy()
    c["ano"] = (c.se_codigo // 100).astype(int)
    c["se"] = (c.se_codigo % 100).astype(int)
    c["temporada"] = [f"{a}-{a + 1}" if s >= 41 else f"{a - 1}-{a}" for a, s in zip(c.ano, c.se)]
    c = c.sort_values("se_codigo")
    saida = OUTPUTS / "cascavel"
    saida.mkdir(parents=True, exist_ok=True)
    c[["se_codigo", "temporada", "provaveis", "confirmados"]].to_csv(saida / "casos_semanais_cascavel.csv", index=False)

    pop = {int(r["ano"]): int(r["populacao"]) for r in csv.DictReader(open(saida / "populacao_anual.csv", encoding="utf-8"))}
    linhas = []
    for temp, g in c.groupby("temporada"):
        ano_fim = int(temp[-4:])
        total = int(g.provaveis.sum())
        pico = g.loc[g.provaveis.idxmax()]
        semanas = int(len(g))  # semanas com pelo menos um caso (semanas sem caso não aparecem no arquivo)
        completa = int(temp[:4]) >= ANO_INI and ano_fim <= ANO_FIM
        inc = round(1e5 * total / pop[ano_fim], 1) if ano_fim in pop else None
        epidemica = bool(inc is not None and inc > 300 and int(pico.provaveis) >= 20)
        linhas.append([temp, total, int(pico.provaveis), int(pico.se_codigo), semanas, pop.get(ano_fim, ""), inc,
                       "epidêmica" if epidemica else "sem epidemia", "completa" if completa else "incompleta"])
    with open(saida / "temporadas_cascavel.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["temporada", "casos_provaveis", "pico_semanal", "se_do_pico", "semanas_com_casos",
                    "populacao_ano_final", "incidencia_100mil", "classificacao", "cobertura_sinan"])
        w.writerows(linhas)
    for l in linhas:
        print(*l)


if __name__ == "__main__":
    main()
