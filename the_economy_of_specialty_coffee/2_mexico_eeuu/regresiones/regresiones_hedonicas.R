###############################################################################
#  REGRESIONES HEDÓNICAS DEL PRECIO DEL CAFÉ DE ESPECIALIDAD
#  Suiza (CH), México (MX) y Estados Unidos (US)
#
#  Variable dependiente: log(precio por kg en USD), convertido con el tipo de
#  cambio OFICIAL (Federal Reserve H.10 como fuente principal).
#
#  Cómo usarlo: en RStudio, ejecuta sección por sección (cursor dentro de la
#  sección y Ctrl+Alt+T). Desde la consola: Rscript regresiones_hedonicas.R
#  Paquetes: R base + sandwich + lmtest (errores estándar agrupados).
#
#  NO modifica nada de ../output: solo lee coffees_international.csv y escribe
#  en esta carpeta (regresiones/).
###############################################################################


# =============================================================================
# 0. PARÁMETROS
# =============================================================================

# Open the_economy_of_specialty_coffee.Rproj (or setwd() to that folder) so "." is the project root
ruta_mxus   <- normalizePath(file.path(Sys.getenv("SCRAPING_CAFE", "."), "2_mexico_eeuu"))
carpeta_reg <- file.path(ruta_mxus, "regresiones")
carpeta_fx  <- file.path(carpeta_reg, "fx_raw")
archivo_csv <- file.path(ruta_mxus, "output", "coffees_international.csv")
archivo_ecb <- file.path(ruta_mxus, "data", "fx_rates.csv")

MIN_PRODUCTOS <- 5        # productos distintos para tener dummy propia
PESO_MIN <- 100           # formato principal: 100-1000 g
PESO_MAX <- 1000
DESCARGAR_FX <- FALSE     # TRUE = volver a bajar H.10 y Banxico (si no, usa fx_raw/)

suppressPackageStartupMessages({
  for (p in c("sandwich", "lmtest")) {
    if (!requireNamespace(p, quietly = TRUE)) install.packages(p, repos = "https://cloud.r-project.org")
  }
  library(sandwich); library(lmtest)
})
dir.create(carpeta_fx, showWarnings = FALSE, recursive = TRUE)
setwd(carpeta_reg)


# =============================================================================
# 1. TIPO DE CAMBIO OFICIAL
# =============================================================================
# Principal: Federal Reserve H.10 "noon buying rates in New York" (las mismas
#   series que FRED DEXMXUS y DEXSZUS). FRED no respondió (timeout), así que se
#   lee la publicación semanal H.10 de federalreserve.gov, que es la fuente
#   original de esas series.
# Robustez: Banxico FIX (MXN) y, para CHF, el BCE (cruce vía EUR) porque el
#   portal de datos del SNB solo ofrece medias mensuales/anuales por API.
# Regla de fecha: último día hábil <= date_scraped con dato publicado.

url_h10 <- "https://www.federalreserve.gov/releases/h10/current/default.htm"
url_bx  <- "https://www.banxico.org.mx/tipcamb/tipCamMIAction.do"
if (DESCARGAR_FX) {
  try(download.file(url_h10, file.path(carpeta_fx, "h10.html"), quiet = TRUE))
  try(download.file(url_bx,  file.path(carpeta_fx, "banxico_fix.html"), quiet = TRUE))
}

texto_plano <- function(f) {
  t <- paste(readLines(f, warn = FALSE), collapse = " ")
  t <- iconv(t, from = "latin1", to = "ASCII", sub = " ")   # la pagina de Banxico viene en latin1
  t <- gsub("<[^>]+>", " ", t); t <- gsub("&nbsp;", " ", t)
  gsub("\\s+", " ", t)
}

# 1a. H.10: cabecera de fechas y filas MEXICO PESO / SWITZERLAND FRANC
h10 <- texto_plano(file.path(carpeta_fx, "h10.html"))
fecha_pub <- regmatches(h10, regexpr("Release Date: [A-Za-z]+ [0-9]+, [0-9]{4}", h10))
anio <- sub(".*, ", "", fecha_pub)
cab <- regmatches(h10, regexpr("COUNTRY CURRENCY ([A-Z][a-z]{2}\\.? [0-9]+ ?)+", h10))
dias <- regmatches(cab, gregexpr("[A-Z][a-z]{2}\\.? [0-9]+", cab))[[1]]
meses <- c(Jan = 1, Feb = 2, Mar = 3, Apr = 4, May = 5, Jun = 6, Jul = 7, Aug = 8,
           Sep = 9, Oct = 10, Nov = 11, Dec = 12)   # sin depender del idioma del sistema
fechas_h10 <- as.Date(sprintf("%s-%02d-%02d", anio, meses[substr(dias, 1, 3)],
                              as.integer(sub(".* ", "", dias))))
fila_h10 <- function(pat) {
  m <- regmatches(h10, regexpr(paste0(pat, "( [0-9.]+| ND)+"), h10))
  v <- strsplit(sub(paste0(pat, " "), "", m), " ")[[1]]
  suppressWarnings(as.numeric(v[seq_along(fechas_h10)]))
}
h10_tab <- data.frame(fecha = fechas_h10,
                      MXN = fila_h10("MEXICO PESO"),
                      CHF = fila_h10("SWITZERLAND FRANC"))
cat("H.10 publicado:", fecha_pub, "\n"); print(h10_tab)

# 1b. Banxico FIX (pesos por dólar)
bx <- texto_plano(file.path(carpeta_fx, "banxico_fix.html"))
m <- gregexpr("([0-9]{2}/[0-9]{2}/[0-9]{4}) ([0-9.]+|N/E)", bx)
filas <- regmatches(bx, m)[[1]]
bx_tab <- data.frame(fecha = as.Date(sub(" .*", "", filas), "%d/%m/%Y"),
                     FIX = suppressWarnings(as.numeric(sub(".* ", "", filas))))
bx_tab <- unique(bx_tab[!is.na(bx_tab$FIX), ])
print(bx_tab)

# 1c. BCE (unidades por EUR) -> unidades por USD = moneda / USD
ecb <- read.csv(archivo_ecb, stringsAsFactors = FALSE)
ecb$fecha <- as.Date(ecb$date)
ecb$CHF_por_USD <- ecb$CHF / ecb$USD
ecb$MXN_por_USD <- ecb$MXN / ecb$USD

ultimo <- function(fechas, valores, hasta) {
  ok <- which(fechas <= hasta & !is.na(valores))
  i <- ok[which.max(fechas[ok])]
  list(fecha = fechas[i], valor = valores[i])
}

# Fechas de captura de cada mercado (una por mercado en estos datos)
fechas_captura <- c(CH = as.Date("2026-12-06"), MX = as.Date("2026-12-13"),
                    US = as.Date("2026-12-13"))

fx_filas <- list()
agrega <- function(mercado, moneda, fuente, rol, r, objetivo) {
  fx_filas[[length(fx_filas) + 1]] <<- data.frame(
    mercado = mercado, moneda = moneda, fuente = fuente, rol = rol,
    fecha_captura = objetivo, fecha_tc = r$fecha,
    dias_desfase = as.integer(objetivo - r$fecha),
    unidades_por_usd = r$valor, usd_por_unidad = 1 / r$valor)
}
# Principal H.10
agrega("CH", "CHF", "Fed H.10 noon buying rate (=FRED DEXSZUS)", "principal",
       ultimo(h10_tab$fecha, h10_tab$CHF, fechas_captura["CH"]), fechas_captura["CH"])
agrega("MX", "MXN", "Fed H.10 noon buying rate (=FRED DEXMXUS)", "principal",
       ultimo(h10_tab$fecha, h10_tab$MXN, fechas_captura["MX"]), fechas_captura["MX"])
agrega("US", "USD", "USD (sin conversion)", "principal",
       list(fecha = fechas_captura["US"], valor = 1), fechas_captura["US"])
# Robustez
agrega("CH", "CHF", "BCE cruce via EUR (SNB diario no disponible por API)", "robustez",
       ultimo(ecb$fecha, ecb$CHF_por_USD, fechas_captura["CH"]), fechas_captura["CH"])
agrega("MX", "MXN", "Banxico FIX", "robustez",
       ultimo(bx_tab$fecha, bx_tab$FIX, fechas_captura["MX"]), fechas_captura["MX"])
agrega("US", "USD", "USD (sin conversion)", "robustez",
       list(fecha = fechas_captura["US"], valor = 1), fechas_captura["US"])
agrega("MX", "MXN", "BCE cruce via EUR", "referencia",
       ultimo(ecb$fecha, ecb$MXN_por_USD, fechas_captura["MX"]), fechas_captura["MX"])
fx_oficial <- do.call(rbind, fx_filas); rownames(fx_oficial) <- NULL
write.csv(fx_oficial, file.path(carpeta_reg, "fx_oficial.csv"), row.names = FALSE)
print(fx_oficial)

tc <- function(rol) setNames(fx_oficial$usd_por_unidad[fx_oficial$rol == rol],
                             fx_oficial$mercado[fx_oficial$rol == rol])
usd_principal <- tc("principal"); usd_robustez <- tc("robustez")


# =============================================================================
# 2. DATOS Y PRECIO EN USD OFICIAL
# =============================================================================

cafe <- read.csv(archivo_csv, encoding = "UTF-8", na.strings = c("", "NA"),
                 stringsAsFactors = FALSE, check.names = FALSE,
                 colClasses = c(seller_id = "character", product_id = "character",
                                variant_id = "character"))
dim(cafe)   # 21508 x 89

cafe$prod_key <- paste(cafe$seller_id, cafe$product_id, sep = "|")
cafe$price_per_kg_usd_oficial <- cafe$price_per_kg_local * usd_principal[cafe$market_country]
cafe$price_per_kg_usd_robustez <- cafe$price_per_kg_local * usd_robustez[cafe$market_country]

# Comparación con la conversión del BCE que ya trae la base
aggregate(cbind(price_per_kg_usd, price_per_kg_usd_oficial) ~ market_country,
          data = cafe, FUN = median)


# =============================================================================
# 3. MUESTRA
# =============================================================================
# 3a. Exclusiones documentadas: precios de relleno y productos no comparables
#     (identificados a mano revisando las colas de la distribución).
excluir <- data.frame(
  seller_id = c("U026", "U038", "U038", "U038", "U049",
                "M007", "M001", "M033", "M035", "M044"),
  patron = c("^Eugenioides", "^DARK MATTER$", "^EARTHSHINE$", "^Cross Church Blend$",
             "^Seasoning Beans", "^Bit.cora de Caf", "lts de Caf. Americano",
             "^Concentrado de Caf", "^Chiclosos de caf", "^Caf. con Az.car"),
  motivo = c("precio de relleno de la tienda (94.218,95 USD por 4 oz)",
             rep("precio mayorista / marca blanca (etiqueta bigface-ws), no minorista", 3),
             "granos para 'curar' molinos, no para consumo",
             "no es cafe en grano/molido (cuaderno/kit)",
             "bebida preparada (litros)", "concentrado liquido",
             "dulce de cafe", "cafe con azucar (producto soluble/preparado)"),
  stringsAsFactors = FALSE)
cafe$excl_motivo <- NA_character_
for (i in seq_len(nrow(excluir))) {
  s <- cafe$seller_id == excluir$seller_id[i] &
       grepl(excluir$patron[i], cafe$product_name, perl = TRUE)
  cafe$excl_motivo[s] <- excluir$motivo[i]
}
excluidos <- cafe[!is.na(cafe$excl_motivo),
                  c("market_country", "seller_id", "seller_name", "product_name",
                    "weight_g", "price_original", "currency_original",
                    "price_per_kg_usd_oficial", "excl_motivo", "url")]
write.csv(excluidos, file.path(carpeta_reg, "excluidos_regresion.csv"), row.names = FALSE,
          fileEncoding = "UTF-8")
table(excluidos$market_country, excluidos$excl_motivo)

# 3b. Filas utilizables: con precio/kg y peso, sin exclusiones, sin "solo suscripción"
base <- subset(cafe, !is.na(price_per_kg_usd_oficial) & !is.na(weight_g) &
                 price_per_kg_usd_oficial > 0 & is.na(excl_motivo) &
                 sale_type != "subscription only")
base$en_stock <- !is.na(base$in_stock) & toupper(as.character(base$in_stock)) == "TRUE"
table(base$market_country, base$en_stock)


# =============================================================================
# 4. VARIABLES EXPLICATIVAS
# =============================================================================

nombre_limpio <- function(x) {
  x <- iconv(x, from = "UTF-8", to = "ASCII//TRANSLIT")
  x <- tolower(x); x <- gsub("\\(.*?\\)", "", x)
  x <- gsub("[^a-z0-9]+", "_", x); gsub("^_+|_+$", "", x)
}
separar <- function(x) {
  lapply(strsplit(ifelse(is.na(x), "", x), ";", fixed = TRUE),
         function(v) unique(trimws(v[trimws(v) != ""])))
}
# Dummies multietiqueta (misma lógica que limpieza_y_dummies.R): categorías con
# >= min_prod productos distintos tienen dummy; el resto va a <prefijo>otra;
# la base (omitida) es "sin información".
crear_dummies <- function(df, variable, prefijo, min_prod = MIN_PRODUCTOS,
                          mapa = NULL, verbose = FALSE) {
  lista <- separar(df[[variable]])
  if (!is.null(mapa)) lista <- lapply(lista, function(v) {
    if (!length(v)) return(v); g <- unname(mapa[v]); g[is.na(g)] <- "Otra"; unique(g) })
  largo <- data.frame(id = rep(df$prod_key, lengths(lista)), cat = unlist(lista))
  n_prod <- sort(tapply(largo$id, largo$cat, function(z) length(unique(z))), decreasing = TRUE)
  frec  <- names(n_prod)[n_prod >= min_prod & names(n_prod) != "Otra"]
  raras <- setdiff(names(n_prod), frec)
  for (k in frec) df[[paste0(prefijo, nombre_limpio(k))]] <-
    as.integer(vapply(lista, function(v) k %in% v, logical(1)))
  if (length(raras)) df[[paste0(prefijo, "otra")]] <-
    as.integer(vapply(lista, function(v) any(v %in% raras), logical(1)))
  if (verbose) { cat("\n==", variable, "==\n"); print(n_prod) }
  df
}

# Mapas de agrupación (ampliados respecto al estudio suizo con variedades
# mexicanas y de EE. UU.)
mapa_familias <- c(
  "Geisha/Gesha" = "Geisha",
  "Bourbon" = "Bourbon", "Red Bourbon" = "Bourbon", "Yellow Bourbon" = "Bourbon",
  "Pink Bourbon" = "Bourbon", "Bourbon Pointu/Laurina" = "Bourbon",
  "Bourbon Aji" = "Bourbon", "Mibirizi" = "Bourbon",
  "Typica" = "Typica", "Maragogype" = "Typica", "Java" = "Typica", "Kent" = "Typica",
  "Pache" = "Typica", "Pluma Hidalgo" = "Typica",
  "Caturra" = "Caturra_Catuai", "Catuai" = "Caturra_Catuai", "Pacas" = "Caturra_Catuai",
  "Villa Sarchi" = "Caturra_Catuai", "Mundo Novo" = "Caturra_Catuai",
  "Acaia" = "Caturra_Catuai", "Topazio" = "Caturra_Catuai", "Garnica" = "Caturra_Catuai",
  "SL28" = "SL_Kenia", "SL34" = "SL_Kenia", "SL14" = "SL_Kenia",
  "Heirloom (Ethiopian landraces)" = "Landrace_Etiopia", "Wush Wush" = "Landrace_Etiopia",
  "Konka" = "Landrace_Etiopia", "Rume Sudan" = "Landrace_Etiopia", "Mokka" = "Landrace_Etiopia",
  "Pacamara" = "Pacamara", "Marago" = "Pacamara",
  "Catimor" = "Hibridos_Timor", "Sarchimor" = "Hibridos_Timor", "Castillo" = "Hibridos_Timor",
  "Colombia (variety)" = "Hibridos_Timor", "Ruiru 11" = "Hibridos_Timor",
  "Batian" = "Hibridos_Timor", "Parainema" = "Hibridos_Timor", "Marsellesa" = "Hibridos_Timor",
  "Lempira" = "Hibridos_Timor", "IHCAFE 90" = "Hibridos_Timor", "Tabi" = "Hibridos_Timor",
  "Obata" = "Hibridos_Timor", "Icatu" = "Hibridos_Timor", "Catucai" = "Hibridos_Timor",
  "Catigua" = "Hibridos_Timor", "Arara" = "Hibridos_Timor",
  "Centroamericano (H1)" = "Hibridos_Timor", "S795" = "Hibridos_Timor",
  "Oro Azteca" = "Hibridos_Timor", "Anacafe 14" = "Hibridos_Timor",
  "Costa Rica 95" = "Hibridos_Timor", "Starmaya" = "Hibridos_Timor",
  "Mundo Maya" = "Hibridos_Timor", "Ethiosar" = "Hibridos_Timor",
  "Sidra" = "Exoticas", "Chiroso" = "Exoticas", "Mejorado" = "Exoticas",
  "Ombligon" = "Exoticas", "Papayo" = "Exoticas", "Eugenioides" = "Exoticas")
mapa_proceso <- c("washed" = "lavado", "natural" = "natural", "honey" = "honey",
                  "anaerobic" = "fermentacion_especial",
                  "carbonic maceration" = "fermentacion_especial",
                  "experimental" = "fermentacion_especial",
                  "monsooned" = "otros", "wet-hulled" = "otros")
mapa_region <- c(
  setNames(rep("Africa", 15), c("Ethiopia", "Kenya", "Tanzania", "Uganda", "Rwanda",
    "Burundi", "Malawi", "Cameroon", "DR Congo", "Zambia", "Zimbabwe", "Madagascar",
    "Africa (unspecified)", "Yemen", "Sudan")),
  setNames(rep("Sudamerica", 7), c("Brazil", "Colombia", "Peru", "Ecuador", "Bolivia",
    "Venezuela", "South America (unspecified)")),
  setNames(rep("Centroamerica_Caribe", 12), c("Guatemala", "Mexico", "Honduras",
    "Costa Rica", "El Salvador", "Nicaragua", "Panama", "Cuba", "Dominican Republic",
    "Haiti", "Central America (unspecified)", "Puerto Rico")),
  setNames(rep("Asia_Pacifico", 14), c("India", "Indonesia", "Vietnam",
    "Papua New Guinea", "Laos", "Timor-Leste", "Nepal", "Thailand", "China", "Myanmar",
    "Taiwan", "Philippines", "Australia", "Asia (unspecified)")),
  "United States (Hawaii)" = "Islas_premium", "Jamaica" = "Islas_premium",
  "Latin America (unspecified)" = "Latam_sin_especificar")

es_true <- function(x) as.integer(!is.na(x) & toupper(as.character(x)) == "TRUE")

# Número de notas de cata: trozos separados por , ; / y conjunciones
contar_notas <- function(x) {
  x <- ifelse(is.na(x), "", tolower(x))
  x <- gsub("\\b(y|and|und|et|&)\\b", ",", x, perl = TRUE)
  vapply(strsplit(x, "[,;/|.]"), function(v) sum(nchar(trimws(v)) > 1), integer(1))
}

preparar <- function(df) {
  df$log_precio <- log(df$price_per_kg_usd_oficial)
  df$log_precio_rob <- log(df$price_per_kg_usd_robustez)
  df$log_peso <- log(df$weight_g)
  # formato del paquete (base = 200-299 g)
  df$fmt_100_199 <- as.integer(df$weight_g < 200)
  df$fmt_300_399 <- as.integer(df$weight_g >= 300 & df$weight_g < 400)
  df$fmt_400_599 <- as.integer(df$weight_g >= 400 & df$weight_g < 600)
  df$fmt_600_999 <- as.integer(df$weight_g >= 600 & df$weight_g < 1000)
  df$fmt_1000    <- as.integer(df$weight_g >= 1000)
  # altitud y score: no se imputan; valor 0 + dummy de faltante
  df$tiene_altitud <- as.integer(!is.na(df$altitude_mean_m))
  df$altitud_c_km  <- ifelse(is.na(df$altitude_mean_m), 0, (df$altitude_mean_m - 1500) / 1000)
  df$tiene_score   <- as.integer(!is.na(df$cupping_score))
  df$score_c       <- ifelse(is.na(df$cupping_score), 0, df$cupping_score - 85)
  df$n_notas       <- contar_notas(df$tasting_notes)
  df$blend         <- as.integer(!is.na(df$is_blend) & df$is_blend == "blend")
  df$blend_sin_info <- as.integer(is.na(df$is_blend))
  df$d_decaf       <- es_true(df$decaf)
  df$d_organico    <- as.integer(!is.na(df$organic))
  df$d_fairtrade   <- es_true(df$fairtrade)
  df$d_direct_trade <- es_true(df$direct_trade)
  df$d_microlote   <- as.integer(df$lot_type %in% c("microlot", "nanolot"))
  df$d_lote_competicion <- as.integer(df$lot_type %in% "competition lot")
  df$d_premio      <- es_true(df$coe_or_award)
  df$d_on_sale     <- es_true(df$on_sale)
  df$d_robusta     <- as.integer(grepl("robusta", df$species))
  # uso (base: no declarado)
  df$uso_espresso <- as.integer(df$intended_use %in% "espresso")
  df$uso_filtro   <- as.integer(df$intended_use %in% "filter")
  df$uso_omni     <- as.integer(df$intended_use %in% "omni")
  # tueste (base: no declarado)
  for (t in c("light", "medium-light", "medium", "medium-dark", "dark"))
    df[[paste0("tueste_", gsub("-", "_", t))]] <- as.integer(df$roast_level %in% t)
  # tipo de vendedor (base: tostador)
  tv <- c("cafeteria-tostador" = "vend_cafeteria_tostador", "tienda" = "vend_tienda",
          "cadena-tostador" = "vend_cadena", "finca-tostador" = "vend_finca",
          "cooperativa-tostador" = "vend_cooperativa", "cafeteria" = "vend_cafeteria")
  st <- iconv(df$seller_type, "UTF-8", "ASCII//TRANSLIT")
  for (k in names(tv)) df[[tv[k]]] <- as.integer(st %in% k)
  # mercado (base: CH)
  df$mercado_MX <- as.integer(df$market_country == "MX")
  df$mercado_US <- as.integer(df$market_country == "US")
  # dummies multietiqueta, calculadas sobre la muestra de estimación
  df <- crear_dummies(df, "variety", "varfam_", min_prod = MIN_PRODUCTOS, mapa = mapa_familias)
  df <- crear_dummies(df, "process", "procgr_", min_prod = MIN_PRODUCTOS, mapa = mapa_proceso)
  df <- crear_dummies(df, "origin_country", "pais_", min_prod = MIN_PRODUCTOS)
  df <- crear_dummies(df, "origin_country", "region_", min_prod = MIN_PRODUCTOS, mapa = mapa_region)
  df
}

regresores_base <- function(df, origen = c("pais", "region")) {
  origen <- match.arg(origen)
  g <- function(p) grep(p, names(df), value = TRUE)
  c("log_peso", g("^varfam_"), g("^procgr_"), g(paste0("^", origen, "_")),
    "altitud_c_km", "tiene_altitud", "score_c", "tiene_score", "n_notas",
    "blend", "blend_sin_info", "d_decaf", "d_robusta", "d_organico", "d_fairtrade",
    "d_direct_trade", "d_microlote", "d_lote_competicion", "d_premio",
    g("^uso_"), g("^tueste_"), "d_on_sale", g("^vend_"))
}


# =============================================================================
# 5. FUNCIONES DE ESTIMACIÓN
# =============================================================================

# Ajusta lm quitando regresores sin variación o perfectamente colineales y
# devuelve coeficientes con EE agrupados por vendedor.
estimar <- function(df, x, nombre, y = "log_precio", fe_vendedor = FALSE) {
  x <- x[vapply(x, function(v) length(unique(df[[v]])) > 1, logical(1))]
  repeat {
    f <- reformulate(c(x, if (fe_vendedor) "factor(seller_id)"), response = y)
    m <- lm(f, data = df)
    al <- intersect(names(coef(m))[is.na(coef(m))], x)
    if (!length(al)) break
    x <- setdiff(x, al)
  }
  stopifnot(nobs(m) == nrow(df))
  V <- vcovCL(m, cluster = df$seller_id, type = "HC1")
  ct <- coeftest(m, vcov. = V)
  keep <- !grepl("^factor\\(seller_id\\)", rownames(ct))
  tab <- data.frame(modelo = nombre, variable = rownames(ct)[keep],
                    b = ct[keep, 1], ee_cluster = ct[keep, 2], p = ct[keep, 4],
                    row.names = NULL)
  tab$prima_pct <- (exp(tab$b) - 1) * 100
  tab$ic95_inf_pct <- (exp(tab$b - 1.96 * tab$ee_cluster) - 1) * 100
  tab$ic95_sup_pct <- (exp(tab$b + 1.96 * tab$ee_cluster) - 1) * 100
  info <- data.frame(modelo = nombre, N = nobs(m),
                     productos = length(unique(df$prod_key)),
                     vendedores = length(unique(df$seller_id)),
                     r2 = summary(m)$r.squared, r2_ajustado = summary(m)$adj.r.squared)
  list(modelo = m, V = V, tabla = tab, info = info, x = x, datos = df)
}

resumen <- function(r) {
  cat("\n#####", r$info$modelo, "  N =", r$info$N, "  productos =", r$info$productos,
      "  vendedores =", r$info$vendedores, "  R2 aj. =", round(r$info$r2_ajustado, 3), "\n")
  print(head(r$tabla[order(r$tabla$p), c("variable", "b", "ee_cluster", "p", "prima_pct")], 15),
        digits = 3)
  invisible(r)
}


# =============================================================================
# 6. M1: REGRESIONES POR PAÍS (en stock, 100-1000 g)
# =============================================================================

principal <- subset(base, en_stock & weight_g >= PESO_MIN & weight_g <= PESO_MAX)
todas     <- subset(base, weight_g >= PESO_MIN & weight_g <= PESO_MAX)
table(principal$market_country)

res <- list()
for (k in c("CH", "MX", "US")) {
  d <- preparar(principal[principal$market_country == k, ])
  res[[paste0("M1_", k)]] <- resumen(estimar(d, regresores_base(d, "pais"), paste0("M1_", k)))
  # Robustez: también productos agotados
  d2 <- preparar(todas[todas$market_country == k, ])
  res[[paste0("M1_", k, "_todos")]] <- resumen(
    estimar(d2, regresores_base(d2, "pais"), paste0("M1_", k, "_todos")))
  # Robustez: dummies de formato en vez de log(peso)
  xf <- c(setdiff(regresores_base(d, "pais"), "log_peso"), grep("^fmt_", names(d), value = TRUE))
  res[[paste0("M1_", k, "_formato")]] <- resumen(estimar(d, xf, paste0("M1_", k, "_formato")))
}


# =============================================================================
# 7. M2: INTERNACIONAL APILADO CON EFECTOS FIJOS DE MERCADO
# =============================================================================
# Las dummies de variedad/proceso/origen se recalculan en la muestra conjunta,
# así que todos los mercados comparten las mismas categorías.

dint <- preparar(principal)
x_m2 <- c("mercado_MX", "mercado_US", regresores_base(dint, "pais"))
res$M2 <- resumen(estimar(dint, x_m2, "M2_internacional"))
# Robustez: tipo de cambio alternativo (Banxico FIX / BCE). Dentro de cada país
# es una constante, así que solo cambian los efectos fijos de mercado.
res$M2_tc_robustez <- resumen(estimar(dint, x_m2, "M2_tc_robustez", y = "log_precio_rob"))
# Robustez: con productos agotados
dint_t <- preparar(todas)
res$M2_todos <- resumen(estimar(dint_t, c("mercado_MX", "mercado_US",
                                          regresores_base(dint_t, "pais")), "M2_todos"))
# Robustez: regiones de origen en lugar de países
res$M2_region <- resumen(estimar(dint, c("mercado_MX", "mercado_US",
                                         regresores_base(dint, "region")), "M2_region"))


# =============================================================================
# 8. M3: INTERACCIONES MERCADO x ATRIBUTOS CLAVE
# =============================================================================
# Base = Suiza. Para MX y US, la prima implícita del atributo es b + b_interacción.
# Origen por regiones (con países habría demasiadas interacciones).

atrib <- c("varfam_geisha", "procgr_natural", "procgr_fermentacion_especial",
           "region_africa", "region_centroamerica_caribe", "region_sudamerica",
           "altitud_c_km", "tiene_altitud", "d_decaf", "d_lote_competicion")
atrib <- intersect(atrib, names(dint))
for (a in atrib) for (mk in c("MX", "US"))
  dint[[paste0("x", mk, "_", a)]] <- dint[[a]] * dint[[paste0("mercado_", mk)]]
x_m3 <- c("mercado_MX", "mercado_US", regresores_base(dint, "region"),
          grep("^x(MX|US)_", names(dint), value = TRUE))
res$M3 <- resumen(estimar(dint, x_m3, "M3_interacciones"))

# Primas implícitas por mercado con EE de la combinación lineal
primas_m3 <- do.call(rbind, lapply(atrib, function(a) {
  do.call(rbind, lapply(c("CH", "MX", "US"), function(mk) {
    b <- coef(res$M3$modelo); V <- res$M3$V
    w <- setNames(rep(0, length(b)), names(b)); w[a] <- 1
    if (mk != "CH") { ia <- paste0("x", mk, "_", a); if (ia %in% names(b)) w[ia] <- 1 }
    w[is.na(b)] <- 0; b[is.na(b)] <- 0
    est <- sum(w * b); ee <- sqrt(drop(t(w) %*% V[names(w), names(w)] %*% w))
    data.frame(atributo = a, mercado = mk, b = est, ee = ee,
               prima_pct = (exp(est) - 1) * 100,
               ic95_inf_pct = (exp(est - 1.96 * ee) - 1) * 100,
               ic95_sup_pct = (exp(est + 1.96 * ee) - 1) * 100)
  }))
}))
# Contraste: ¿la prima es igual en los tres mercados? (Wald con EE agrupados)
primas_m3$p_igualdad <- NA
for (a in atrib) {
  ia <- intersect(paste0("x", c("MX", "US"), "_", a), names(coef(res$M3$modelo)))
  ia <- ia[!is.na(coef(res$M3$modelo)[ia])]
  if (length(ia)) {
    b <- coef(res$M3$modelo)[ia]; V <- res$M3$V[ia, ia, drop = FALSE]
    w <- drop(t(b) %*% solve(V) %*% b)
    primas_m3$p_igualdad[primas_m3$atributo == a] <- pchisq(w, df = length(ia), lower.tail = FALSE)
  }
}
print(primas_m3, digits = 3)
write.csv(primas_m3, file.path(carpeta_reg, "primas_m3_por_mercado.csv"), row.names = FALSE)


# =============================================================================
# 9. M4: EFECTOS FIJOS DE VENDEDOR (robustez)
# =============================================================================
# Compara cafés dentro de la misma tienda: absorbe nivel de precios del tostador,
# del mercado y del tipo de vendedor.
x_m4 <- setdiff(regresores_base(dint, "pais"), grep("^vend_", names(dint), value = TRUE))
res$M4 <- resumen(estimar(dint, x_m4, "M4_fe_vendedor", fe_vendedor = TRUE))


# =============================================================================
# 10. TABLAS (CSV + HTML)
# =============================================================================

tabla_larga <- do.call(rbind, lapply(res, `[[`, "tabla"))
info_modelos <- do.call(rbind, lapply(res, `[[`, "info")); rownames(info_modelos) <- NULL
tabla_larga <- merge(tabla_larga, info_modelos, by = "modelo", sort = FALSE)
write.csv(tabla_larga, file.path(carpeta_reg, "tablas_regresion.csv"), row.names = FALSE)
write.csv(info_modelos, file.path(carpeta_reg, "resumen_modelos.csv"), row.names = FALSE)
print(info_modelos, digits = 3)

estrellas <- function(p) ifelse(p < 0.01, "***", ifelse(p < 0.05, "**", ifelse(p < 0.1, "*", "")))
etiqueta <- function(v) {
  e <- c(log_peso = "log(peso g)", altitud_c_km = "altitud (+1000 m)",
         tiene_altitud = "declara altitud", score_c = "score (+1 punto)",
         tiene_score = "declara score", n_notas = "n. de notas de cata",
         mercado_MX = "Mercado: México", mercado_US = "Mercado: EE. UU.",
         "(Intercept)" = "Constante")
  out <- ifelse(v %in% names(e), e[v], v)
  out <- sub("^pais_united_states$", "Origen: Hawaii (EE. UU.)", out)
  out <- sub("^varfam_", "Variedad: ", out); out <- sub("^procgr_", "Proceso: ", out)
  out <- sub("^pais_", "Origen: ", out);     out <- sub("^region_", "Region: ", out)
  out <- sub("^(d_|vend_|uso_|tueste_|fmt_)", "\\1", out)
  gsub("_", " ", out)
}
tabla_html <- function(modelos, titulo) {
  tl <- tabla_larga[tabla_larga$modelo %in% modelos, ]
  vars <- unique(tl$variable)
  orden <- c("(Intercept)", "mercado_MX", "mercado_US", "log_peso")
  vars <- c(intersect(orden, vars), setdiff(vars, orden))
  celda <- function(mo, v) {
    r <- tl[tl$modelo == mo & tl$variable == v, ]
    if (!nrow(r)) return("")
    sprintf("%+.1f%%%s<br><small>%.3f (%.3f)</small>", r$prima_pct, estrellas(r$p), r$b, r$ee_cluster)
  }
  filas <- vapply(vars, function(v) paste0("<tr><td>", etiqueta(v), "</td>",
    paste0("<td>", vapply(modelos, celda, character(1), v = v), "</td>", collapse = ""), "</tr>"),
    character(1))
  inf <- info_modelos[match(modelos, info_modelos$modelo), ]
  pie <- paste0(
    "<tr class='pie'><td>N (producto x formato)</td>", paste0("<td>", inf$N, "</td>", collapse = ""), "</tr>",
    "<tr class='pie'><td>Productos</td>", paste0("<td>", inf$productos, "</td>", collapse = ""), "</tr>",
    "<tr class='pie'><td>Vendedores (clusters)</td>", paste0("<td>", inf$vendedores, "</td>", collapse = ""), "</tr>",
    "<tr class='pie'><td>R2 ajustado</td>", paste0("<td>", sprintf("%.3f", inf$r2_ajustado), "</td>", collapse = ""), "</tr>")
  paste0("<h2>", titulo, "</h2><table><tr><th>Variable</th>",
         paste0("<th>", modelos, "</th>", collapse = ""), "</tr>",
         paste(filas, collapse = "\n"), pie, "</table>")
}
html <- paste0(
  "<!DOCTYPE html><html lang='es'><head><meta charset='utf-8'><title>Regresiones hedonicas</title>",
  "<style>body{font-family:Segoe UI,Arial,sans-serif;margin:24px;color:#222}",
  "table{border-collapse:collapse;font-size:12px;margin-bottom:32px}",
  "td,th{border-bottom:1px solid #ddd;padding:3px 8px;text-align:right;vertical-align:top}",
  "td:first-child,th:first-child{text-align:left}th{background:#f3f3f3;position:sticky;top:0}",
  "tr.pie td{background:#fafafa;font-weight:600}small{color:#666}</style></head><body>",
  "<h1>Regresiones hed&oacute;nicas del precio por kg (USD, tipo de cambio oficial Fed H.10)</h1>",
  "<p>Variable dependiente: log(precio por kg en USD). Celda: prima = exp(b)&minus;1 en %, ",
  "con estrellas (*** p&lt;0,01; ** p&lt;0,05; * p&lt;0,1); debajo b (EE agrupado por vendedor, HC1). ",
  "Muestra principal: productos en stock, formatos 100&ndash;1000 g. Base de las dummies: atributo no declarado; ",
  "mercado base: Suiza; tipo de vendedor base: tostador.</p>",
  tabla_html(c("M1_CH", "M1_MX", "M1_US"), "M1. Regresiones por pa&iacute;s"),
  tabla_html(c("M2_internacional", "M2_tc_robustez", "M2_todos", "M2_region", "M4_fe_vendedor"),
             "M2 internacional (EF de mercado) y robustez; M4 con EF de vendedor"),
  tabla_html("M3_interacciones", "M3. Interacciones mercado &times; atributos (base Suiza)"),
  tabla_html(c("M1_CH_todos", "M1_MX_todos", "M1_US_todos", "M1_CH_formato", "M1_MX_formato", "M1_US_formato"),
             "Robustez por pa&iacute;s: con agotados y con dummies de formato"),
  "</body></html>")
writeLines(enc2utf8(html), file.path(carpeta_reg, "tablas_regresion.html"), useBytes = TRUE)


# =============================================================================
# 11. GRÁFICOS
# =============================================================================

colores <- c(CH = "#257de0", MX = "#f47230", US = "#00b894")   # mismos colores en todos los graficos

# 11a. Primas por país (M1) para las variables comunes más relevantes
vars_graf <- c("varfam_geisha", "varfam_sl_kenia", "varfam_landrace_etiopia",
               "varfam_pacamara", "varfam_bourbon", "varfam_exoticas",
               "procgr_natural", "procgr_fermentacion_especial", "procgr_honey",
               "pais_ethiopia", "pais_kenya", "pais_panama", "pais_colombia",
               "pais_brazil", "pais_mexico", "altitud_c_km", "score_c",
               "d_lote_competicion", "d_microlote", "d_premio", "d_decaf",
               "d_organico", "blend", "log_peso")
g <- tabla_larga[tabla_larga$modelo %in% c("M1_CH", "M1_MX", "M1_US") &
                   tabla_larga$variable %in% vars_graf, ]
g$mercado <- sub("M1_", "", g$modelo)
g$variable <- factor(g$variable, levels = rev(vars_graf))
g <- g[order(g$variable), ]
png(file.path(carpeta_reg, "grafico_primas_por_pais.png"), width = 2000, height = 2400, res = 220)
par(mar = c(4.5, 14, 3, 1))
niv <- levels(droplevels(g$variable)); yb <- match(as.character(g$variable), niv)
off <- c(CH = 0.25, MX = 0, US = -0.25)
y <- yb + off[g$mercado]
lim <- range(c(g$ic95_inf_pct, g$ic95_sup_pct)); lim[2] <- min(lim[2], 400)
plot(pmin(g$prima_pct, 400), y, pch = 19, col = colores[g$mercado], yaxt = "n", ylab = "",
     xlim = lim, xlab = "Prima sobre el precio por kg (%)  -  IC 95 % (EE agrupados)",
     main = "M1: primas hedonicas por pais (en stock, 100-1000 g)")
segments(g$ic95_inf_pct, y, pmin(g$ic95_sup_pct, 400), y, col = colores[g$mercado], lwd = 2)
abline(v = 0, lty = 2, col = "grey50"); abline(h = seq_along(niv) + 0.5, col = "grey92")
axis(2, at = seq_along(niv), labels = etiqueta(niv), las = 1, cex.axis = 0.75)
legend("bottomright", legend = names(colores), col = colores, pch = 19, bty = "n")
invisible(dev.off())

# 11b. Primas implícitas de M3 por mercado
png(file.path(carpeta_reg, "grafico_primas_m3.png"), width = 2000, height = 1700, res = 220)
par(mar = c(4.5, 14, 3, 1))
pm <- primas_m3; pm$atributo <- factor(pm$atributo, levels = rev(atrib))
yb <- as.integer(pm$atributo); y <- yb + off[pm$mercado]
plot(pm$prima_pct, y, pch = 19, col = colores[pm$mercado], yaxt = "n", ylab = "",
     xlim = range(c(pm$ic95_inf_pct, pm$ic95_sup_pct)),
     xlab = "Prima (%)  -  IC 95 %", main = "M3: misma prima, tres mercados")
segments(pm$ic95_inf_pct, y, pm$ic95_sup_pct, y, col = colores[pm$mercado], lwd = 2)
abline(v = 0, lty = 2, col = "grey50"); abline(h = seq_along(atrib) + 0.5, col = "grey92")
axis(2, at = seq_along(atrib), labels = etiqueta(levels(pm$atributo)), las = 1, cex.axis = 0.8)
legend("bottomright", legend = names(colores), col = colores, pch = 19, bty = "n")
invisible(dev.off())

# 11c. Nivel de precios por mercado: M2 (con atributos) vs. diferencia bruta
bruto <- tapply(dint$log_precio, dint$market_country, mean)
nivel <- data.frame(
  mercado = c("MX", "US"),
  bruto_pct = (exp(bruto[c("MX", "US")] - bruto["CH"]) - 1) * 100,
  M2_pct = res$M2$tabla$prima_pct[match(c("mercado_MX", "mercado_US"), res$M2$tabla$variable)],
  M2_tc_rob_pct = res$M2_tc_robustez$tabla$prima_pct[match(c("mercado_MX", "mercado_US"),
                                                          res$M2_tc_robustez$tabla$variable)],
  M2_todos_pct = res$M2_todos$tabla$prima_pct[match(c("mercado_MX", "mercado_US"),
                                                    res$M2_todos$tabla$variable)])
mediana_usd <- tapply(dint$price_per_kg_usd_oficial, dint$market_country, median)
print(nivel, digits = 3); print(mediana_usd)
write.csv(nivel, file.path(carpeta_reg, "nivel_precios_mercado.csv"), row.names = FALSE)

cat("\nListo. Archivos en", carpeta_reg, ":\n"); print(list.files(carpeta_reg))



# =============================================================================
# 12. GRÁFICOS (ggplot2) -> carpeta graficos/
# =============================================================================
# Un gráfico de coeficientes y uno de ajuste por modelo, más comparativos.
# Eje X en escala logarítmica del factor de precio exp(b), etiquetado en %:
# así las primas extremas (Hawái, Jamaica) no aplastan al resto.
# Nota: los acentos se escriben con é etc. para que el script funcione
# igual en cualquier configuración regional de Windows.

if (!requireNamespace("ggplot2", quietly = TRUE))
  install.packages("ggplot2", repos = "https://cloud.r-project.org")
library(ggplot2)

carpeta_graf <- file.path(carpeta_reg, "graficos")
dir.create(carpeta_graf, showWarnings = FALSE)

col_pais <- c(CH = "#257de0", MX = "#f47230", US = "#00b894")
nom_pais <- c(CH = "Suiza", MX = "México", US = "EE. UU.")
GRIS_NS <- "#9c9c9c"; TXT1 <- "#191919"; TXT2 <- "#666666"
PIE <- paste0("Variable dependiente: log(USD/kg), tipo de cambio Fed H.10; ",
              "IC 95 % agrupados por vendedor")

tema <- theme_minimal(base_size = 10) +
  theme(plot.background = element_rect(fill = "white", colour = NA),
        panel.grid.major = element_line(colour = "#e6e6e6", linewidth = 0.3),
        panel.grid.minor = element_blank(),
        text = element_text(colour = TXT1), axis.text = element_text(colour = TXT1),
        plot.title = element_text(face = "bold", size = 12),
        plot.subtitle = element_text(colour = TXT2, size = 9),
        plot.caption = element_text(colour = TXT2, size = 7.5, hjust = 0),
        plot.caption.position = "plot", plot.title.position = "plot",
        strip.text.y = element_text(angle = 0, hjust = 0, face = "bold", colour = TXT1, size = 8.5),
        strip.background = element_rect(fill = "#f5f5f5", colour = NA),
        panel.spacing.y = unit(2, "pt"), legend.position = "bottom")

# --- Nombres legibles en español ---------------------------------------------
dic <- c(
  # mercado
  mercado_MX = "Mercado: México", mercado_US = "Mercado: EE. UU.",
  # variedad
  varfam_geisha = "Gesha", varfam_bourbon = "Bourbon", varfam_typica = "Typica",
  varfam_caturra_catuai = "Caturra / Catuaí", varfam_sl_kenia = "SL28 / SL34 (Kenia)",
  varfam_landrace_etiopia = "Landraces etíopes", varfam_pacamara = "Pacamara",
  varfam_hibridos_timor = "Híbridos de Timor", varfam_exoticas = "Exóticas (Sidra, Chiroso...)",
  varfam_otra = "Otra variedad",
  # proceso
  procgr_lavado = "Lavado", procgr_natural = "Natural", procgr_honey = "Honey",
  procgr_fermentacion_especial = "Fermentación especial", procgr_otros = "Otros (monzón, wet-hulled)",
  procgr_otra = "Otro proceso (poco frecuente)",
  # regiones
  region_africa = "Región: África y Yemen", region_sudamerica = "Región: Sudamérica",
  region_centroamerica_caribe = "Región: Centroamérica y Caribe",
  region_asia_pacifico = "Región: Asia-Pacífico", region_islas_premium = "Región: Hawái / Jamaica",
  region_latam_sin_especificar = "Región: Latinoamérica s/e", region_otra = "Región: otra",
  # calidad
  altitud_c_km = "Altitud (+1000 m)", tiene_altitud = "Declara altitud",
  score_c = "Puntaje (+1 punto)", tiene_score = "Declara puntaje", n_notas = "N.º de notas de cata",
  d_microlote = "Microlote / nanolote", d_lote_competicion = "Lote de competición",
  d_premio = "Premio / Cup of Excellence",
  # certificaciones
  d_organico = "Orgánico", d_fairtrade = "Fairtrade", d_direct_trade = "Direct trade",
  # producto
  blend = "Blend", blend_sin_info = "Blend: sin información", d_decaf = "Descafeinado",
  d_robusta = "Contiene robusta", d_on_sale = "En oferta",
  # uso / tueste
  uso_espresso = "Uso: espresso", uso_filtro = "Uso: filtro", uso_omni = "Uso: omni",
  tueste_light = "Tueste claro", tueste_medium_light = "Tueste medio-claro",
  tueste_medium = "Tueste medio", tueste_medium_dark = "Tueste medio-oscuro",
  tueste_dark = "Tueste oscuro",
  # formato / vendedor
  log_peso = "log(peso del paquete)", fmt_100_199 = "Formato 100-199 g",
  fmt_300_399 = "Formato 300-399 g", fmt_400_599 = "Formato 400-599 g",
  fmt_600_999 = "Formato 600-999 g", fmt_1000 = "Formato 1 kg",
  vend_cafeteria_tostador = "Cafetería-tostador", vend_tienda = "Tienda (no tuesta)",
  vend_cadena = "Cadena", vend_finca = "Finca-tostador", vend_cooperativa = "Cooperativa",
  vend_cafeteria = "Cafetería")
paises_es <- c(
  ethiopia = "Etiopía", kenya = "Kenia", colombia = "Colombia", brazil = "Brasil",
  panama = "Panamá", guatemala = "Guatemala", honduras = "Honduras", mexico = "México",
  peru = "Perú", costa_rica = "Costa Rica", ecuador = "Ecuador", el_salvador = "El Salvador",
  indonesia = "Indonesia", india = "India", burundi = "Burundi", rwanda = "Ruanda",
  nicaragua = "Nicaragua", tanzania = "Tanzania", uganda = "Uganda", bolivia = "Bolivia",
  papua_new_guinea = "Papúa Nueva Guinea", china = "China", vietnam = "Vietnam",
  yemen = "Yemen", united_states = "Hawái (EE. UU.)", jamaica = "Jamaica", cuba = "Cuba",
  dr_congo = "RD del Congo", nepal = "Nepal", timor_leste = "Timor Oriental", laos = "Laos",
  latin_america = "Latinoamérica s/e", central_america = "Centroamérica s/e",
  south_america = "Sudamérica s/e", africa = "África s/e", asia = "Asia s/e",
  thailand = "Tailandia", taiwan = "Taiwán", dominican_republic = "Rep. Dominicana",
  haiti = "Haití", malawi = "Malaui", zambia = "Zambia", myanmar = "Myanmar",
  otra = "Otros orígenes")

lab_es <- function(v) {
  base <- sub("^x(MX|US)_", "", v)
  out <- ifelse(base %in% names(dic), dic[base], NA_character_)
  es_pais <- grepl("^pais_", base) & is.na(out)
  k <- sub("^pais_", "", base[es_pais])
  out[es_pais] <- paste0("Origen: ", ifelse(k %in% names(paises_es), paises_es[k], gsub("_", " ", k)))
  out[is.na(out)] <- gsub("_", " ", base[is.na(out)])
  inter <- grepl("^x(MX|US)_", v)
  out[inter] <- paste0(ifelse(grepl("^xMX", v[inter]), "México", "EE. UU."), " × ", out[inter])
  unname(out)
}

bloque_de <- function(v) {
  b <- rep("Formato / vendedor", length(v))
  b[grepl("^(pais_|region_)", v)] <- "Origen"
  b[grepl("^varfam_", v)] <- "Variedad"
  b[grepl("^procgr_", v)] <- "Proceso"
  b[grepl("^(altitud_c_km|tiene_altitud|score_c|tiene_score|n_notas|d_microlote|d_lote_competicion|d_premio)$", v)] <- "Altitud / calidad"
  b[grepl("^(d_organico|d_fairtrade|d_direct_trade)$", v)] <- "Certificaciones"
  b[grepl("^(blend|blend_sin_info|d_decaf|d_robusta|d_on_sale)$", v)] <- "Producto"
  b[grepl("^(uso_|tueste_)", v)] <- "Tueste / uso"
  b[grepl("^mercado_", v)] <- "Mercado"
  b[grepl("^xMX_", v)] <- "Interacción México"
  b[grepl("^xUS_", v)] <- "Interacción EE. UU."
  factor(b, levels = c("Mercado", "Origen", "Variedad", "Proceso", "Altitud / calidad",
                       "Certificaciones", "Producto", "Tueste / uso", "Formato / vendedor",
                       "Interacción México", "Interacción EE. UU."))
}

# Eje X: factor exp(b) en escala log, etiquetas en %
cortes_x <- c(0.25, 0.5, 0.75, 1, 1.5, 2, 3, 5, 10)
escala_x <- function(lim, cortes = cortes_x) scale_x_log10(
  breaks = cortes[cortes >= lim[1] & cortes <= lim[2]], limits = lim, oob = scales::squish,
  labels = function(z) ifelse(z == 1, "0 %", sprintf("%+.0f %%", (z - 1) * 100)))

info_titulo <- c(
  M1_CH = "Suiza", M1_MX = "México", M1_US = "EE. UU.",
  M1_CH_todos = "Suiza, incluidos agotados", M1_MX_todos = "México, incluidos agotados",
  M1_US_todos = "EE. UU., incluidos agotados",
  M1_CH_formato = "Suiza, dummies de formato", M1_MX_formato = "México, dummies de formato",
  M1_US_formato = "EE. UU., dummies de formato",
  M2_internacional = "Internacional con efectos fijos de mercado",
  M2_tc_robustez = "Internacional, tipo de cambio Banxico FIX / BCE",
  M2_todos = "Internacional, incluidos agotados",
  M2_region = "Internacional, origen por regiones",
  M3_interacciones = "Internacional con interacciones mercado × atributo",
  M4_fe_vendedor = "Internacional con efectos fijos de vendedor")
color_modelo <- function(nm) {
  k <- sub("^M1_(CH|MX|US).*", "\\1", nm)
  if (k %in% names(col_pais)) col_pais[k] else TXT1
}
subtitulo <- function(nm) {
  i <- info_modelos[info_modelos$modelo == nm, ]
  sprintf("N = %s  ·  productos = %s  ·  vendedores = %d  ·  R² ajustado = %.3f",
          formatC(i$N, big.mark = ".", format = "d"), formatC(i$productos, big.mark = ".", format = "d"),
          i$vendedores, i$r2_ajustado)
}

LIM_X <- c(0.25, 10)   # -75 % a +900 %; lo que se sale se recorta y se anota
grafico_coef <- function(nm) {
  t <- tabla_larga[tabla_larga$modelo == nm & tabla_larga$variable != "(Intercept)", ]
  t$bloque <- bloque_de(t$variable)
  t$etiqueta <- lab_es(t$variable)
  t$f <- exp(t$b); t$f_inf <- exp(t$b - 1.96 * t$ee_cluster); t$f_sup <- exp(t$b + 1.96 * t$ee_cluster)
  t$sig <- t$p < 0.05
  # límites del eje adaptados a cada modelo (entre -75 % y +900 %)
  LIM_X <- c(max(0.25, min(t$f_inf) * 0.95), min(10, max(t$f_sup, 1.3) * 1.08))
  t <- t[order(t$bloque, t$f), ]
  t$etiqueta <- factor(paste(t$bloque, t$etiqueta, sep = "|"),
                       levels = paste(t$bloque, t$etiqueta, sep = "|"))
  t$fuera <- t$f > LIM_X[2] | t$f < LIM_X[1]
  t$recorte <- t$f_sup > LIM_X[2] | t$f_inf < LIM_X[1]
  col <- color_modelo(nm)
  g <- ggplot(t, aes(x = f, y = etiqueta)) +
    geom_vline(xintercept = 1, colour = TXT2, linewidth = 0.4, linetype = "dashed") +
    geom_errorbarh(aes(xmin = pmax(f_inf, LIM_X[1]), xmax = pmin(f_sup, LIM_X[2]), colour = sig),
                   height = 0, linewidth = 0.45) +
    geom_point(aes(x = pmin(pmax(f, LIM_X[1]), LIM_X[2]), colour = sig), size = 2.6) +
    scale_colour_manual(values = c(`TRUE` = unname(col), `FALSE` = GRIS_NS),
                        labels = c(`TRUE` = "p < 0,05", `FALSE` = "no significativo"),
                        name = NULL, breaks = c("TRUE", "FALSE")) +
    # con rangos amplios se quitan cortes intermedios para que no se solapen
    escala_x(LIM_X, cortes = if (LIM_X[2] / LIM_X[1] > 6) c(0.25, 0.5, 1, 2, 3, 5, 10) else cortes_x) +
    scale_y_discrete(labels = function(z) sub("^[^|]*\\|", "", z)) +
    facet_grid(bloque ~ ., scales = "free_y", space = "free_y") +
    labs(x = "Prima sobre el precio por kg (escala logarítmica)", y = NULL,
         title = info_titulo[nm], subtitle = subtitulo(nm), caption = PIE) + tema
  if (any(t$fuera))
    g <- g + geom_text(data = t[t$fuera, ], aes(x = LIM_X[2], label = sprintf("%+.0f %% →", (f - 1) * 100)),
                       hjust = 1.15, vjust = -0.6, size = 2.6, colour = TXT1)
  n <- nrow(t); nb <- length(unique(t$bloque))
  ggsave(file.path(carpeta_graf, paste0("coef_", nm, ".png")), g, width = 6.67,
         height = max(4.67, 1.5 + 0.17 * n + 0.08 * nb), dpi = 300, bg = "white")
}
for (nm in info_modelos$modelo) grafico_coef(nm)

# --- Ajuste: log observado vs. log predicho -----------------------------------
grafico_ajuste <- function(clave) {
  r <- res[[clave]]; nm <- r$info$modelo
  d <- data.frame(pred = fitted(r$modelo), obs = model.response(model.frame(r$modelo)),
                  mercado = r$datos$market_country)
  g <- ggplot(d, aes(pred, obs, colour = mercado)) +
    geom_point(alpha = 0.25, size = 0.9, stroke = 0) +
    geom_abline(slope = 1, intercept = 0, colour = TXT1, linewidth = 0.5) +
    scale_colour_manual(values = col_pais, labels = nom_pais, name = NULL) +
    guides(colour = guide_legend(override.aes = list(alpha = 1, size = 2.5))) +
    scale_x_continuous(limits = range(d$pred, d$obs)) +
    scale_y_continuous(limits = range(d$pred, d$obs)) +
    labs(x = "log(USD/kg) predicho", y = "log(USD/kg) observado",
         title = paste("Ajuste:", info_titulo[nm]), subtitle = subtitulo(nm), caption = PIE) + tema
  if (length(unique(d$mercado)) == 1) g <- g + theme(legend.position = "none")
  ggsave(file.path(carpeta_graf, paste0("ajuste_", nm, ".png")), g,
         width = 6, height = 6.4, dpi = 300, bg = "white")
}
for (k in c("M1_CH", "M1_MX", "M1_US", "M2", "M3", "M4", "M2_todos")) grafico_ajuste(k)

# --- Comparativo 1: primas por país (M3) --------------------------------------
pm <- primas_m3
pm$f <- exp(pm$b); pm$f_inf <- exp(pm$b - 1.96 * pm$ee); pm$f_sup <- exp(pm$b + 1.96 * pm$ee)
orden_attr <- pm$atributo[pm$mercado == "CH"][order(pm$f[pm$mercado == "CH"])]
pm$etiqueta <- factor(lab_es(pm$atributo), levels = lab_es(orden_attr))
pm$mercado <- factor(pm$mercado, levels = c("US", "MX", "CH"))
pm$p_txt <- ifelse(pm$mercado == "CH", sprintf("p igualdad = %.3f", pm$p_igualdad), NA)
g <- ggplot(pm, aes(x = f, y = etiqueta, colour = mercado)) +
  geom_vline(xintercept = 1, colour = TXT2, linewidth = 0.4, linetype = "dashed") +
  geom_errorbarh(aes(xmin = f_inf, xmax = f_sup), height = 0, linewidth = 0.45,
                 position = position_dodge(width = 0.65)) +
  geom_point(size = 2.6, position = position_dodge(width = 0.65)) +
  geom_text(aes(x = 4.6, label = p_txt), colour = TXT2, size = 2.5, hjust = 1, na.rm = TRUE,
            nudge_y = 0.36) +
  scale_colour_manual(values = col_pais, labels = nom_pais, name = NULL,
                      breaks = c("CH", "MX", "US")) +
  escala_x(c(0.7, 4.6), cortes = c(0.75, 1, 1.25, 1.5, 2, 3, 4)) +
  labs(x = "Prima sobre el precio por kg (escala logarítmica)", y = NULL,
       title = "La misma característica, tres mercados",
       subtitle = paste0("Primas implícitas del modelo con interacciones mercado × atributo\n",
                         subtitulo("M3_interacciones")),
       caption = paste0(PIE, ".\np igualdad: contraste de Wald conjunto de que las tres primas son iguales.")) + tema
ggsave(file.path(carpeta_graf, "comparativo_primas_por_pais.png"), g,
       width = 6.67, height = 6.2, dpi = 300, bg = "white")

# --- Comparativo 2: nivel de precios por mercado ------------------------------
r_bruto <- estimar(dint, c("mercado_MX", "mercado_US"), "M0_sin_controles")
niveles <- do.call(rbind, lapply(list(
  list(r_bruto$tabla, "Sin controles"),
  list(res$M2$tabla, "Con atributos (M2)"),
  list(res$M2_tc_robustez$tabla, "Con atributos, Banxico FIX / BCE"),
  list(res$M2_todos$tabla, "Con atributos, incluidos agotados")), function(z) {
    t <- z[[1]][z[[1]]$variable %in% c("mercado_MX", "mercado_US"), ]
    data.frame(mercado = sub("mercado_", "", t$variable), spec = z[[2]],
               v = t$prima_pct, inf = t$ic95_inf_pct, sup = t$ic95_sup_pct)
  }))
niveles$spec <- factor(niveles$spec, levels = rev(unique(niveles$spec)))
niveles$mercado_lab <- factor(nom_pais[niveles$mercado], levels = nom_pais[c("MX", "US")])
g <- ggplot(niveles, aes(y = spec, colour = mercado)) +
  geom_vline(xintercept = 0, colour = TXT2, linewidth = 0.4) +
  geom_segment(aes(x = 0, xend = v, yend = spec), linewidth = 2.2, alpha = 0.35) +
  geom_errorbarh(aes(xmin = inf, xmax = sup), height = 0.18, linewidth = 0.45) +
  geom_point(aes(x = v), size = 2.6) +
  geom_text(aes(x = ifelse(v < 0, inf, sup), label = sprintf("%+.1f %%", v),
                hjust = ifelse(v < 0, 1.2, -0.2)), size = 2.9, colour = TXT1) +
  scale_colour_manual(values = col_pais, guide = "none") +
  scale_x_continuous(labels = function(z) sprintf("%+.0f %%", z), limits = c(-62, 80),
                     breaks = seq(-60, 60, 20)) +
  facet_grid(mercado_lab ~ .) +
  labs(x = "Diferencia del precio por kg frente a Suiza", y = NULL,
       title = "Nivel de precios frente a Suiza",
       subtitle = "Efecto fijo de mercado; muestra en stock, 100-1000 g salvo indicación",
       caption = PIE) + tema
ggsave(file.path(carpeta_graf, "comparativo_nivel_precios.png"), g,
       width = 6.67, height = 4.67, dpi = 300, bg = "white")

# --- Comparativo 3: distribución del precio USD/kg ----------------------------
dist <- rbind(data.frame(muestra = "En stock, 100-1000 g (muestra principal)",
                         mercado = principal$market_country, p = principal$price_per_kg_usd_oficial),
              data.frame(muestra = "Todas las filas con precio/kg",
                         mercado = base$market_country, p = base$price_per_kg_usd_oficial))
dist$muestra <- factor(dist$muestra, levels = unique(dist$muestra))
med <- aggregate(p ~ mercado + muestra, dist, median)
g <- ggplot(dist, aes(p, colour = mercado, fill = mercado)) +
  geom_density(alpha = 0.12, linewidth = 0.6, adjust = 1.1) +
  geom_vline(data = med, aes(xintercept = p, colour = mercado), linetype = "dashed",
             linewidth = 0.45, show.legend = FALSE) +
  scale_x_log10(breaks = c(10, 20, 50, 100, 200, 500, 1000, 3000),
                labels = function(z) paste0(z, " $")) +
  scale_colour_manual(values = col_pais, labels = nom_pais, name = NULL) +
  scale_fill_manual(values = col_pais, labels = nom_pais, name = NULL) +
  facet_wrap(~ muestra, ncol = 1) +
  theme(strip.text = element_text(hjust = 0, face = "bold", colour = TXT1)) +
  labs(x = "Precio por kg en USD (escala logarítmica)", y = "Densidad",
       title = "Distribución del precio por kg",
       subtitle = sprintf("Medianas (línea discontinua), muestra principal: Suiza %.1f $, México %.1f $, EE. UU. %.1f $",
                          med$p[med$mercado == "CH"][1], med$p[med$mercado == "MX"][1],
                          med$p[med$mercado == "US"][1]),
       caption = "Tipo de cambio Fed H.10 (CHF y MXN, 4-12-2026).") + tema
ggsave(file.path(carpeta_graf, "comparativo_distribucion_precios.png"), g,
       width = 6.67, height = 5.2, dpi = 300, bg = "white")

# --- Página para verlos todos -------------------------------------------------
pngs <- sort(list.files(carpeta_graf, pattern = "\\.png$"))
orden_png <- c(grep("^comparativo", pngs, value = TRUE), grep("^coef_M1_(CH|MX|US)\\.png", pngs, value = TRUE),
               grep("^coef_M[234]", pngs, value = TRUE), grep("^ajuste", pngs, value = TRUE),
               grep("^coef_M1_.*_(todos|formato)", pngs, value = TRUE))
orden_png <- unique(c(orden_png, pngs))
html <- paste0("<!DOCTYPE html><html lang='es'><head><meta charset='utf-8'>",
  "<title>Gr&aacute;ficos de las regresiones hed&oacute;nicas</title><style>",
  "body{font-family:Segoe UI,Arial,sans-serif;color:#191919;margin:24px;max-width:1100px}",
  "figure{margin:0 0 40px}img{max-width:100%;border:1px solid #eee}",
  "figcaption{color:#666;font-size:13px}</style></head><body>",
  "<h1>Gr&aacute;ficos de las regresiones hed&oacute;nicas (CH, MX, US)</h1>",
  paste0("<figure><img src='", orden_png, "' loading='lazy'><figcaption>", orden_png,
         "</figcaption></figure>", collapse = "\n"), "</body></html>")
writeLines(html, file.path(carpeta_graf, "index.html"))

cat("\nGraficos generados:\n"); print(orden_png)
