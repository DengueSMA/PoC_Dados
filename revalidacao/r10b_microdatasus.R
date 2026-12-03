# P12: contagens de SJC/2015 pelo microdatasus, em nova chamada ao FTP do DATASUS.
# Saída: saidas/p12_microdatasus.json
# Biblioteca R opcional (no Windows original: D:/poc-dados-R/library). No Docker o microdatasus já está na imagem.
# Rodar da raiz do repositório: Rscript revalidacao/r10b_microdatasus.R
if (nzchar(Sys.getenv("POC_R_LIB"))) .libPaths(c(Sys.getenv("POC_R_LIB"), .libPaths()))
library(microdatasus)
vars <- c("ID_MN_RESI", "ID_MUNICIP", "CLASSI_FIN", "CRITERIO", "TPAUTOCTO", "EVOLUCAO", "HOSPITALIZ")
d <- fetch_datasus(year_start = 2015, year_end = 2015, information_system = "SINAN-DENGUE", vars = vars)
limpa <- function(x) { x <- trimws(as.character(x)); x <- sub("\\.0$", "", x); x[is.na(x) | x == ""] <- "vazio"; x }
sjc <- "354990"
res <- limpa(d$ID_MN_RESI) == sjc
out <- list(brasil = nrow(d), residencia = sum(res), notificacao = sum(limpa(d$ID_MUNICIP) == sjc))
for (c in c("CLASSI_FIN", "CRITERIO", "TPAUTOCTO", "EVOLUCAO", "HOSPITALIZ")) {
  t <- table(limpa(d[[c]][res]))
  for (k in names(t)) out[[paste0(c, "=", k)]] <- as.integer(t[[k]])
}
linhas <- sprintf('"%s": %d', names(out), unlist(out))
writeLines(c("{", paste(linhas, collapse = ",\n"), "}"), "revalidacao/saidas/p12_microdatasus.json")
cat(linhas, sep = "\n")
