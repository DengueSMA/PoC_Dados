# Instala o microdatasus (binário do CRAN) numa biblioteca local do projeto.
# Uso: Rscript scripts/r/install.R [caminho_da_biblioteca]
args <- commandArgs(trailingOnly = TRUE)
lib <- if (length(args) >= 1) args[1] else file.path("r-lib")
dir.create(lib, showWarnings = FALSE, recursive = TRUE)
.libPaths(c(lib, .libPaths()))
options(repos = c(CRAN = "https://cloud.r-project.org"))
print(available.packages()["microdatasus", c("Package", "Version")])
# O CRAN só tem binário para Windows e macOS; no Linux instala do código-fonte
# (ou use a imagem Docker: docker compose --profile r ...). Obs.: nenhum script R usa o arrow.
tipo <- if (.Platform$OS.type == "windows" || Sys.info()[["sysname"]] == "Darwin") "binary" else "source"
install.packages(c("microdatasus", "jsonlite", "arrow"), lib = lib, type = tipo)
cat("microdatasus", as.character(packageVersion("microdatasus", lib.loc = lib)), "\n")
cat(R.version.string, "\n")
