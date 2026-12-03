# Extração do SINAN-Dengue com microdatasus para o recorte de checagem
# (São José dos Campos, 2015) e contagens para comparar com PySUS/FTP.
#
# Uso: Rscript scripts/r/06_sinan_microdatasus.R [ano] [ibge6] [biblioteca_R]
# Saídas (outputs/sinan/):
#   microdatasus_<ano>_<ibge6>_registros.csv  (registros filtrados, colunas-chave)
#   microdatasus_<ano>_<ibge6>_contagens.json (totais e tabelas de frequência)
#   microdatasus_<ano>_<ibge6>_rotulos.csv     (amostra pós-process_sinan_dengue)
args <- commandArgs(trailingOnly = TRUE)
ano <- if (length(args) >= 1) as.integer(args[1]) else 2015L
mun <- if (length(args) >= 2) args[2] else "354990"
if (length(args) >= 3) .libPaths(c(args[3], .libPaths()))

suppressMessages({
  library(microdatasus)
  library(jsonlite)
})

script_dir <- dirname(normalizePath(sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE))))
out_dir <- normalizePath(file.path(script_dir, "..", "..", "outputs", "sinan"), mustWork = FALSE)
dir.create(out_dir, showWarnings = FALSE, recursive = TRUE)

vars <- c("ID_MUNICIP", "ID_MN_RESI", "NU_ANO", "DT_NOTIFIC", "SEM_NOT", "DT_SIN_PRI", "SEM_PRI",
          "CLASSI_FIN", "CRITERIO", "TPAUTOCTO", "COMUNINF", "HOSPITALIZ", "EVOLUCAO",
          "CS_SEXO", "NU_IDADE_N", "DT_ENCERRA")

t0 <- Sys.time()
br <- fetch_datasus(year_start = ano, year_end = ano, information_system = "SINAN-DENGUE",
                    vars = vars, track_source = TRUE)
t_fetch <- as.numeric(difftime(Sys.time(), t0, units = "secs"))
n_br <- nrow(br)
cat("Brasil:", n_br, "registros em", round(t_fetch, 1), "s\n")
cat("Classes das colunas:", paste(names(br), sapply(br, function(x) class(x)[1]), sep = "=", collapse = ", "), "\n")

br[] <- lapply(br, function(x) if (is.factor(x)) as.character(x) else x)
resi <- br[!is.na(br$ID_MN_RESI) & as.character(br$ID_MN_RESI) == mun, ]
notif <- br[!is.na(br$ID_MUNICIP) & as.character(br$ID_MUNICIP) == mun, ]
rm(br); invisible(gc())

freq <- function(x) { t <- table(as.character(x), useNA = "ifany"); setNames(as.list(as.integer(t)), ifelse(is.na(names(t)), "NA", names(t))) }
cont <- list(
  ferramenta = paste("microdatasus", as.character(packageVersion("microdatasus"))),
  r = R.version.string,
  ano_arquivo = ano, municipio_ibge6 = mun,
  registros_brasil = n_br, seg_fetch = t_fetch,
  residencia_total = nrow(resi), notificacao_total = nrow(notif),
  residencia_NU_ANO = freq(resi$NU_ANO),
  residencia_CLASSI_FIN = freq(resi$CLASSI_FIN),
  residencia_CRITERIO = freq(resi$CRITERIO),
  residencia_TPAUTOCTO = freq(resi$TPAUTOCTO),
  residencia_HOSPITALIZ = freq(resi$HOSPITALIZ),
  residencia_EVOLUCAO = freq(resi$EVOLUCAO),
  residencia_SEM_PRI = freq(resi$SEM_PRI),
  residencia_SEM_NOT = freq(resi$SEM_NOT),
  fonte = if (!is.null(attr(resi, "source"))) attr(resi, "source") else NA
)
write_json(cont, file.path(out_dir, sprintf("microdatasus_%d_%s_contagens.json", ano, mun)), auto_unbox = TRUE, pretty = TRUE)
write.csv(resi, file.path(out_dir, sprintf("microdatasus_%d_%s_registros.csv", ano, mun)), row.names = FALSE, fileEncoding = "UTF-8")

# Rotulagem: process_sinan_dengue converte códigos em rótulos.
rot <- tryCatch(process_sinan_dengue(resi, municipality_data = TRUE), error = function(e) { cat("ERRO process_sinan_dengue:", conditionMessage(e), "\n"); NULL })
if (!is.null(rot)) {
  cat("Colunas após process_sinan_dengue:", paste(names(rot), collapse = ", "), "\n")
  for (v in c("CLASSI_FIN", "CRITERIO", "TPAUTOCTO", "HOSPITALIZ", "EVOLUCAO")) {
    if (v %in% names(rot)) { cat(v, ":\n"); print(table(rot[[v]], useNA = "ifany")) }
  }
  write.csv(head(rot, 200), file.path(out_dir, sprintf("microdatasus_%d_%s_rotulos.csv", ano, mun)), row.names = FALSE, fileEncoding = "UTF-8")
}
cat("residencia:", nrow(resi), " notificacao:", nrow(notif), "\n")
