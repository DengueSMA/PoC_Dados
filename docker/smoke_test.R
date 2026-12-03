# Teste rápido do perfil "r" (sem rede): R e microdatasus nas versões fixadas,
# funções usadas pelos scripts e escrita nas pastas montadas.
# Uso: docker compose --profile r run --rm r
falhas <- character()
ok <- function(msg) cat("[ok]    ", msg, "\n", sep = "")
falha <- function(msg) { cat("[FALHA] ", msg, "\n", sep = ""); falhas <<- c(falhas, msg) }

cat(R.version.string, "|", Sys.info()[["sysname"]], Sys.info()[["machine"]], "| CRAN:", getOption("repos")[["CRAN"]], "\n")

versoes <- c(microdatasus = "3.0.0")
for (p in names(versoes)) {
  v <- tryCatch(as.character(packageVersion(p)), error = function(e) NA)
  if (identical(v, versoes[[p]])) ok(paste(p, v)) else falha(paste0(p, ": esperado ", versoes[[p]], ", instalado ", v))
}
if (getRversion() == "4.6.1") ok("R 4.6.1") else falha(paste("R", getRversion(), "(esperado 4.6.1)"))

suppressMessages({ library(microdatasus); library(jsonlite) })
for (f in c("fetch_datasus", "process_sinan_dengue")) {
  if (exists(f, mode = "function")) ok(paste0("microdatasus::", f)) else falha(paste("função ausente:", f))
}
ok(paste("jsonlite", as.character(packageVersion("jsonlite"))))

for (pasta in c("data", "outputs", "revalidacao/saidas")) {
  arq <- file.path(pasta, ".smoke_test_escrita")
  r <- tryCatch({ writeLines("ok", arq); file.remove(arq) }, error = function(e) FALSE, warning = function(w) FALSE)
  if (isTRUE(r)) ok(paste("escrita em", pasta)) else falha(paste("sem permissão de escrita em", pasta))
}

if (length(falhas)) { cat("RESULTADO:", length(falhas), "falha(s)\n"); quit(status = 1) }
cat("RESULTADO: tudo ok\n")
