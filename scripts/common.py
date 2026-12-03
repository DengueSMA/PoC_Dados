"""Constantes e utilitários compartilhados pelos scripts da POC de dados.

Todos os caminhos são relativos à raiz do repositório. Dados brutos ficam em
data/raw (fora do git); saídas pequenas e reprodutíveis ficam em outputs/.

Cada caminho pode ser trocado por variável de ambiente (sem ela, vale o padrão):

| Variável    | Padrão                  | Uso                                              |
|-------------|-------------------------|--------------------------------------------------|
| DATA_DIR    | <repo>/data             | brutos (raw/) e extrações (processed/)           |
| OUTPUT_DIR  | <repo>/outputs          | saídas agregadas versionadas                     |
| SINAN_TMP   | $DATA_DIR/raw/sinan_ftp | .dbf temporário do SINAN (vários GB em 2024)     |
| SPRINT_DIR  | $DATA_DIR/raw/sprint    | base do sprint do IMDC (scripts 20-27)           |

No Windows original, D:/poc-dados-data fazia o papel de DATA_DIR
(docs/PERCURSO.md §7).
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]


def _env_path(nome: str, padrao: Path) -> Path:
    valor = os.environ.get(nome)
    return Path(valor) if valor else padrao


DATA_DIR = _env_path("DATA_DIR", ROOT / "data")
RAW = DATA_DIR / "raw"
PROCESSED = DATA_DIR / "processed"
OUTPUTS = _env_path("OUTPUT_DIR", ROOT / "outputs")
SINAN_TMP = _env_path("SINAN_TMP", RAW / "sinan_ftp")
SPRINT_DIR = _env_path("SPRINT_DIR", RAW / "sprint")

for _d in (RAW, PROCESSED, OUTPUTS):
    _d.mkdir(parents=True, exist_ok=True)

# Municípios de Moreira et al. (código IBGE de 7 dígitos; o SINAN usa os 6 primeiros)
MUNICIPIOS = {
    "sao_jose_dos_campos": {"nome": "São José dos Campos", "uf": "SP", "ibge7": 3549904},
    "ouro_preto": {"nome": "Ouro Preto", "uf": "MG", "ibge7": 3146107},
    "resende": {"nome": "Resende", "uf": "RJ", "ibge7": 3304201},
}

# Candidatos adicionais avaliados na escolha do município (tarefa 4)
CANDIDATOS_EXTRA = {
    "recife": {"nome": "Recife", "uf": "PE", "ibge7": 2611606},
}
TODOS_MUNICIPIOS = {**MUNICIPIOS, **CANDIDATOS_EXTRA}

# Recorte usado para a checagem PySUS x microdatasus x Moreira x InfoDengue
RECORTE_MUNICIPIO = "sao_jose_dos_campos"
RECORTE_ANO = 2015

ZENODO_RECORDS = {
    "v1": "17228633",  # 2025-09-29, 2014-2024
    "v2": "18377700",  # 2026-01-26, 2014-2025 (corrigida)
}

UA = {"User-Agent": "POC-dados-TCC-dengue (pesquisa academica; contato via GitHub Dengue-SMA)"}


def ibge6(ibge7: int) -> str:
    return str(ibge7)[:6]


def md5(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download(url: str, dest: Path, params: dict | None = None, force: bool = False, timeout: int = 300) -> Path:
    """Baixa url para dest (se ainda não existir) e registra no manifesto."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and not force:
        return dest
    with requests.get(url, params=params, headers=UA, timeout=timeout, stream=True) as r:
        r.raise_for_status()
        tmp = dest.with_suffix(dest.suffix + ".part")
        with open(tmp, "wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)
        tmp.replace(dest)
        log_manifest(r.url, dest)
    return dest


def _caminho_manifesto(dest: Path) -> str:
    """Caminho gravado no manifesto, sempre no formato "data/raw/...".

    Mantém o formato dos registros antigos mesmo quando DATA_DIR fica fora do
    repositório (antes: dest.relative_to(ROOT), que falhava nesse caso).
    """
    dest = dest.resolve()
    try:
        return "data/" + dest.relative_to(DATA_DIR.resolve()).as_posix()
    except ValueError:
        try:
            return dest.relative_to(ROOT).as_posix()
        except ValueError:
            return dest.as_posix()


def log_manifest(url: str, dest: Path) -> None:
    rec = {
        "url": url,
        "arquivo": _caminho_manifesto(dest),
        "bytes": dest.stat().st_size,
        "md5": md5(dest),
        "baixado_em": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
    }
    with open(RAW / "manifest.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def epiweek_start(year: int, week: int) -> dt.date:
    """Domingo de início da semana epidemiológica (regra do MS/CDC: SE 1 é a
    semana, de domingo a sábado, que contém o primeiro sábado de janeiro com
    pelo menos 4 dias no ano)."""
    jan4 = dt.date(year, 1, 4)
    first_sunday = jan4 - dt.timedelta(days=(jan4.weekday() + 1) % 7)
    return first_sunday + dt.timedelta(weeks=week - 1)


def epiweek(d: dt.date) -> tuple[int, int]:
    """(ano epidemiológico, semana) de uma data."""
    for y in (d.year + 1, d.year, d.year - 1):
        start = epiweek_start(y, 1)
        if d >= start:
            return y, (d - start).days // 7 + 1
    raise ValueError(d)
