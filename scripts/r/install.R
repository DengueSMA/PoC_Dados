# Instala o microdatasus (binário do CRAN) numa biblioteca local do projeto.
# Uso: Rscript scripts/r/install.R [caminho_da_biblioteca]
args <- commandArgs(trailingOnly = TRUE)
lib <- if (length(args) >= 1) args[1] else file.path("r-lib")
dir.create(lib, showWarnings = FALSE, recursive = TRUE)
.libPaths(c(lib, .libPaths()))
options(repos = c(CRAN = "https://cloud.r-project.org"))
print(available.packages()["microdatasus", c("Package", "Version")])
install.packages(c("microdatasus", "jsonlite", "arrow"), lib = lib, type = "binary")
cat("microdatasus", as.character(packageVersion("microdatasus", lib.loc = lib)), "\n")
cat(R.version.string, "\n")
