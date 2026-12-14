###############################################################################
#  DATA FOR DUMMIES - CAFÉ DE ESPECIALIDAD
#  Regresiones con CATEGORÍA REAL DE REFERENCIA + gráficos para Instagram
#
#  Qué cambia respecto a regresiones_hedonicas.R:
#   - Antes la base de cada grupo de dummies era "no declara" (p. ej. Gesha
#     frente a un café que no dice su variedad). Eso mezcla dos efectos: el de
#     la característica y el de INFORMAR.
#   - Ahora cada grupo tiene:
#       (1) una dummy "declara_X" = 1 si el café informa ese dato, y
#       (2) una categoría real de referencia que se omite (ver REF abajo).
#     Así "Gesha +X %" = más caro que un Caturra/Catuaí comparable, y
#     "declara_variedad" = cuánto más caro es un café que informa su variedad
#     (con la variedad de referencia) frente a uno que no la informa.
#   - Misma muestra que el análisis principal: en stock, 100-1000 g,
#     precio en USD/kg con el tipo de cambio oficial (Fed H.10), errores
#     estándar agrupados por vendedor.
#
#  Salida: 3_instagram/posts_4x5/ (1080x1350), 3_instagram/posts_1x1/
#  (1080x1080), y 3_instagram/coeficientes_referencia_real.csv
#
#  Paquetes: ggplot2, sandwich, lmtest (y ragg si está, para mejor texto).
#  Se ejecuta entero (Rscript graficos_instagram.R) o por bloques en RStudio.
###############################################################################


# =============================================================================
# 0. PARÁMETROS
# =============================================================================

ruta_base <- Sys.getenv("SCRAPING_CAFE", ".")
archivo_csv <- file.path(ruta_base, "2_mexico_eeuu", "output", "coffees_international.csv")
archivo_fx  <- file.path(ruta_base, "2_mexico_eeuu", "regresiones", "fx_oficial.csv")
carpeta_out <- file.path(ruta_base, "3_instagram")

# Categorías reales de referencia (se pueden cambiar aquí).
# Deben escribirse como en los mapas de abajo (variedad y proceso) o como en
# la base (país, en inglés; tueste y uso, en inglés).
REF <- list(variedad = "Caturra_Catuai",   # la variedad "estándar" más común
            proceso  = "lavado",            # el proceso estándar
            pais     = "Brazil",            # el origen más común
            tueste   = "medium",
            uso      = "omni")

MIN_PRODUCTOS <- 5
PESO_MIN <- 100
PESO_MAX <- 1000
NOMBRE_PAGINA <- "Data for Dummies"

suppressPackageStartupMessages({
  for (p in c("ggplot2", "sandwich", "lmtest")) {
    if (!requireNamespace(p, quietly = TRUE))
      install.packages(p, repos = "https://cloud.r-project.org")
  }
  library(ggplot2); library(sandwich); library(lmtest); library(grid)
})
dir.create(file.path(carpeta_out, "posts_4x5"), showWarnings = FALSE, recursive = TRUE)
dir.create(file.path(carpeta_out, "posts_1x1"), showWarnings = FALSE, recursive = TRUE)


# =============================================================================
# 1. DATOS (igual que regresiones_hedonicas.R, secciones 2-3)
# =============================================================================

fx <- read.csv(archivo_fx, stringsAsFactors = FALSE)
fx <- fx[fx$rol == "principal", ]
usd <- setNames(fx$usd_por_unidad, fx$mercado)

cafe <- read.csv(archivo_csv, encoding = "UTF-8", na.strings = c("", "NA"),
                 stringsAsFactors = FALSE, check.names = FALSE,
                 colClasses = c(seller_id = "character", product_id = "character",
                                variant_id = "character"))
cafe$prod_key <- paste(cafe$seller_id, cafe$product_id, sep = "|")
cafe$price_per_kg_usd_oficial <- cafe$price_per_kg_local * usd[cafe$market_country]

excluir <- data.frame(
  seller_id = c("U026", "U038", "U038", "U038", "U049",
                "M007", "M001", "M033", "M035", "M044"),
  patron = c("^Eugenioides", "^DARK MATTER$", "^EARTHSHINE$", "^Cross Church Blend$",
             "^Seasoning Beans", "^Bit.cora de Caf", "lts de Caf. Americano",
             "^Concentrado de Caf", "^Chiclosos de caf", "^Caf. con Az.car"),
  stringsAsFactors = FALSE)
cafe$excluir <- FALSE
for (i in seq_len(nrow(excluir))) {
  cafe$excluir[cafe$seller_id == excluir$seller_id[i] &
                 grepl(excluir$patron[i], cafe$product_name, perl = TRUE)] <- TRUE
}
base <- subset(cafe, !is.na(price_per_kg_usd_oficial) & !is.na(weight_g) &
                 price_per_kg_usd_oficial > 0 & !excluir &
                 sale_type != "subscription only")
base$en_stock <- !is.na(base$in_stock) & toupper(as.character(base$in_stock)) == "TRUE"
principal <- subset(base, en_stock & weight_g >= PESO_MIN & weight_g <= PESO_MAX)
table(principal$market_country)   # CH 3243, MX 780, US 4540


# =============================================================================
# 2. VARIABLES (mismas funciones que regresiones_hedonicas.R, sección 4)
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
crear_dummies <- function(df, variable, prefijo, min_prod = MIN_PRODUCTOS, mapa = NULL) {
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
  # NUEVO: dummy "declara" (1 si la fila tiene al menos un valor en esta variable)
  attr(df, paste0("declara_", prefijo)) <- as.integer(lengths(lista) > 0)
  df
}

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

es_true <- function(x) as.integer(!is.na(x) & toupper(as.character(x)) == "TRUE")
contar_notas <- function(x) {
  x <- ifelse(is.na(x), "", tolower(x))
  x <- gsub("\\b(y|and|und|et|&)\\b", ",", x, perl = TRUE)
  vapply(strsplit(x, "[,;/|.]"), function(v) sum(nchar(trimws(v)) > 1), integer(1))
}

preparar <- function(df) {
  df$log_precio <- log(df$price_per_kg_usd_oficial)
  df$log_peso <- log(df$weight_g)
  df$declara_altitud <- as.integer(!is.na(df$altitude_mean_m))
  df$altitud_c_km  <- ifelse(is.na(df$altitude_mean_m), 0, (df$altitude_mean_m - 1500) / 1000)
  df$declara_puntaje <- as.integer(!is.na(df$cupping_score))
  df$score_c       <- ifelse(is.na(df$cupping_score), 0, df$cupping_score - 85)
  df$n_notas       <- contar_notas(df$tasting_notes)
  # blend frente a origen único; declara_blend = el vendedor dice si es blend o no
  df$blend         <- as.integer(!is.na(df$is_blend) & df$is_blend == "blend")
  df$declara_blend <- as.integer(!is.na(df$is_blend))
  df$d_decaf       <- es_true(df$decaf)
  df$d_organico    <- as.integer(!is.na(df$organic))
  df$d_fairtrade   <- es_true(df$fairtrade)
  df$d_direct_trade <- es_true(df$direct_trade)
  df$d_microlote   <- as.integer(df$lot_type %in% c("microlot", "nanolot"))
  df$d_lote_competicion <- as.integer(df$lot_type %in% "competition lot")
  df$d_premio      <- es_true(df$coe_or_award)
  df$d_on_sale     <- es_true(df$on_sale)
  df$d_robusta     <- as.integer(grepl("robusta", df$species))
  # uso y tueste: dummy "declara" + categorías, omitiendo la de referencia
  usos <- c("espresso", "filter", "omni")
  df$declara_uso <- as.integer(df$intended_use %in% usos)
  for (u in setdiff(usos, REF$uso)) df[[paste0("uso_", u)]] <- as.integer(df$intended_use %in% u)
  tuestes <- c("light", "medium-light", "medium", "medium-dark", "dark")
  df$declara_tueste <- as.integer(df$roast_level %in% tuestes)
  for (t in setdiff(tuestes, REF$tueste))
    df[[paste0("tueste_", gsub("-", "_", t))]] <- as.integer(df$roast_level %in% t)
  tv <- c("cafeteria-tostador" = "vend_cafeteria_tostador", "tienda" = "vend_tienda",
          "cadena-tostador" = "vend_cadena", "finca-tostador" = "vend_finca",
          "cooperativa-tostador" = "vend_cooperativa", "cafeteria" = "vend_cafeteria")
  st <- iconv(df$seller_type, "UTF-8", "ASCII//TRANSLIT")
  for (k in names(tv)) df[[tv[k]]] <- as.integer(st %in% k)
  df$mercado_MX <- as.integer(df$market_country == "MX")
  df$mercado_US <- as.integer(df$market_country == "US")
  # variedad, proceso y país: dummies + "declara" - la de referencia
  grupos <- list(c("variety", "varfam_", "variedad"), c("process", "procgr_", "proceso"),
                 c("origin_country", "pais_", "pais"))
  for (g in grupos) {
    mapa <- switch(g[3], variedad = mapa_familias, proceso = mapa_proceso, pais = NULL)
    df <- crear_dummies(df, g[1], g[2], mapa = mapa)
    df[[paste0("declara_", g[3])]] <- attr(df, paste0("declara_", g[2]))
    ref_col <- paste0(g[2], nombre_limpio(REF[[g[3]]]))
    if (!ref_col %in% names(df)) {
      # p. ej. en México casi no hay café de Brasil: se usa la categoría más común
      cols <- setdiff(grep(paste0("^", g[2]), names(df), value = TRUE), paste0(g[2], "otra"))
      ref_col <- cols[which.max(colSums(df[, cols, drop = FALSE]))]
      message("Aviso: '", REF[[g[3]]], "' no tiene dummy en esta muestra; referencia = ", ref_col)
    }
    attr(df, paste0("ref_", g[3])) <- ref_col
    df[[ref_col]] <- NULL
  }
  df
}

regresores <- function(df) {
  g <- function(p) grep(p, names(df), value = TRUE)
  c("log_peso", "declara_variedad", g("^varfam_"), "declara_proceso", g("^procgr_"),
    "declara_pais", g("^pais_"), "declara_altitud", "altitud_c_km",
    "declara_puntaje", "score_c", "n_notas", "declara_blend", "blend",
    "d_decaf", "d_robusta", "d_organico", "d_fairtrade", "d_direct_trade",
    "d_microlote", "d_lote_competicion", "d_premio", "declara_uso", g("^uso_"),
    "declara_tueste", g("^tueste_"), "d_on_sale", g("^vend_"))
}

# Igual que en regresiones_hedonicas.R
estimar <- function(df, x, nombre, y = "log_precio") {
  x <- x[vapply(x, function(v) length(unique(df[[v]])) > 1, logical(1))]
  repeat {
    m <- lm(reformulate(x, response = y), data = df)
    al <- intersect(names(coef(m))[is.na(coef(m))], x)
    if (!length(al)) break
    x <- setdiff(x, al)
  }
  V <- vcovCL(m, cluster = df$seller_id, type = "HC1")
  ct <- coeftest(m, vcov. = V)
  tab <- data.frame(modelo = nombre, variable = rownames(ct), b = ct[, 1],
                    ee = ct[, 2], p = ct[, 4], row.names = NULL)
  tab$pct     <- (exp(tab$b) - 1) * 100
  tab$pct_inf <- (exp(tab$b - 1.96 * tab$ee) - 1) * 100
  tab$pct_sup <- (exp(tab$b + 1.96 * tab$ee) - 1) * 100
  tab$n_con   <- vapply(tab$variable, function(v)
    if (v %in% names(df)) length(unique(df$prod_key[df[[v]] == 1])) else NA_integer_, integer(1))
  cat("\n#####", nombre, " N =", nobs(m), " R2 aj. =", round(summary(m)$adj.r.squared, 3), "\n")
  list(modelo = m, tabla = tab, N = nobs(m), r2 = summary(m)$adj.r.squared,
       vendedores = length(unique(df$seller_id)), productos = length(unique(df$prod_key)))
}


# =============================================================================
# 3. MODELOS
# =============================================================================
# M2r: los tres mercados juntos con efecto fijo de mercado (base Suiza).
# M1r: un modelo por país.

dint <- preparar(principal)
res <- list(M2r = estimar(dint, c("mercado_MX", "mercado_US", regresores(dint)), "M2r_internacional"))
for (k in c("CH", "MX", "US")) {
  d <- preparar(principal[principal$market_country == k, ])
  res[[paste0("M1r_", k)]] <- estimar(d, regresores(d), paste0("M1r_", k))
}
coefs <- do.call(rbind, lapply(res, `[[`, "tabla"))
write.csv(coefs, file.path(carpeta_out, "coeficientes_referencia_real.csv"), row.names = FALSE)

T2 <- res$M2r$tabla
print(T2[grepl("^(declara_|varfam_|procgr_|mercado_)", T2$variable),
         c("variable", "pct", "pct_inf", "pct_sup", "p", "n_con")], digits = 3)

# Robustez para el post del "R2": efectos fijos de vendedor (compara cafés de
# la misma tienda)
m4r <- lm(reformulate(c("mercado_MX", "mercado_US", regresores(dint), "factor(seller_id)"),
                      response = "log_precio"), data = dint)
r2_vendedor <- summary(m4r)$adj.r.squared

# Precios típicos por país (USD/kg, muestra principal)
precios <- do.call(rbind, lapply(split(principal$price_per_kg_usd_oficial,
                                       principal$market_country), function(v)
  data.frame(p25 = quantile(v, .25), mediana = median(v), p75 = quantile(v, .75))))
precios$mercado <- rownames(precios)
precios


# =============================================================================
# 4. ESTILO DE LOS POSTS (en inglés, todo en minúsculas, paleta de la página)
# =============================================================================

hay_fuente <- function(f) requireNamespace("systemfonts", quietly = TRUE) &&
  f %in% systemfonts::system_fonts()$family
FUENTE <- if (hay_fuente("Inter")) "Inter" else "sans"
MONO   <- if (hay_fuente("JetBrains Mono")) "JetBrains Mono" else "mono"

# Paleta de "Data for Dummies" (Pantone):
#  Sun Glare 13-0663 · Exuberant Orange 17-1363 · Blue Violet 2725 C ·
#  Cloud Dancer 11-4201 · Darkest Hour 20-0199
PAL <- c(neon = "#DAFF04", naranja = "#FE572B", violeta = "#6A5AC7",
         crema = "#F3EFEC", negro = "#211F20")
COL <- list(fondo = PAL[["crema"]], texto = PAL[["negro"]], texto2 = "#5a5657",
            caja = "#FAF8F6", rejilla = "#DDD7D2", neon = PAL[["neon"]],
            caro = PAL[["naranja"]], barato = PAL[["violeta"]], nada = "#B3ADA8",
            CH = PAL[["violeta"]], MX = PAL[["naranja"]], US = PAL[["negro"]])
FORMATOS <- list("4x5" = c(w = 1080, h = 1350), "1x1" = c(w = 1080, h = 1080))
N_POSTS <- 12
FUENTE_DATOS <- paste0("data: 8,563 prices of 3,108 coffees from 195 online roasters ",
                       "(switzerland, mexico, usa), december 2026. in stock, 100-1000 g bags.")

pct_txt <- function(x) gsub("-", "−", ifelse(round(x) == 0, "0%", sprintf("%+.0f%%", x)))
usd_txt <- function(x) paste0("$", round(x))
fmt_n <- function(x) format(round(x), big.mark = ",")

tema_post <- function(base = 21) {
  theme_minimal(base_size = base, base_family = FUENTE) +
    theme(plot.background = element_rect(fill = COL$fondo, colour = NA),
          panel.background = element_rect(fill = COL$fondo, colour = NA),
          panel.grid.major.y = element_blank(), panel.grid.minor = element_blank(),
          panel.grid.major.x = element_line(colour = COL$rejilla, linewidth = 0.4),
          axis.text = element_text(colour = COL$texto), axis.title = element_blank(),
          axis.text.x = element_text(colour = COL$texto2, size = base * 0.8, family = MONO),
          legend.position = "none", plot.margin = margin(4, 20, 4, 4))
}

# Gráfico de efectos (%): punto = efecto, raya = intervalo del 95 %
grafico_efectos <- function(d, ref_txt = NULL, base = 21, xlim = NULL) {
  d$color <- ifelse(d$p >= 0.05, "nada", ifelse(d$pct > 0, "caro", "barato"))
  d$etiqueta <- factor(d$etiqueta, levels = d$etiqueta[order(d$pct)])
  if (is.null(xlim)) xlim <- range(c(d$pct_inf, d$pct_sup, 0))
  d$x_txt <- pmax(d$pct_sup, d$pct) + diff(xlim) * 0.03
  g <- ggplot(d, aes(y = etiqueta)) +
    geom_vline(xintercept = 0, colour = COL$texto, linewidth = 0.7, linetype = "22") +
    geom_segment(aes(x = pct_inf, xend = pct_sup, yend = etiqueta, colour = color),
                 linewidth = 2, lineend = "round", alpha = 0.4) +
    geom_point(aes(x = pct, colour = color), size = 5.5) +
    geom_text(aes(x = x_txt, label = pct_txt(pct)), hjust = 0, family = FUENTE,
              fontface = "bold", size = base / .pt * 0.95, colour = COL$texto) +
    scale_colour_manual(values = c(caro = COL$caro, barato = COL$barato, nada = COL$nada)) +
    scale_x_continuous(labels = pct_txt, expand = expansion(mult = c(0.03, 0.18))) +
    coord_cartesian(xlim = xlim, clip = "off") + tema_post(base)
  if (!is.null(ref_txt))
    g <- g + labs(x = ref_txt) +
      theme(axis.title.x = element_text(colour = COL$texto, family = MONO, size = base * 0.8,
                                        margin = margin(t = 10)))
  g
}

envolver_px <- function(x, size, maxw, face = "plain", familia = FUENTE) {
  ancho <- function(t) convertWidth(grobWidth(textGrob(t, gp = gpar(fontfamily = familia,
                         fontsize = size, fontface = face))), "points", valueOnly = TRUE)
  out <- character(0)
  for (par in strsplit(x, "\n", fixed = TRUE)[[1]]) {
    cur <- ""
    for (w in strsplit(par, " ", fixed = TRUE)[[1]]) {
      cand <- if (cur == "") w else paste(cur, w)
      if (cur != "" && ancho(cand) > maxw) { out <- c(out, cur); cur <- w } else cur <- cand
    }
    out <- c(out, cur)
  }
  out
}
ancho_txt <- function(t, size, face = "plain", familia = FUENTE)
  convertWidth(grobWidth(textGrob(t, gp = gpar(fontfamily = familia, fontsize = size,
                                               fontface = face))), "points", valueOnly = TRUE)

# Monta un post (diseño sobrio): título, subtítulo, gráfico, "how to read it", fuente.
# Todo el texto pasa por tolower(): sin mayúsculas.
post <- function(nombre, num, titulo, subtitulo, grafico, nota, leyenda = TRUE) {
  titulo <- tolower(titulo); subtitulo <- tolower(subtitulo); nota <- tolower(nota)
  for (f in names(FORMATOS)) {
    W <- FORMATOS[[f]]["w"]; H <- FORMATOS[[f]]["h"]
    s <- if (f == "1x1") 0.86 else 1
    M <- 64
    archivo <- file.path(carpeta_out, paste0("posts_", f), sprintf("%02d_%s_%s.png", num, nombre, f))
    if (requireNamespace("ragg", quietly = TRUE)) {
      ragg::agg_png(archivo, width = W, height = H, units = "px", res = 72, background = COL$fondo)
    } else png(archivo, width = W, height = H, units = "px", res = 72, bg = COL$fondo)
    grid.newpage()
    grid.rect(gp = gpar(fill = COL$fondo, col = NA))
    anchoT <- W - 2 * M
    sz <- list(tit = 46 * s, sub = 26 * s, not = 22 * s, fue = 15 * s)
    l_tit <- envolver_px(titulo, sz$tit, anchoT - 20, "bold")
    l_sub <- envolver_px(subtitulo, sz$sub, anchoT)
    l_not <- envolver_px(nota, sz$not, anchoT - 60)
    l_fue <- envolver_px(FUENTE_DATOS, sz$fue, anchoT, familia = MONO)
    h_kick <- 30 * s
    h_tit  <- length(l_tit) * sz$tit * 1.12 + 14 * s
    h_sub  <- length(l_sub) * sz$sub * 1.25 + 26 * s
    h_ley  <- if (leyenda) 44 * s else 0
    h_not  <- length(l_not) * sz$not * 1.3 + sz$not * 1.5 + 74 * s
    h_fue  <- length(l_fue) * sz$fue * 1.3 + 30 * s
    h_graf <- H - 30 - h_kick - h_tit - h_sub - h_ley - h_not - h_fue - 10
    lay <- grid.layout(9, 3, widths = unit(c(M, anchoT, M), "points"),
                       heights = unit(c(30, h_kick, h_tit, h_sub, h_ley, h_graf, h_not, h_fue, 10), "points"))
    pushViewport(viewport(layout = lay))
    celda <- function(r) viewport(layout.pos.row = r, layout.pos.col = 2)
    # título
    pushViewport(celda(3))
    grid.text(paste(l_tit, collapse = "\n"), x = 0, y = unit(1, "npc") - unit(6 * s, "points"),
              just = c("left", "top"),
              gp = gpar(fontfamily = FUENTE, fontface = "bold", fontsize = sz$tit,
                        lineheight = 1.12, col = COL$texto))
    popViewport()
    pushViewport(celda(4))
    grid.text(paste(l_sub, collapse = "\n"), x = 0, y = unit(1, "npc") - unit(8 * s, "points"),
              just = c("left", "top"),
              gp = gpar(fontfamily = FUENTE, fontsize = sz$sub, lineheight = 1.25, col = COL$texto2))
    popViewport()
    if (leyenda) {
      pushViewport(celda(5))
      txt <- c("pricier", "cheaper", "no clear difference")
      cols <- c(COL$caro, COL$barato, COL$nada)
      x <- 0
      for (i in 1:3) {
        grid.points(x = unit(x + 9 * s, "points"), y = unit(0.5, "npc"), pch = 16,
                    size = unit(18 * s, "points"), gp = gpar(col = cols[i]))
        grid.text(txt[i], x = unit(x + 26 * s, "points"), y = 0.5, just = "left",
                  gp = gpar(fontfamily = MONO, fontsize = 19 * s, col = COL$texto))
        x <- x + 26 * s + ancho_txt(txt[i], 19 * s, familia = MONO) + 34 * s
      }
      popViewport()
    }
    pushViewport(celda(6))
    if (inherits(grafico, "ggplot")) {
      print(grafico + theme(axis.text.y = element_text(size = 21 * s, colour = COL$texto)),
            newpage = FALSE)
    } else grafico(s)
    popViewport()
    # caja "how to read it": recuadro liso
    pushViewport(celda(7))
    grid.rect(x = 0.5, y = unit(1, "npc") - unit(20 * s, "points"), just = c("centre", "top"),
              width = 1, height = unit(1, "npc") - unit(28 * s, "points"),
              gp = gpar(fill = COL$caja, col = NA))
    grid.text("how to read it", x = unit(28, "points"), y = unit(1, "npc") - unit(44 * s, "points"),
              just = c("left", "top"),
              gp = gpar(fontfamily = FUENTE, fontface = "bold", fontsize = sz$not, col = COL$texto))
    grid.text(paste(l_not, collapse = "\n"), x = unit(28, "points"),
              y = unit(1, "npc") - unit(44 * s + sz$not * 1.5, "points"), just = c("left", "top"),
              gp = gpar(fontfamily = FUENTE, fontsize = sz$not, lineheight = 1.3, col = COL$texto))
    popViewport()
    pushViewport(celda(8))
    grid.text(paste(l_fue, collapse = "\n"), x = 0, y = 0.5, just = c("left", "centre"),
              gp = gpar(fontfamily = MONO, fontsize = sz$fue, lineheight = 1.3, col = COL$texto2))
    popViewport(2)
    invisible(dev.off())
  }
  cat("post", num, nombre, "\n")
}

# Etiquetas (en inglés)
ETQ <- c(varfam_geisha = "gesha", varfam_exoticas = "exotics (sidra, chiroso...)",
         varfam_pacamara = "pacamara", varfam_sl_kenia = "sl28 / sl34 (kenya)",
         varfam_bourbon = "bourbon", varfam_typica = "typica",
         varfam_landrace_etiopia = "ethiopian heirloom",
         varfam_hibridos_timor = "hybrids (castillo, catimor...)",
         procgr_fermentacion_especial = "special fermentation (anaerobic...)",
         procgr_honey = "honey", procgr_natural = "natural", procgr_otros = "other (monsooned...)",
         declara_variedad = "lists the variety", declara_proceso = "lists the process",
         declara_pais = "lists the origin country", declara_altitud = "lists the altitude",
         declara_puntaje = "shows a cupping score", declara_tueste = "lists the roast level",
         declara_uso = "says espresso or filter",
         blend = "it's a blend", d_robusta = "contains robusta",
         d_fairtrade = "fairtrade label", d_decaf = "decaf", d_organico = "organic",
         d_direct_trade = "\"direct trade\"", d_microlote = "microlot",
         d_premio = "won an award", d_lote_competicion = "competition lot",
         altitud_c_km = "+1000 m altitude", score_c = "+1 cupping point",
         pais_ecuador = "ecuador", pais_panama = "panama", pais_kenya = "kenya",
         pais_uganda = "uganda", pais_rwanda = "rwanda", pais_indonesia = "indonesia",
         pais_mexico = "mexico", pais_peru = "peru", pais_guatemala = "guatemala",
         pais_honduras = "honduras", pais_colombia = "colombia", pais_ethiopia = "ethiopia",
         pais_tanzania = "tanzania", pais_costa_rica = "costa rica", pais_india = "india",
         pais_el_salvador = "el salvador", pais_nicaragua = "nicaragua")
sel <- function(tab, vars) {
  d <- tab[match(vars, tab$variable), ]
  d$etiqueta <- unname(ETQ[d$variable]); d
}
NOMBRE_PAIS <- c(CH = "switzerland", MX = "mexico", US = "usa")


# =============================================================================
# 5. LOS POSTS
# =============================================================================

T2 <- res$M2r$tabla
val <- function(v, tab = T2) tab$pct[tab$variable == v]

# --- 1. cover -----------------------------------------------------------------
portada <- function(s) {
  cifras <- data.frame(n = c(fmt_n(res$M2r$N), fmt_n(res$M2r$productos),
                             fmt_n(res$M2r$vendedores), "3"),
                       t = c("prices per kilo", "different coffees", "roasters", "countries"),
                       c = c(COL$caro, COL$barato, COL$texto, COL$caro))
  pos <- list(c(0, 0.95), c(0.52, 0.95), c(0, 0.52), c(0.52, 0.52))
  for (i in 1:4) {
    grid.text(cifras$n[i], x = pos[[i]][1], y = pos[[i]][2], just = c("left", "top"),
              gp = gpar(fontfamily = FUENTE, fontface = "bold", fontsize = 96 * s, col = cifras$c[i]))
    grid.text(cifras$t[i], x = pos[[i]][1], y = unit(pos[[i]][2], "npc") - unit(112 * s, "points"),
              just = c("left", "top"), gp = gpar(fontfamily = MONO, fontsize = 24 * s, col = COL$texto))
  }
  grid.text("switzerland \u00b7 mexico \u00b7 usa", x = 0, y = 0.08, just = c("left", "centre"),
            gp = gpar(fontfamily = FUENTE, fontface = "bold", fontsize = 28 * s, col = COL$texto))
}
post("portada", 1, "what makes specialty coffee expensive?",
     "we scraped the prices of thousands of coffees sold online. here's what pushes the price per kilo up (and what doesn't).",
     portada, leyenda = FALSE,
     nota = paste("every chart compares coffees that are identical in everything else (bag size,",
                  "origin, process, roast...), so the effect you see is only the one of the thing",
                  "the chart is about."))

# --- 2. typical price per country ---------------------------------------------
pr <- precios
pr$nombre <- factor(NOMBRE_PAIS[pr$mercado], levels = c("mexico", "switzerland", "usa"))
g2 <- ggplot(pr, aes(y = nombre)) +
  geom_segment(aes(x = p25, xend = p75, yend = nombre, colour = mercado),
               linewidth = 8, lineend = "round", alpha = 0.3) +
  geom_point(aes(x = mediana, colour = mercado), size = 10) +
  geom_text(aes(x = mediana, label = usd_txt(mediana)), vjust = -1.4,
            family = FUENTE, fontface = "bold", size = 28 / .pt, colour = COL$texto) +
  scale_colour_manual(values = c(CH = COL$CH, MX = COL$MX, US = COL$US)) +
  scale_x_continuous(labels = usd_txt, limits = c(0, NA), expand = expansion(mult = c(0, 0.08))) +
  tema_post(21) + theme(axis.text.y = element_text(face = "bold"))
post("precio_tipico", 2, "how much is a kilo of specialty coffee?",
     sprintf("typical price (median): %s in mexico, %s in switzerland and %s in the us, per kilo.",
             usd_txt(pr$mediana[pr$mercado == "MX"]), usd_txt(pr$mediana[pr$mercado == "CH"]),
             usd_txt(pr$mediana[pr$mercado == "US"])),
     g2, leyenda = FALSE,
     nota = paste("the dot is the coffee \"in the middle\": half cost less, half cost more.",
                  "the bar covers the middle 50% of coffees. everything in us dollars per kilo",
                  "of roasted beans, at the official exchange rate."))

# --- 3. same coffee, another country ------------------------------------------
mx <- T2[T2$variable == "mercado_MX", ]; us <- T2[T2$variable == "mercado_US", ]
niv <- data.frame(nombre = c("switzerland", "mexico", "usa"), mercado = c("CH", "MX", "US"),
                  v = c(100, 100 + mx$pct, 100 + us$pct),
                  inf = c(NA, 100 + mx$pct_inf, 100 + us$pct_inf),
                  sup = c(NA, 100 + mx$pct_sup, 100 + us$pct_sup))
niv$nombre <- factor(niv$nombre, levels = rev(niv$nombre))
g3 <- ggplot(niv, aes(y = nombre)) +
  geom_col(aes(x = v, fill = mercado), width = 0.6) +
  geom_errorbarh(aes(xmin = inf, xmax = sup), height = 0.18, linewidth = 1, colour = COL$texto,
                 na.rm = TRUE) +
  geom_text(aes(x = 4, label = usd_txt(v)), hjust = 0, family = FUENTE,
            fontface = "bold", size = 34 / .pt, colour = COL$fondo) +
  scale_fill_manual(values = c(CH = COL$CH, MX = COL$MX, US = COL$US)) +
  scale_x_continuous(labels = usd_txt, expand = expansion(mult = c(0, 0.05))) +
  tema_post(21) + theme(axis.text.y = element_text(face = "bold"))
post("mismo_cafe_otro_pais", 3, "same coffee, different country",
     sprintf("a coffee that costs $100 a kilo in switzerland would cost about %s in mexico and %s in the us.",
             usd_txt(100 + mx$pct), usd_txt(100 + us$pct)),
     g3, leyenda = FALSE,
     nota = paste("we compare coffees with the same features (variety, origin, process, bag",
                  "size...). so the gap isn't because one country sells fancier coffee: it's the",
                  "country itself. the thin black line is the margin of error."))

# --- 4. does giving info raise the price? -------------------------------------
d4 <- sel(T2, c("declara_variedad", "declara_pais", "declara_proceso", "declara_puntaje",
                "declara_uso", "declara_altitud", "declara_tueste"))
post("contar_mas_cuesta_mas", 4, "does telling more about your coffee raise the price?",
     sprintf("yep: listing the variety (%s), the origin (%s) or the process (%s) goes with pricier coffee. listing the roast level, the opposite.",
             pct_txt(d4$pct[1]), pct_txt(d4$pct[2]), pct_txt(d4$pct[3])),
     grafico_efectos(d4),
     nota = paste("each dot compares coffees that do give that info with coffees that don't,",
                  "identical in everything else. the line is the margin of error: if it touches",
                  "the 0 line, there's no clear difference. giving info is also a sign of a more",
                  "carefully made coffee."))

# --- 5. variety -----------------------------------------------------------------
d5 <- sel(T2, c("varfam_geisha", "varfam_exoticas", "varfam_pacamara", "varfam_sl_kenia",
                "varfam_bourbon", "varfam_typica", "varfam_landrace_etiopia", "varfam_hibridos_timor"))
post("variedad", 5, "gesha is the queen of varieties",
     sprintf("a gesha costs %.0f%% more per kilo than a similar caturra or catuaí. the other varieties barely move the price.",
             val("varfam_geisha")),
     grafico_efectos(d5, ref_txt = "0% = same price as a caturra / catuaí"),
     nota = paste("each dot shows how much pricier (or cheaper) a coffee of that variety is vs",
                  "a caturra/catuaí with the same origin, process, bag size and roast. the line",
                  "is the margin of error: if it touches 0, no clear difference."))

# --- 6. process -------------------------------------------------------------------
d6 <- sel(T2, c("procgr_fermentacion_especial", "procgr_honey", "procgr_natural", "procgr_otros"))
post("proceso", 6, "funky fermentations get paid",
     sprintf("a coffee with a special fermentation costs %.0f%% more than a washed one. natural and honey barely change the price.",
             val("procgr_fermentacion_especial")),
     grafico_efectos(d6, ref_txt = "0% = same price as a washed coffee"),
     nota = paste("the process is what happens to the coffee fruit after harvest. we compare with",
                  "washed, the classic one, in coffees identical in everything else. if the line",
                  "touches 0, no clear difference."))

# --- 7. origin ------------------------------------------------------------------
paises <- c("pais_ecuador", "pais_panama", "pais_kenya", "pais_indonesia", "pais_mexico",
            "pais_peru", "pais_guatemala", "pais_honduras", "pais_colombia", "pais_ethiopia",
            "pais_el_salvador", "pais_costa_rica", "pais_india", "pais_tanzania")
d7 <- sel(T2, paises)
post("origen", 7, "does the origin country matter?",
     "mostly not that much. ecuador, panama and kenya do get paid more than a coffee from brazil.",
     grafico_efectos(d7, ref_txt = "0% = same price as a coffee from brazil"),
     nota = sprintf(paste("each dot compares with a brazilian coffee identical in everything else.",
                          "off the chart, two island luxuries: jamaica blue mountain (%s) and",
                          "hawaiian kona (%s), with only a few coffees each. if the line touches 0,",
                          "no clear difference."), pct_txt(val("pais_jamaica")),
                    pct_txt(val("pais_united_states"))))

# --- 8. bag size ------------------------------------------------------------------
b_peso <- T2$b[T2$variable == "log_peso"]
pk <- data.frame(g = seq(100, 1000, by = 5)); pk$rel <- 100 * (pk$g / 250)^b_peso
pts <- data.frame(g = c(100, 250, 500, 1000)); pts$rel <- 100 * (pts$g / 250)^b_peso
g8 <- ggplot(pk, aes(g, rel)) +
  geom_hline(yintercept = 100, colour = COL$rejilla, linewidth = 0.8) +
  geom_line(colour = COL$caro, linewidth = 2.4) +
  geom_point(data = pts, size = 7, colour = COL$texto) +
  geom_text(data = pts, aes(label = usd_txt(rel)), vjust = -1.2, family = FUENTE,
            fontface = "bold", size = 24 / .pt, colour = COL$texto) +
  scale_x_continuous(breaks = c(100, 250, 500, 750, 1000), labels = function(x) paste(x, "g")) +
  scale_y_continuous(labels = usd_txt, expand = expansion(mult = c(0.05, 0.22))) +
  tema_post(21) + theme(panel.grid.major.y = element_line(colour = COL$rejilla, linewidth = 0.4),
                        panel.grid.major.x = element_blank(),
                        axis.text.y = element_text(family = MONO, colour = COL$texto2))
post("tamano_paquete", 8, "bigger bag, cheaper kilo",
     sprintf("every time the bag doubles in size, the kilo gets %.0f%% cheaper.", 100 * (1 - 2^b_peso)),
     g8, leyenda = FALSE,
     nota = paste("price per kilo of the same coffee by bag size, if the kilo costs $100 in a",
                  "250 g bag. with 1 kg bags you pay quite a bit less per kilo than with small bags."))

# --- 9. what pushes it up / down --------------------------------------------------
d9 <- sel(T2, c("altitud_c_km", "d_microlote", "d_premio", "d_lote_competicion", "score_c",
                "d_organico", "d_direct_trade", "d_decaf", "d_fairtrade", "blend", "d_robusta"))
post("otras_etiquetas", 9, "what pushes it up, what pulls it down",
     "altitude pushes the price up. blends, robusta and the fairtrade label pull it down.",
     grafico_efectos(d9),
     nota = paste("each dot is how much the price per kilo changes when a coffee has that",
                  "feature, vs an identical one that doesn't. altitude: per extra 1000 m. score:",
                  "per extra cupping point. if the line touches 0, no clear difference."))

# --- 10. premiums by country --------------------------------------------------------
vars10 <- c("varfam_geisha", "procgr_fermentacion_especial", "procgr_honey", "procgr_natural", "blend")
d10 <- do.call(rbind, lapply(c("CH", "MX", "US"), function(k) {
  t <- res[[paste0("M1r_", k)]]$tabla; d <- sel(t, vars10); d$mercado <- k; d }))
d10$etiqueta <- factor(c(varfam_geisha = "gesha", procgr_fermentacion_especial = "special\nfermentation",
                         procgr_honey = "honey", procgr_natural = "natural", blend = "blend")[d10$variable],
                       levels = c("gesha", "special\nfermentation", "honey", "natural", "blend"))
d10$nombre <- factor(NOMBRE_PAIS[d10$mercado], levels = c("usa", "mexico", "switzerland"))
d10$alfa <- ifelse(d10$p < 0.05, 1, 0.3)
g10 <- ggplot(d10, aes(x = pct, y = nombre, colour = mercado)) +
  geom_vline(xintercept = 0, colour = COL$texto, linewidth = 0.7, linetype = "22") +
  geom_segment(aes(x = pct_inf, xend = pct_sup, yend = nombre, alpha = alfa * 0.4),
               linewidth = 1.8, lineend = "round") +
  geom_point(aes(alpha = alfa), size = 5) +
  geom_text(aes(label = pct_txt(pct), x = pmax(pct, pct_sup) + 3, alpha = alfa), hjust = 0,
            family = FUENTE, fontface = "bold", size = 18 / .pt, colour = COL$texto) +
  facet_grid(etiqueta ~ ., switch = "y", scales = "free_y", space = "free_y") +
  scale_alpha_identity() +
  scale_colour_manual(values = c(CH = COL$CH, MX = COL$MX, US = COL$US)) +
  scale_x_continuous(labels = pct_txt, expand = expansion(mult = c(0.03, 0.15))) +
  coord_cartesian(clip = "off") +
  tema_post(21) + theme(strip.placement = "outside",
                        strip.text.y.left = element_text(angle = 0, hjust = 1, face = "bold",
                                                         size = 21, colour = COL$texto),
                        panel.spacing.y = unit(12, "points"))
post("primas_por_pais", 10, "is it priced the same everywhere?",
     "gesha gets a big premium in all three countries. fermentations and honey pay off more in mexico.",
     g10, leyenda = FALSE,
     nota = paste("each dot is how much pricier a coffee with that feature is within that country",
                  "(gesha vs caturra, processes vs washed, blend vs single origin). faded dots =",
                  "no clear difference."))

# --- 11. how much does the model explain? -------------------------------------------
r2a <- res$M2r$r2; r2b <- r2_vendedor
d11 <- data.frame(q = factor(c("the coffee's\nfeatures", "+ knowing\nthe shop"),
                             levels = c("+ knowing\nthe shop", "the coffee's\nfeatures")),
                  v = 100 * c(r2a, r2b))
g11 <- ggplot(d11, aes(y = q)) +
  geom_col(aes(x = 100), fill = COL$rejilla, width = 0.55) +
  geom_col(aes(x = v), fill = COL$barato, width = 0.55) +
  geom_text(aes(x = v - 3, label = paste0(round(v), "%")), hjust = 1, family = FUENTE,
            fontface = "bold", size = 40 / .pt, colour = COL$fondo) +
  scale_x_continuous(limits = c(0, 100), labels = function(x) paste0(x, "%"),
                     expand = expansion(mult = c(0, 0.02))) +
  tema_post(21) + theme(axis.text.y = element_text(face = "bold", lineheight = 0.95))
post("cuanto_explica", 11, "can you guess a coffee's price?",
     sprintf("its features explain %.0f%% of the price differences. if you also know which shop sells it, %.0f%%.",
             100 * r2a, 100 * r2b),
     g11, leyenda = FALSE,
     nota = paste("this is the r² of the regression: the share of price differences between",
                  "coffees that the model explains. the rest is stuff we don't measure: the brand,",
                  "the bag design, the roaster's hype, the specific harvest..."))

# --- 12. how we did it ----------------------------------------------------------------
metodo <- function(s) {
  pasos <- c("we collected prices from the online shops of 195 roasters in switzerland, mexico and the us.",
             "we converted everything to us dollars per kilo, using the federal reserve's official exchange rate.",
             "for every coffee we noted variety, origin, process, altitude, roast, bag size...",
             "a regression compares coffees that are identical except for one thing. we use the log of the price so results come out in %.",
             "we always compare with a \"normal\" coffee (caturra, washed, from brazil) and separately measure the effect of giving each piece of info or not.")
  alto <- convertHeight(unit(1, "npc"), "points", valueOnly = TRUE)
  ancho <- convertWidth(unit(1, "npc"), "points", valueOnly = TRUE)
  y <- alto - 8 * s
  cols <- c(COL$caro, COL$barato, COL$texto, COL$caro, COL$barato)
  for (i in seq_along(pasos)) {
    l <- envolver_px(pasos[i], 25 * s, ancho - 76 * s)
    grid.circle(x = unit(22 * s, "points"), y = unit(y - 20 * s, "points"), r = unit(22 * s, "points"),
                gp = gpar(fill = cols[i], col = NA))
    grid.text(i, x = unit(22 * s, "points"), y = unit(y - 20 * s, "points"),
              gp = gpar(fontfamily = MONO, fontface = "bold", fontsize = 24 * s, col = COL$fondo))
    grid.text(paste(l, collapse = "\n"), x = unit(64 * s, "points"), y = unit(y - 4 * s, "points"),
              just = c("left", "top"),
              gp = gpar(fontfamily = FUENTE, fontsize = 25 * s, lineheight = 1.22, col = COL$texto))
    y <- y - max(length(l) * 25 * s * 1.22, 44 * s) - 26 * s
  }
}
post("como_lo_calculamos", 12, "how we did it",
     "five steps, zero formulas.", metodo, leyenda = FALSE,
     nota = sprintf(paste("a result in %% (e.g. \"gesha %s\") means: everything else equal, that",
                          "coffee costs %.0f%% more per kilo. the margin of error accounts for",
                          "coffees from the same shop being alike. data from december 2026."),
                    pct_txt(val("varfam_geisha")), val("varfam_geisha")))

list.files(file.path(carpeta_out, "posts_4x5"))
