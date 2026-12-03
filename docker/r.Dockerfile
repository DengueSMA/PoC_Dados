# syntax=docker/dockerfile:1
#
# PoC de dados — perfil opcional "r": R 4.6.1 + microdatasus 3.0.0, as versões do Windows
# original (RELATORIO.md §3.2; revalidacao/requirements.txt). Usado só na conferência da
# extração do SINAN (scripts/r/06_sinan_microdatasus.R e revalidacao/r10b_microdatasus.R).
#
# A rocker/r-ver fixa o repositório CRAN num snapshot datado do Posit Package Manager, que
# serve binários para Linux; por isso não se usa o scripts/r/install.R aqui. O arrow da
# lista do install.R não é instalado: nenhum script R o usa.
#
# Base fixada por digest (índice multi-arquitetura, obtido em 25/11/2026). Essa imagem aponta o CRAN para
# https://p3m.dev/cran/__linux__/noble/2026-10-28 (snapshot de 28/10/2026), medido no smoke_test.R.
FROM rocker/r-ver:4.6.1@sha256:780bc87219250a6dfffef6c812999731986fd94d8d5f7e572d1157c923d1b4bb

ENV HOME=/tmp/home \
    TZ=America/Sao_Paulo

RUN install2.r --error --skipinstalled remotes jsonlite \
    && Rscript -e 'remotes::install_version("microdatasus", version = "3.0.0", upgrade = "never")' \
    && Rscript -e 'stopifnot(as.character(packageVersion("microdatasus")) == "3.0.0")' \
    && rm -rf /tmp/downloaded_packages

WORKDIR /poc
COPY . /poc
RUN mkdir -p /tmp/home /poc/data && chmod 1777 /tmp/home /poc/data

CMD ["Rscript", "docker/smoke_test.R"]
