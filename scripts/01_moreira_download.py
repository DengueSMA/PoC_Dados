"""Baixa as duas versões do dataset de Moreira et al. no Zenodo, confere o
checksum publicado e extrai os CSVs em data/raw/moreira/<versao>/.

Saída: outputs/moreira/zenodo_metadata.json (metadados das versões).
"""
import json
import zipfile

import requests

from common import OUTPUTS, RAW, UA, ZENODO_RECORDS, download, md5

out = OUTPUTS / "moreira"
out.mkdir(parents=True, exist_ok=True)
meta = {}

for versao, rec_id in ZENODO_RECORDS.items():
    rec = requests.get(f"https://zenodo.org/api/records/{rec_id}", headers=UA, timeout=60).json()
    m = rec["metadata"]
    files = []
    for f in rec["files"]:
        dest = RAW / "moreira" / versao / f["key"]
        download(f["links"]["self"], dest)
        algo, expected = f["checksum"].split(":")
        got = md5(dest)
        assert algo == "md5" and got == expected, f"checksum divergente em {dest}: {got} != {expected}"
        with zipfile.ZipFile(dest) as z:
            z.extractall(dest.parent)
            members = [(i.filename, i.file_size) for i in z.infolist()]
        files.append({"key": f["key"], "size": f["size"], "checksum": f["checksum"], "conteudo": members})
    meta[versao] = {
        "record_id": rec_id,
        "doi": m.get("doi"),
        "concept_doi": rec.get("conceptdoi"),
        "titulo": m.get("title"),
        "data_publicacao": m.get("publication_date"),
        "versao_declarada": m.get("version"),
        "licenca": m.get("license"),
        "autores": [c["name"] for c in m.get("creators", [])],
        "related_identifiers": m.get("related_identifiers"),
        "criado": rec.get("created"),
        "atualizado": rec.get("updated"),
        "arquivos": files,
        "url": f"https://zenodo.org/records/{rec_id}",
    }
    print(versao, rec_id, m.get("publication_date"), [x[0] for x in members])

with open(out / "zenodo_metadata.json", "w", encoding="utf-8") as f:
    json.dump(meta, f, ensure_ascii=False, indent=1)
