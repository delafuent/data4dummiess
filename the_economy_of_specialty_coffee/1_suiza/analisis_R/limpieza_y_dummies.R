###############################################################################
#  BASE DE CAFÉS DE ESPECIALIDAD EN SUIZA
#  Limpieza de coffees.csv, creación de variables dicotómicas (dummies)
#  y preparación para regresiones del precio por kilo.
#
#  Cómo usarlo: ejecuta el script sección por sección (en RStudio, coloca el
#  cursor dentro de una sección y pulsa Ctrl+Alt+T, o selecciona las líneas y
#  pulsa Ctrl+Enter). Cada sección termina imprimiendo algo para que puedas
#  verificar el resultado antes de seguir.
#
#  Solo usa R base. Los paquetes "sandwich" y "lmtest" son opcionales
#  (errores estándar agrupados por vendedor en la sección 9).
###############################################################################


# =============================================================================
# 0. PARÁMETROS  (lo único que quizá tengas que cambiar)
# =============================================================================

# Carpeta raíz del proyecto
# Open the_economy_of_specialty_coffee.Rproj (or setwd() to that folder) so "." is the project root
ruta_base <- Sys.getenv("SCRAPING_CAFE", ".")

# Dónde está coffees.csv (base suiza final)
archivo_csv <- file.path(ruta_base, "1_suiza", "output", "coffees.csv")
archivo_zip <- file.path(ruta_base, "1_suiza", "entregable", "cafe_suiza_final.zip")

# Carpeta donde se guardará la base limpia
carpeta_salida <- file.path(ruta_base, "1_suiza", "analisis_R", "resultados")

# Umbral para categorías raras: una variedad / país / proceso necesita al menos
# este número de PRODUCTOS distintos (no filas) para tener su propia dummy.
# Las que no llegan se agrupan en la dummy "..._otra".
MIN_PRODUCTOS <- 5


# =============================================================================
# 1. LECTURA DE LOS DATOS
# =============================================================================

# Si el CSV no está descomprimido, lo sacamos del zip a una carpeta temporal
if (!file.exists(archivo_csv)) {
  message("No encuentro el CSV descomprimido; lo extraigo del zip...")
  dentro_zip <- grep("output/coffees\\.csv$", unzip(archivo_zip, list = TRUE)$Name,
                     value = TRUE)[1]
  unzip(archivo_zip, files = dentro_zip, exdir = tempdir())
  archivo_csv <- file.path(tempdir(), dentro_zip)
}

cafe <- read.csv(archivo_csv, encoding = "UTF-8", na.strings = c("", "NA"),
                 stringsAsFactors = FALSE, check.names = FALSE)

# Verificación: deberían ser 3945 filas y 84 columnas
dim(cafe)
names(cafe)


# =============================================================================
# 2. QUITAR COLUMNAS: *_raw, *_confidence y variables que aportan poco
# =============================================================================

# 2a. Todas las columnas de texto original (*_raw) y de confianza (*_confidence)
cols_raw_conf <- grep("(_raw|_confidence)$", names(cafe), value = TRUE)
cols_raw_conf

# 2b. Otras columnas que no sirven para la regresión:
#     - técnicas / de trazabilidad del scraping (url, ficheros, fecha única...)
#     - texto libre largo (raw_text, notas en idioma original, premios en frase)
#     - redundantes (price_original = price_chf, origin_iso3 = origin_country,
#       altitud min/max -> nos quedamos con la media, blend_countries ya está
#       contenido en origin_country)
#     - casi vacías (< 5 % de filas con dato: cooperativa, cosecha, finca,
#       importador, certificaciones raras, packaging, suscripción, etc.)
cols_poco_utiles <- c(
  "variant_id", "url", "date_scraped", "source_method", "raw_file", "raw_text",
  "price_original", "currency_original", "regular_price_chf",
  "subscription_price_chf", "origin_iso3", "blend_countries",
  "altitude_min_m", "altitude_max_m", "origin_region", "origin_farm_or_station",
  "producer_name", "cooperative", "harvest_year", "tasting_notes",
  "coe_or_award_detail", "decaf_method", "other_certifications", "importer",
  "roast_city", "roast_location_declared", "packaging_info", "grind_options",
  "language_of_page", "score_source"
)

cafe_limpio <- cafe[, setdiff(names(cafe), c(cols_raw_conf, cols_poco_utiles))]

# Verificación: columnas que quedan
ncol(cafe_limpio)
names(cafe_limpio)


# =============================================================================
# 3. FILTRAR: solo filas con precio por kilo
# =============================================================================

cafe_limpio <- cafe_limpio[!is.na(cafe_limpio$price_per_kg_chf), ]

# Verificación: deberían quedar 3709 filas (se pierden las que no tienen peso
# o no tienen precio en CHF)
nrow(cafe_limpio)
length(unique(cafe_limpio$product_id))   # número de cafés distintos
summary(cafe_limpio$price_per_kg_chf)

# Ojo con los extremos: hay precios por kilo muy altos (lotes de competición,
# latas pequeñas...). Mira los 15 más caros antes de decidir nada.
head(cafe_limpio[order(-cafe_limpio$price_per_kg_chf),
                 c("seller_name", "product_name", "weight_g", "price_chf",
                   "price_per_kg_chf")], 15)

# OPCIONAL: si quieres quitar extremos, descomenta una de estas líneas
# cafe_limpio <- cafe_limpio[cafe_limpio$price_per_kg_chf <= 300, ]
# cafe_limpio <- cafe_limpio[cafe_limpio$price_per_kg_chf <=
#                              quantile(cafe_limpio$price_per_kg_chf, 0.99), ]

# Variable dependiente en logaritmo: el precio por kilo es muy asimétrico, y con
# log los coeficientes se leen como "% de diferencia de precio" (aprox.)
cafe_limpio$log_price_kg <- log(cafe_limpio$price_per_kg_chf)
hist(cafe_limpio$log_price_kg, breaks = 50,
     main = "log(precio por kg)", xlab = "log CHF/kg")


# =============================================================================
# 4. FUNCIONES AUXILIARES
# =============================================================================

# Convierte un texto en un nombre de variable válido: "Geisha/Gesha" -> "geisha_gesha"
nombre_limpio <- function(x) {
  x <- iconv(x, from = "UTF-8", to = "ASCII//TRANSLIT")
  x <- tolower(x)
  x <- gsub("\\(.*?\\)", "", x)          # quita paréntesis: "(unspecified)"
  x <- gsub("[^a-z0-9]+", "_", x)
  gsub("^_+|_+$", "", x)
}

# Separa una variable con varios valores ("Caturra; Bourbon") en una lista
separar <- function(x) {
  lapply(strsplit(ifelse(is.na(x), "", x), ";", fixed = TRUE),
         function(v) unique(trimws(v[trimws(v) != ""])))
}

# Crea dummies a partir de una variable que puede tener VARIOS valores por fila.
#   - Cada categoría con >= min_prod productos distintos tiene su dummy
#     (1 si la categoría aparece en la fila, aunque haya otras también).
#   - Las categorías raras se juntan en  <prefijo>otra.
#   - <prefijo>sin_info = 1 si la variable está vacía.
#   - n_<prefijo> = número de categorías distintas en la fila.
#   - mapa (opcional): vector con nombres para agrupar antes, p. ej.
#     c("Red Bourbon" = "Bourbon", ...). Lo que no esté en el mapa -> "Otra".
# Devuelve la base con las nuevas columnas e imprime la tabla de frecuencias.
crear_dummies <- function(df, variable, prefijo, min_prod = MIN_PRODUCTOS,
                          mapa = NULL) {
  lista <- separar(df[[variable]])
  if (!is.null(mapa)) {
    lista <- lapply(lista, function(v) {
      if (length(v) == 0) return(v)
      g <- unname(mapa[v]); g[is.na(g)] <- "Otra"; unique(g)
    })
  }
  # productos distintos por categoría
  largo <- data.frame(id = rep(df$product_id, lengths(lista)),
                      cat = unlist(lista), stringsAsFactors = FALSE)
  n_prod <- sort(tapply(largo$id, largo$cat, function(z) length(unique(z))),
                 decreasing = TRUE)
  frecuentes <- names(n_prod)[n_prod >= min_prod & names(n_prod) != "Otra"]
  raras      <- setdiff(names(n_prod), frecuentes)

  for (k in frecuentes) {
    df[[paste0(prefijo, nombre_limpio(k))]] <-
      as.integer(vapply(lista, function(v) k %in% v, logical(1)))
  }
  if (length(raras) > 0) {   # solo si hay categorías raras que agrupar
    df[[paste0(prefijo, "otra")]] <-
      as.integer(vapply(lista, function(v) any(v %in% raras), logical(1)))
  }
  df[[paste0(prefijo, "sin_info")]] <- as.integer(lengths(lista) == 0)
  df[[paste0("n_", sub("_$", "", prefijo))]] <- lengths(lista)

  cat("\n====", variable, if (!is.null(mapa)) "(agrupada)", "====\n")
  cat("Con dummy propia:\n"); print(n_prod[frecuentes])
  cat("Agrupadas en '", prefijo, "otra': ",
      if (length(raras)) paste(raras, collapse = ", ") else "(ninguna)", "\n", sep = "")
  cat("Filas sin información:", sum(lengths(lista) == 0), "de", nrow(df), "\n")
  df
}


# =============================================================================
# 5. DUMMIES DE VARIEDAD
# =============================================================================
# Una fila puede tener varias variedades ("Caturra; Catuai; Bourbon"): cada
# variedad presente vale 1. En la regresión la categoría base es "sin
# variedad declarada" (var_sin_info), que NO se incluye como regresor.

# 5a. Variedades individuales (las raras van a var_otra)
cafe_limpio <- crear_dummies(cafe_limpio, "variety", "var_")

# 5b. Familias de variedades (menos dummies, más observaciones por grupo).
#     Revisa / ajusta la agrupación si lo ves necesario.
mapa_familias <- c(
  "Geisha/Gesha" = "Geisha",
  "Bourbon" = "Bourbon", "Red Bourbon" = "Bourbon", "Yellow Bourbon" = "Bourbon",
  "Pink Bourbon" = "Bourbon", "Bourbon Pointu/Laurina" = "Bourbon",
  "Typica" = "Typica", "Maragogype" = "Typica", "Java" = "Typica",
  "Kent" = "Typica", "Pache" = "Typica",
  "Caturra" = "Caturra_Catuai", "Catuai" = "Caturra_Catuai",
  "Pacas" = "Caturra_Catuai", "Villa Sarchi" = "Caturra_Catuai",
  "Mundo Novo" = "Caturra_Catuai", "Acaia" = "Caturra_Catuai",
  "Topazio" = "Caturra_Catuai",
  "SL28" = "SL_Kenia", "SL34" = "SL_Kenia", "SL14" = "SL_Kenia",
  "Heirloom (Ethiopian landraces)" = "Heirloom_Etiopia",
  "Wush Wush" = "Heirloom_Etiopia", "Konka" = "Heirloom_Etiopia",
  "Pacamara" = "Pacamara",
  # híbridos con Timor / resistentes a la roya
  "Catimor" = "Hibridos_Timor", "Sarchimor" = "Hibridos_Timor",
  "Castillo" = "Hibridos_Timor", "Colombia (variety)" = "Hibridos_Timor",
  "Ruiru 11" = "Hibridos_Timor", "Batian" = "Hibridos_Timor",
  "Parainema" = "Hibridos_Timor", "Marsellesa" = "Hibridos_Timor",
  "Lempira" = "Hibridos_Timor", "IHCAFE 90" = "Hibridos_Timor",
  "Tabi" = "Hibridos_Timor", "Obata" = "Hibridos_Timor",
  "Icatu" = "Hibridos_Timor", "Catucai" = "Hibridos_Timor",
  "Catigua" = "Hibridos_Timor", "Arara" = "Hibridos_Timor",
  "Centroamericano (H1)" = "Hibridos_Timor", "S795" = "Hibridos_Timor",
  # variedades "exóticas" de moda
  "Sidra" = "Exoticas", "Chiroso" = "Exoticas"
)
cafe_limpio <- crear_dummies(cafe_limpio, "variety", "varfam_",
                             min_prod = 1, mapa = mapa_familias)

# Verificación: variedades que no están en el mapa (acaban en varfam_otra)
setdiff(unique(unlist(separar(cafe_limpio$variety))), names(mapa_familias))

grep("^var_|^varfam_|^n_var", names(cafe_limpio), value = TRUE)


# =============================================================================
# 6. DUMMIES DE PROCESO / MÉTODO
# =============================================================================
# Valores: washed, natural, honey, anaerobic, carbonic maceration,
# experimental, monsooned, wet-hulled. Puede haber varios ("anaerobic; natural").

# 6a. Procesos individuales
cafe_limpio <- crear_dummies(cafe_limpio, "process", "proc_")

# 6b. Agrupado: lavado / natural / honey / fermentaciones experimentales / otros
mapa_proceso <- c(
  "washed" = "lavado", "natural" = "natural", "honey" = "honey",
  "anaerobic" = "fermentacion_especial",
  "carbonic maceration" = "fermentacion_especial",
  "experimental" = "fermentacion_especial",
  "monsooned" = "otros", "wet-hulled" = "otros"
)
cafe_limpio <- crear_dummies(cafe_limpio, "process", "procgr_",
                             min_prod = 1, mapa = mapa_proceso)

grep("^proc", names(cafe_limpio), value = TRUE)


# =============================================================================
# 7. DUMMIES DE PAÍS DE ORIGEN
# =============================================================================
# En los blends hay varios países ("Brazil; India"): cada país presente vale 1.
# Las macro-regiones sin país ("Africa (unspecified)") se tratan como una
# categoría más.

# 7a. Países individuales (los de < MIN_PRODUCTOS productos van a pais_otra)
cafe_limpio <- crear_dummies(cafe_limpio, "origin_country", "pais_")

# 7b. Región de origen (útil si los países tienen pocas observaciones)
mapa_region <- c(
  "Ethiopia" = "Africa", "Kenya" = "Africa", "Tanzania" = "Africa",
  "Uganda" = "Africa", "Rwanda" = "Africa", "Burundi" = "Africa",
  "Malawi" = "Africa", "Cameroon" = "Africa", "DR Congo" = "Africa",
  "Zambia" = "Africa", "Zimbabwe" = "Africa", "Africa (unspecified)" = "Africa",
  "Brazil" = "Sudamerica", "Colombia" = "Sudamerica", "Peru" = "Sudamerica",
  "Ecuador" = "Sudamerica", "Bolivia" = "Sudamerica",
  "South America (unspecified)" = "Sudamerica",
  "Guatemala" = "Centroamerica_Caribe", "Mexico" = "Centroamerica_Caribe",
  "Honduras" = "Centroamerica_Caribe", "Costa Rica" = "Centroamerica_Caribe",
  "El Salvador" = "Centroamerica_Caribe", "Nicaragua" = "Centroamerica_Caribe",
  "Panama" = "Centroamerica_Caribe",
  "Cuba" = "Centroamerica_Caribe", "Dominican Republic" = "Centroamerica_Caribe",
  "Haiti" = "Centroamerica_Caribe",
  "Central America (unspecified)" = "Centroamerica_Caribe",
  "India" = "Asia_Pacifico", "Indonesia" = "Asia_Pacifico",
  "Vietnam" = "Asia_Pacifico", "Papua New Guinea" = "Asia_Pacifico",
  "Laos" = "Asia_Pacifico", "Timor-Leste" = "Asia_Pacifico",
  "Nepal" = "Asia_Pacifico", "Thailand" = "Asia_Pacifico",
  "Yemen" = "Asia_Pacifico", "China" = "Asia_Pacifico",
  "Myanmar" = "Asia_Pacifico", "Asia (unspecified)" = "Asia_Pacifico",
  # Orígenes de lujo en islas (Kona/Ka'u de Hawái, Blue Mountain de Jamaica):
  # cuestan 200-300 CHF/kg y, si se mezclan con su región geográfica, la
  # inflan (Jamaica dentro de Centroamérica) o crean un "otra" aberrante (Hawái).
  "United States (Hawaii)" = "Islas_premium", "Jamaica" = "Islas_premium",
  # Blends que solo dicen "Latinoamérica": casi siempre de supermercado/baratos
  "Latin America (unspecified)" = "Latam_sin_especificar"
)
cafe_limpio <- crear_dummies(cafe_limpio, "origin_country", "region_",
                             min_prod = 1, mapa = mapa_region)

# Blend vs. origen único (NA = no se pudo determinar)
cafe_limpio$blend          <- as.integer(cafe_limpio$is_blend == "blend")
cafe_limpio$blend_sin_info <- as.integer(is.na(cafe_limpio$is_blend))
cafe_limpio$blend[is.na(cafe_limpio$blend)] <- 0L

grep("^pais_|^region_|^blend", names(cafe_limpio), value = TRUE)
table(blend = cafe_limpio$blend, sin_info = cafe_limpio$blend_sin_info)


# =============================================================================
# 8. PUNTUACIÓN DE CATACIÓN Y OTRAS VARIABLES DE CONTROL
# =============================================================================

# 8a. Cupping score: solo ~170 filas (~90 cafés) lo publican.
#     Dos formas de usarlo:
#       (i)  regresión solo con las filas que tienen score (muestra pequeña);
#       (ii) toda la muestra con "score_c" (score - 85, y 0 si falta) más la
#            dummy "tiene_score". Entonces:
#              coef(score_c)     = efecto de 1 punto más de score
#              coef(tiene_score) = prima de publicar un score de 85
summary(cafe_limpio$cupping_score)
cafe_limpio$tiene_score <- as.integer(!is.na(cafe_limpio$cupping_score))
cafe_limpio$score_c     <- ifelse(is.na(cafe_limpio$cupping_score), 0,
                                  cafe_limpio$cupping_score - 85)
table(cafe_limpio$tiene_score)

# 8b. Flags: según el codebook, NA = "no se menciona" -> lo pasamos a 0
for (v in c("decaf", "fairtrade", "rainforest_alliance", "direct_trade",
            "coe_or_award", "on_sale")) {
  # (R puede leer estas columnas como lógicas o como texto "True")
  cafe_limpio[[paste0("d_", v)]] <- as.integer(
    !is.na(cafe_limpio[[v]]) & toupper(as.character(cafe_limpio[[v]])) == "TRUE")
}
cafe_limpio$d_organico    <- as.integer(!is.na(cafe_limpio$organic))
cafe_limpio$d_robusta     <- as.integer(grepl("robusta", cafe_limpio$species))
cafe_limpio$d_lote_especial <- as.integer(!is.na(cafe_limpio$lot_type))  # micro/nano/competición
cafe_limpio$d_suscripcion <- as.integer(cafe_limpio$sale_type == "subscription only")

# 8c. Peso del paquete: los paquetes pequeños son más caros por kilo, hay que
#     controlarlo. Un mismo café aparece varias veces (250 g, 500 g, 1 kg...).
cafe_limpio$log_peso <- log(cafe_limpio$weight_g)
table(cut(cafe_limpio$weight_g, c(0, 200, 300, 600, 1100, Inf)))

# 8d. Variables con UN solo valor por fila: como factores (lm crea las dummies
#     automáticamente, dejando fuera la categoría base que fijamos con relevel).
#     NA se convierte en la categoría "sin_info".
como_factor <- function(x, base) {
  x <- ifelse(is.na(x), "sin_info", as.character(x))
  if (!base %in% x) base <- names(which.max(table(x)))  # por si la base no existe
  relevel(factor(x), ref = base)
}
cafe_limpio$uso      <- como_factor(cafe_limpio$intended_use, "sin_info")
cafe_limpio$tueste   <- como_factor(cafe_limpio$roast_level,  "sin_info")
cafe_limpio$tipo_vendedor <- como_factor(cafe_limpio$seller_type, "tostador")
cafe_limpio$canton   <- como_factor(cafe_limpio$roast_canton, "ZH")

# Si prefieres dummies explícitas también para estas, por ejemplo:
cafe_limpio$uso_espresso <- as.integer(cafe_limpio$uso == "espresso")
cafe_limpio$uso_filtro   <- as.integer(cafe_limpio$uso == "filter")
cafe_limpio$uso_omni     <- as.integer(cafe_limpio$uso == "omni")

# Altitud: disponible en ~25 % de filas -> misma técnica que el score
cafe_limpio$tiene_altitud <- as.integer(!is.na(cafe_limpio$altitude_mean_m))
cafe_limpio$altitud_c_km  <- ifelse(is.na(cafe_limpio$altitude_mean_m), 0,
                                    (cafe_limpio$altitude_mean_m - 1500) / 1000)

table(cafe_limpio$uso); table(cafe_limpio$tueste)
colSums(cafe_limpio[, grep("^d_", names(cafe_limpio))])


# =============================================================================
# 9. GUARDAR LA BASE LIMPIA
# =============================================================================

dir.create(carpeta_salida, showWarnings = FALSE, recursive = TRUE)

# .rds conserva los factores y su categoría base; el .csv es para Excel/Stata
saveRDS(cafe_limpio, file.path(carpeta_salida, "coffees_regresion.rds"))
write.csv(cafe_limpio, file.path(carpeta_salida, "coffees_regresion.csv"),
          row.names = FALSE, fileEncoding = "UTF-8")

dim(cafe_limpio)
list.files(carpeta_salida)

# Para retomar otro día sin repetir todo:
# cafe_limpio <- readRDS(file.path(carpeta_salida, "coffees_regresion.rds"))


# =============================================================================
# 10. REGRESIONES DE EJEMPLO  (log del precio por kilo)
# =============================================================================
# Nota importante sobre inferencia: hay varias filas por café (formatos) y
# muchos cafés por vendedor, así que las observaciones no son independientes.
# Usa errores estándar agrupados (cluster) por vendedor si tienes los paquetes
# "sandwich" y "lmtest":   install.packages(c("sandwich", "lmtest"))

resumen <- function(modelo) {
  if (requireNamespace("sandwich", quietly = TRUE) &&
      requireNamespace("lmtest", quietly = TRUE)) {
    print(lmtest::coeftest(modelo, vcov = sandwich::vcovCL(
      modelo, cluster = cafe_limpio$seller_id[as.integer(rownames(model.frame(modelo)))])))
  } else {
    message("(sin sandwich/lmtest: errores estándar NO agrupados)")
    print(summary(modelo)$coefficients)
  }
  cat("R2 ajustado:", round(summary(modelo)$adj.r.squared, 3),
      "  N =", nobs(modelo), "\n")
  invisible(modelo)
}

# Ayuda: construye la fórmula a partir de grupos de dummies (sin las *_sin_info,
# que son la categoría base)
dummies_de <- function(prefijo) {
  v <- grep(paste0("^", prefijo), names(cafe_limpio), value = TRUE)
  v[!grepl("sin_info$", v)]
}
controles <- c("log_peso", "uso", "tueste", "d_decaf", "d_organico",
               "d_robusta", "blend", "blend_sin_info")

# Para que los rownames coincidan con las filas (lo usa resumen())
rownames(cafe_limpio) <- NULL

# 10a. Variedades (familias) + controles
f1 <- reformulate(c(dummies_de("varfam_"), controles), response = "log_price_kg")
m1 <- lm(f1, data = cafe_limpio); resumen(m1)

# 10b. Procesos (agrupados) + controles
f2 <- reformulate(c(dummies_de("procgr_"), controles), response = "log_price_kg")
m2 <- lm(f2, data = cafe_limpio); resumen(m2)

# 10c. Países + controles  (base = sin país declarado)
f3 <- reformulate(c(dummies_de("pais_"), controles), response = "log_price_kg")
m3 <- lm(f3, data = cafe_limpio); resumen(m3)

# 10d. Score de catación: toda la muestra con la dummy tiene_score
f4 <- reformulate(c("score_c", "tiene_score", controles), response = "log_price_kg")
m4 <- lm(f4, data = cafe_limpio); resumen(m4)

# 10e. Score solo en la submuestra que lo publica
m4b <- lm(log_price_kg ~ cupping_score + log_peso,
          data = subset(cafe_limpio, tiene_score == 1)); resumen(m4b)

# 10f. Modelo conjunto: variedad + proceso + región + score + calidad + controles
f5 <- reformulate(c(dummies_de("varfam_"), dummies_de("procgr_"),
                    dummies_de("region_"), "score_c", "tiene_score",
                    "altitud_c_km", "tiene_altitud", "d_lote_especial",
                    "d_coe_or_award", "d_direct_trade", "d_fairtrade",
                    "tipo_vendedor", controles),
                  response = "log_price_kg")
m5 <- lm(f5, data = cafe_limpio); resumen(m5)

# Lectura de los coeficientes: con log(precio), un coeficiente b significa
# aproximadamente un (exp(b) - 1) * 100 % de diferencia de precio por kilo.
round((exp(coef(m5)[-1]) - 1) * 100, 1)   # [-1] quita la constante

# Ideas para seguir:
#  - Robustez con un solo formato por café (p. ej. solo paquetes de 200–350 g):
#      m5_250 <- lm(f5, data = subset(cafe_limpio, weight_g >= 200 & weight_g <= 350))
#  - Efectos fijos de vendedor (compara cafés dentro de la misma tienda):
#      m6 <- lm(update(f5, . ~ . + factor(seller_id)), data = cafe_limpio)


# =============================================================================
# 11. GRÁFICOS DE LA REGRESIÓN (modelo conjunto m5)
# =============================================================================
# 11a. Gráfico de coeficientes: efecto de cada variable en % sobre el precio
#      por kilo, con intervalo de confianza del 95 %. Si tienes sandwich, los
#      intervalos usan errores agrupados por vendedor (más anchos y honestos).

grafico_coeficientes <- function(modelo, archivo = NULL) {
  b <- coef(modelo)
  if (requireNamespace("sandwich", quietly = TRUE)) {
    filas <- as.integer(rownames(model.frame(modelo)))
    ee <- sqrt(diag(sandwich::vcovCL(modelo, cluster = cafe_limpio$seller_id[filas])))
  } else {
    ee <- sqrt(diag(vcov(modelo)))
  }
  # grupos de variables que queremos ver (en este orden)
  grupos <- list("Variedad" = "^varfam_", "Proceso" = "^procgr_",
                 "Región" = "^region_",
                 "Calidad" = "^(score_c|tiene_score|d_lote_especial|d_coe_or_award|altitud_c_km)$")
  tabla <- do.call(rbind, lapply(names(grupos), function(g) {
    v <- grep(grupos[[g]], names(b), value = TRUE)
    v <- v[!is.na(b[v])]
    if (!length(v)) return(NULL)
    d <- data.frame(grupo = g, var = v, b = b[v], ee = ee[v])
    d[order(d$b), ]
  }))
  # efecto en % = (exp(b) - 1) * 100
  tabla$ef  <- (exp(tabla$b) - 1) * 100
  tabla$inf <- (exp(tabla$b - 1.96 * tabla$ee) - 1) * 100
  tabla$sup <- (exp(tabla$b + 1.96 * tabla$ee) - 1) * 100
  # etiquetas legibles
  tabla$etiqueta <- gsub("^(varfam_|procgr_|region_|d_)", "", tabla$var)
  tabla$etiqueta <- gsub("_", " ", tabla$etiqueta)
  tabla$etiqueta[tabla$var == "score_c"] <- "score (+1 punto)"
  tabla$etiqueta[tabla$var == "altitud_c_km"] <- "altitud (+1000 m)"

  colores <- c("Variedad" = "#1b7837", "Proceso" = "#8c510a",
               "Región" = "#2166ac", "Calidad" = "#762a83")
  if (!is.null(archivo)) png(archivo, width = 1800, height = 2000, res = 200)
  n <- nrow(tabla); y <- rev(seq_len(n))
  par(mar = c(4.5, 13, 3, 1))
  plot(tabla$ef, y, xlim = range(c(tabla$inf, tabla$sup)), yaxt = "n",
       pch = 19, col = colores[tabla$grupo], ylab = "",
       xlab = "Efecto sobre el precio por kg (%)  ·  IC 95 %",
       main = "Qué explica el precio por kilo (modelo conjunto)")
  abline(v = 0, lty = 2, col = "grey50")
  segments(tabla$inf, y, tabla$sup, y, col = colores[tabla$grupo], lwd = 2)
  axis(2, at = y, labels = tabla$etiqueta, las = 1, cex.axis = 0.8)
  # líneas que separan los grupos
  cortes <- cumsum(table(factor(tabla$grupo, levels = unique(tabla$grupo))))
  abline(h = n - cortes[-length(cortes)] + 0.5, col = "grey85")
  legend("bottomright", legend = names(colores), col = colores, pch = 19,
         bty = "n", cex = 0.85)
  mtext("Base: café que no declara variedad / proceso / origen", side = 3,
        line = 0.2, cex = 0.75, col = "grey30")
  if (!is.null(archivo)) invisible(dev.off())
  invisible(tabla)
}

tabla_coef <- grafico_coeficientes(m5)                 # en la pantalla de RStudio
grafico_coeficientes(m5, file.path(carpeta_salida, "grafico_coeficientes.png"))
tabla_coef[, c("grupo", "etiqueta", "ef", "inf", "sup")]   # los números del gráfico

# 11b. Observado vs. predicho: cuanto más cerca de la diagonal, mejor ajusta
grafico_ajuste <- function(modelo, archivo = NULL) {
  if (!is.null(archivo)) png(archivo, width = 1600, height = 1500, res = 200)
  par(mar = c(4.5, 4.5, 3, 1))
  obs <- exp(model.response(model.frame(modelo)))
  pred <- exp(fitted(modelo))
  plot(pred, obs, log = "xy", pch = 16, col = rgb(0.13, 0.4, 0.67, 0.25),
       xlab = "Precio por kg predicho (CHF, escala log)",
       ylab = "Precio por kg observado (CHF, escala log)",
       main = sprintf("Observado vs. predicho  (R² ajustado = %.2f)",
                      summary(modelo)$adj.r.squared))
  abline(0, 1, col = "firebrick", lwd = 2)
  if (!is.null(archivo)) invisible(dev.off())
}
grafico_ajuste(m5)
grafico_ajuste(m5, file.path(carpeta_salida, "grafico_ajuste.png"))
