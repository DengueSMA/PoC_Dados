# syntax=docker/dockerfile:1
#
# PoC de dados — ambiente Python reprodutível (Windows, Linux e macOS, via Docker).
#
# - Python 3.11.9, a versão do Windows original (requirements.txt, linha 1).
# - Versões fixadas: requirements.txt + revalidacao/requirements.txt, com o lock completo
#   (docker/requirements.lock.txt) como constraints, para fixar também as transitivas.
# - Os dados NÃO entram na imagem: data/, outputs/, revalidacao/saidas/ e docs/figuras/ são
#   montados pelo docker-compose.yml.
# - Todas as bibliotecas têm wheel para linux/amd64 e linux/arm64 (Apple Silicon): não há
#   compilação nem GDAL/PROJ do sistema (pyogrio e pyproj trazem os seus).
#
# Imagem base fixada por digest (índice multi-arquitetura de python:3.11.9-slim-bookworm,
# obtido em 25/11/2026).
FROM python:3.11.9-slim-bookworm@sha256:8fb099199b9f2d70342674bd9dbccd3ed03a258f26bbd1d556822c6dfc60c317

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    TZ=America/Sao_Paulo \
    HOME=/tmp/home \
    MPLCONFIGDIR=/tmp/matplotlib \
    MPLBACKEND=Agg \
    PYSUS_CACHEPATH=/poc/data/cache/pysus

WORKDIR /poc

# Dependências primeiro (camada reaproveitada enquanto os requirements não mudam).
COPY requirements.txt /tmp/req/requirements.txt
COPY revalidacao/requirements.txt /tmp/req/revalidacao.txt
COPY docker/requirements.lock.txt /tmp/req/lock.txt
RUN pip install --root-user-action=ignore \
        -r /tmp/req/requirements.txt \
        -r /tmp/req/revalidacao.txt \
        -c /tmp/req/lock.txt \
    && pip check

# Código do pipeline (scripts/, revalidacao/, metodo-documental/, docs/ ...).
COPY . /poc

# Pastas graváveis por qualquer UID (o compose roda como o usuário do host).
RUN mkdir -p /tmp/home /tmp/matplotlib /poc/data \
    && chmod 1777 /tmp/home /tmp/matplotlib /poc/data

CMD ["python", "docker/smoke_test.py"]
