"""C5: busca de casos de dengue abaixo do município em portais municipais de
dados abertos (API CKAN), para os aprovados em C1-C4 com >= 400 mil hab.

Mesmo método usado para encontrar Recife: package_search?q=dengue. Domínios
testados são os padrões usuais; falha de conexão ou resposta não-CKAN é
registrada como "portal não acessível via CKAN" (não significa ausência de dado).
Saída: outputs/triagem/c5_portais.csv
"""
import pandas as pd
import requests

from common import OUTPUTS, UA

PORTAIS = {
    "São Paulo": ["https://dados.prefeitura.sp.gov.br"],
    "Rio de Janeiro": ["https://www.data.rio", "https://dados.rio"],
    "Brasília": ["https://dados.df.gov.br", "https://www.dados.df.gov.br"],
    "Fortaleza": ["https://dados.fortaleza.ce.gov.br"],
    "Salvador": ["https://dados.salvador.ba.gov.br", "http://dados.salvador.ba.gov.br"],
    "Curitiba": ["https://dadosabertos.curitiba.pr.gov.br"],
    "Goiânia": ["https://dadosabertos.goiania.go.gov.br", "https://dados.goiania.go.gov.br"],
    "Porto Alegre": ["https://dadosabertos.poa.br"],
    "Guarulhos": ["https://dados.guarulhos.sp.gov.br"],
    "Maceió": ["https://dados.maceio.al.gov.br"],
    "Campo Grande": ["https://dados.campogrande.ms.gov.br"],
    "Teresina": ["https://dados.teresina.pi.gov.br"],
    "João Pessoa": ["https://dados.joaopessoa.pb.gov.br"],
    "Natal": ["https://dados.natal.br"],
    "Uberlândia": ["https://dados.uberlandia.mg.gov.br"],
    "Joinville": ["https://dados.joinville.sc.gov.br"],
    "Florianópolis": ["https://dados.pmf.sc.gov.br", "https://dadosabertos.pmf.sc.gov.br"],
    "Niterói": ["https://dados.niteroi.rj.gov.br"],
    "Vitória": ["https://dados.vitoria.es.gov.br"],
    "Juiz de Fora": ["https://dados.pjf.mg.gov.br"],
    "Londrina": ["https://dados.londrina.pr.gov.br"],
    "Maringá": ["https://dados.maringa.pr.gov.br"],
    "São José dos Campos": ["https://dados.sjc.sp.gov.br", "https://dadosabertos.sjc.sp.gov.br"],
    "Recife (referência)": ["https://dados.recife.pe.gov.br"],
}
linhas = []
for cidade, bases in PORTAIS.items():
    res = {"cidade": cidade, "portal": "", "ckan": False, "n_resultados_dengue": None, "conjuntos": "", "erro": ""}
    for base in bases:
        try:
            r = requests.get(base + "/api/3/action/package_search", params={"q": "dengue", "rows": 10}, headers=UA, timeout=25)
            d = r.json()["result"]
            res.update(portal=base, ckan=True, n_resultados_dengue=d["count"],
                       conjuntos=" | ".join(f"{p.get('title')} [{', '.join(sorted({(x.get('format') or '?') for x in p.get('resources', [])}))}]" for p in d["results"]),
                       erro="")
            break
        except Exception as e:
            res.update(portal=base, erro=type(e).__name__)
    linhas.append(res)
    print(res)
pd.DataFrame(linhas).to_csv(OUTPUTS / "triagem" / "c5_portais.csv", index=False)
