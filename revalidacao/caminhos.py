"""Caminhos da revalidação, independentes de sistema operacional.

A revalidação não importa os scripts antigos (`scripts/common.py`), por isso tem
este módulo próprio. Cada caminho pode ser trocado por variável de ambiente; sem
ela, o padrão é relativo à raiz do repositório.

No Windows original, `D:/poc-dados-data` fazia o papel de `DATA_DIR`
(docs/PERCURSO.md §7): para reproduzir lá, basta `DATA_DIR=D:/poc-dados-data`.

| Variável      | Padrão                          | Antes (Windows)                                  |
|---------------|---------------------------------|--------------------------------------------------|
| DATA_DIR      | <repo>/data                     | D:/poc-dados-data                                |
| TMP_DIR       | $DATA_DIR/tmp                   | D:/poc-dados-data/tmp                            |
| REVAL_DIR     | $DATA_DIR/revalidacao           | D:/poc-dados-data/revalidacao                    |
| PESQUISA_DIR  | $DATA_DIR/pesquisa/objetivos    | C:/Users/raque/OneDrive/Documentos/tcc/pesquisa/objetivos |
| POC_PYLIB     | (vazio: não usa)                | D:/poc-dados-data/revalidacao/pylib              |
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _env(nome: str, padrao: Path) -> Path:
    valor = os.environ.get(nome)
    return Path(valor) if valor else padrao


DATA_DIR = _env("DATA_DIR", ROOT / "data")
RAW = DATA_DIR / "raw"
TMP_DIR = _env("TMP_DIR", DATA_DIR / "tmp")
REVAL_DIR = _env("REVAL_DIR", DATA_DIR / "revalidacao")
PESQUISA_DIR = _env("PESQUISA_DIR", DATA_DIR / "pesquisa" / "objetivos")


def usar_pylib() -> None:
    """Põe POC_PYLIB no início do sys.path, se definida.

    No Windows, r08 e r12 carregavam bibliotecas de uma pasta fora do venv
    (D:/poc-dados-data/revalidacao/pylib). No Docker as bibliotecas já estão na
    imagem, e esta função não faz nada.
    """
    pylib = os.environ.get("POC_PYLIB")
    if pylib:
        sys.path.insert(0, pylib)
