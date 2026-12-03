# A03 — Malhas geográficas com geobr

| Campo | Valor |
|---|---|
| Etapa (Gil) | 2. Fontes e localização do acesso |
| Data | 07–08/09/2026, pela data dos arquivos (malhas: 07/09 23:59–08/09 00:06; relatório: 08/09 00:10). **O texto não traz data.** |
| Origem | Worktree Windows `POC-dados/geo`, branch `poc-dados/geo`. **Nunca recebeu commit.** Os arquivos entraram no git na `registro-docker`, vindos de `organizacao/exploratorio/geo/`. |
| Pergunta | O geobr fornece malha de municípios e de setores censitários (e bairros) para os municípios do estudo? Simplificar a geometria é seguro? |
| Fontes e ferramentas | geobr 1.0.0, geopandas 1.1.2, shapely 2.1.0, pyogrio 0.13.0, pyproj 3.7.2 (versões citadas no relatório) |
| Scripts | [`part_a_municipios.py`](part_a_municipios.py) (A.1/A.2) e [`part_a4_simplify.py`](part_a4_simplify.py) (A.4). Os originais ficavam em `geo/raw/`, com caminhos relativos à própria pasta. Resumo em [`part_a_summary.json`](part_a_summary.json). |
| Relatório | [`RESULTADOS-geo.md`](RESULTADOS-geo.md), **Parte A**. A Parte B do mesmo arquivo é a ficha [A04](../A04_2026-09-08_data-commons/README.md). |

## Resultado (citações do relatório)

- **Municípios.** A malha tem 645 polígonos em SP e 853 em MG.
- **Setores censitários de SJC.** `read_census_tract(simplified=False)` gerou `OutOfMemoryException` em 209,98 s. Com
  `simplified=True`, deu 1.554 setores em 41,73 s.
- **Bairros.** Os "bairros" de SJC são "Setor Socioeconômico NN", e não bairros coloquiais.
- **Simplificação.** Ela cria sobreposições reais entre municípios vizinhos em todas as tolerâncias testadas.
- **Veredito da época:** "**Sim**", o geobr serve como malha de município e de setor (com `simplified=True`).

## Status: substituído pelas malhas do IBGE direto (A08) [INFERIDO]

Em 05/10, `scripts/09_ibge_censo2022.py` passou a baixar os agregados e as malhas do Censo 2022 direto do FTP do IBGE
(`docs/RELATORIO.md` §3.1). O resultado também foi 1.554 setores em SJC. Depois disso, o geobr não é mais citado em
nenhum documento.

**Não há registro escrito do motivo da troca** [INFERIDO]: a leitura direta evita a dependência extra e o problema
de memória. O geobr não está em nenhum `requirements.txt`.

## Dados brutos (fora do git)

`~/Downloads/POC-dados/POC-dados/geo/raw/` (cerca de 204 MB): GeoJSON/Parquet de SP e MG, as versões simplificadas e
`census_tract_sjc.geojson`.
