# Codebook — Base de cafés de especialidad tostados vendidos en Suiza

Archivos: `coffees.csv` (tabla principal, UTF-8, una fila por producto × formato de venta), `sellers.csv`,
`scraping_log.csv`, `excluded_products.csv`, `quality_report.md` y los ficheros de revisión
(`outliers_to_review.csv`, `rows_missing_weight.csv`, `duplicates_across_sellers.csv`,
`qc_sample_30_round1/2/3.csv` — las tres muestras revisadas a mano —, `qc_manual_review.csv` — revisión producto a
producto y variable a variable —, `qc_error_rates.csv` y `qc_sample_30_unreviewed.csv`, una muestra nueva sin revisar).

## Convenciones generales

- **NA** = el dato no aparece en la página (o no se pudo leer). **FALSE** = la página dice explícitamente que no.
  Las variables de tipo *flag* (`decaf`, `fairtrade`, `rainforest_alliance`, `direct_trade`, `coe_or_award`) valen TRUE
  cuando se menciona, y NA cuando no se menciona. Para `on_sale` e `in_stock`, FALSE es un dato observado
  (la tienda publica el estado), no una imputación.
- Las listas van separadas por `; ` (p. ej. `Ethiopia; Brazil`).
- Columnas `*_raw`: texto original (sin traducir) del que sale la variable normalizada.
- Columnas `*_confidence` (= `extraction_confidence` por variable): **alta** = campo estructurado de la tienda o
  línea etiquetada («Herkunft: …», «Process: …») o el propio nombre del producto; **media** = encontrado por patrón en
  el texto libre de la ficha; **baja** = inferencia indirecta (p. ej. un único país mencionado en todo el texto, o el
  peso tomado del campo logístico `grams` de Shopify). Vacío (NA) cuando la variable es NA.
- `extraction_overall_confidence`: alta (API Shopify/WooCommerce/Squarespace), media (HTML con JSON-LD),
  baja (página de catálogo sin datos estructurados, parseo heurístico).
- Fechas en ISO (AAAA-MM-DD).

## coffees.csv

### Identificación
| variable | definición |
|---|---|
| product_id | ID del producto en la tienda (Shopify/Woo/Squarespace), SKU o URL si no hay ID. Común a todos los formatos del mismo café. |
| variant_id | ID de la variante representativa del formato (peso × uso). |
| seller_id | Clave hacia `sellers.csv` (orden de la lista de vendedores; estable). |
| seller_name, seller_type | Nombre y tipo del vendedor (tostador / tienda / cafetería-tostador). |
| product_name | Nombre del producto tal como aparece. |
| variant_title | Texto de la variante (peso, molienda, perfil…). |
| url | URL de la ficha. |
| date_scraped | Fecha de la descarga. |
| source_method | Shopify products.json · WooCommerce Store API · Squarespace ?format=json · HTML (JSON-LD) · HTML catalogue page (heuristic). |
| raw_file | Fichero bruto en `raw/<seller_id>/` del que procede la fila. |
| raw_text | Texto completo de la ficha (nombre + descripción, sin menús), truncado a 12 000 caracteres. |

### Precio (variable dependiente)
| variable | definición |
|---|---|
| price_chf | Precio mostrado del formato, en CHF (precio de venta actual, con descuento si lo hay). NA si la moneda no es CHF. |
| price_original, currency_original | Precio y moneda tal como los devuelve la tienda. |
| weight_g | Peso neto del paquete en gramos. Prioridad: texto de la variante (o el JSON de variantes incrustado en la página, p. ej. Röstpost) → nombre del producto → texto de la ficha (ignorando las frases de envío) → campo `grams` de Shopify (confianza baja, y solo si es un tamaño de paquete habitual: múltiplo de 50 g o 227/340/454/907 g; si no, NA porque suele ser el peso de envío). Conversión: kg×1000, lb×453.592, oz×28.35; «2 x 250 g» = 500. Solo se aceptan 40–10 000 g. |
| weight_raw, weight_g_confidence | Texto del que sale el peso y su confianza. |
| price_per_kg_chf | price_chf / weight_g × 1000, redondeado a 2 decimales. |
| on_sale | TRUE si la tienda muestra un precio anterior tachado (compare_at / regular > precio). |
| regular_price_chf | Precio sin descuento cuando on_sale = TRUE. |
| subscription_price_chf | Precio en suscripción/abono del mismo café y peso, si existe (no sustituye al precio normal). Fuentes: variante de suscripción del producto, precio de suscripción del JSON de la página, o un producto «… – Abo» del mismo vendedor cuyo nombre (sin «Abo») coincide con un café vendido suelto: ese producto no genera filas propias y su precio se asigna aquí. |
| sale_type | «one-off» (compra suelta) o «subscription only» (café identificado que solo se vende por suscripción; entonces subscription_price_chf = price_chf). Los abonos sin café identificado («Filter Subscription», «Überraschungs-Abo») se excluyen. |
| in_stock | Disponibilidad publicada (TRUE si alguna variante del formato está disponible). |

Reglas de formato: una fila por combinación **peso × uso declarado en la variante** (filtro/espresso). Las variantes
que solo difieren en la molienda se agrupan en una fila (se documentan en `grind_options`); si sus precios difieren se
toma el precio más frecuente. Las muestras de menos de 40 g y las variantes de suscripción no generan fila propia.

### Origen y producción
| variable | definición / valores |
|---|---|
| origin_country | País(es) de origen normalizado(s) en inglés (p. ej. Ethiopia, Colombia). Fuente: campo «Origen/Herkunft/Origine…», luego nombre, luego texto (solo si hay un único país, confianza baja). Regiones conocidas se asignan a su país (Sidamo→Ethiopia, Sumatra→Indonesia, Kona→USA…). En blends también se leen los países citados en las frases que describen la mezcla («Robusta aus Uganda und Arabica aus Brasilien»). Si la ficha solo da macro-regiones se registran como «Central America (unspecified)», «South America (unspecified)», «Latin America (unspecified)», «Africa (unspecified)», «Asia (unspecified)» (sin código ISO). |
| origin_iso3 | Código ISO-3166 alfa-3 paralelo. |
| origin_country_raw, origin_country_confidence | Texto original y confianza. |
| origin_region | Región/departamento declarado (línea etiquetada). |
| origin_farm_or_station | Finca, hacienda, estación de lavado o beneficio. |
| producer_name, cooperative | Productor/a y cooperativa declarados. |
| is_blend | «single origin» (un país), «blend» (palabra blend/Mischung/mélange/miscela, >1 origen, o porcentajes «80 % Arabica / 20 % Robusta»). NA si no se puede determinar. |
| blend_countries, n_origins | Orígenes del blend (países y macro-regiones) y su número. |
| species | arabica · robusta · liberica · excelsa (o combinación) según se mencione en nombre/ficha (variable añadida: útil para blends con robusta). «ohne Robusta / sans robusta» no cuenta como robusta. |
| variety | Lista normalizada: Bourbon, Red/Yellow/Pink Bourbon, Caturra, Catuai, Typica, Geisha/Gesha, SL28, SL34, Ruiru 11, Batian, Heirloom (Ethiopian landraces: 74110, 74112, Kurume, Wolisho…), Pacamara, Pacas, Pache, Konka, Wush Wush, Maragogype, Mundo Novo, Castillo, Colombia (variety), Catimor, Sarchimor, Sidra, Chiroso, Java, etc. Fuente: línea etiquetada (Varietät/cultivar…) → nombre → texto cercano a «variedad/cultivar» → en cafés de origen único, variedades inequívocas en el texto (confianza baja). Las especies (Robusta, Liberica) van en `species`, no aquí; «Mokka» en el nombre es un nombre comercial y no se toma como variedad. |
| variety_raw, variety_confidence | |
| process | washed · natural · honey · anaerobic · carbonic maceration · experimental (doble fermentación, thermal shock, levaduras, koji, infused, co-fermentado…) · wet-hulled · monsooned. Puede haber varios (p. ej. «anaerobic; natural»). En texto libre «honey/Honig» solo cuenta como proceso con contexto de proceso («honey process», «red honey», «Aufbereitung: Honey»), porque casi siempre es una nota de cata. |
| process_raw, process_confidence | |
| altitude_min_m, altitude_max_m, altitude_mean_m | Altitud en metros (rangos «1800–2100 masl», «m ü. M.», «msnm»; pies ×0.3048). Valores fuera de 300–3000 m se descartan. Un único valor → min = max = mean. |
| altitude_raw, altitude_confidence | |
| harvest_year, harvest_raw | Año/campaña (p. ej. 2024 o 2024/25). |
| lot_type | microlot · nanolot · competition lot (si se indica). |

### Calidad y sensorial
| variable | definición |
|---|---|
| cupping_score | Puntuación SCA/Q numérica (80–96). Rango → punto medio. |
| cupping_score_raw | Texto original. |
| score_source | Cup of Excellence · Q-grader · Best of Panama · importer · «SCA protocol (source unspecified)». |
| tasting_notes | Texto original de las notas. |
| tasting_notes_list | Notas normalizadas al inglés (diccionario DE/FR/IT→EN, p. ej. Haselnuss→hazelnut, fruits rouges→red fruits). Descriptores no reconocidos se conservan en minúsculas en la lengua original. |
| n_tasting_notes | Número de notas. |
| tasting_notes_confidence | alta (línea etiquetada: Noten, Aroma, Geschmack, Gaumen, Aromanoten, tasting notes…) / media («notes of…», «schmeckt nach…», «notes d’…» en el texto) / baja (la descripción entera es una lista corta de descriptores). Se descartan frases largas no reconocidas y los términos de acidez, cuerpo u origen. |
| coe_or_award, coe_or_award_detail | TRUE si se menciona Cup of Excellence, premio, campeonato, etc., y la frase. |
| roast_level | light · medium-light · medium · medium-dark · dark (escala normalizada). Equivalencias: hell/claire/légère/chiara, Cinnamon, New England → light; «mittel bis hell» → medium-light; mittel/mittlere/moyenne/media, City → medium; «mittel bis dunkel», Mitteldunkel, Full City, Vienna → medium-dark; dunkel/foncée/scura, Italian/French roast → dark. Escalas numéricas del tostador («Röstgrad: 3», «Torréfaction: 8») no se convierten: quedan NA con el valor en roast_level_raw. |
| roast_level_raw, roast_level_confidence | Escala/texto del tostador. |
| intended_use | filter · espresso · omni (variante, nombre o campo «Zubereitung/brew»). |
| intended_use_raw | |
| acidity_raw, body_raw, sweetness_raw | Escalas del tostador tal cual (p. ej. «3/5»). |
| decaf | TRUE si es descafeinado; NA si no se menciona. |
| decaf_method | Swiss Water · Mountain Water · sugarcane / ethyl acetate · CO2 · water process (unspecified) · methylene chloride. |

### Certificaciones y comercio
| variable | definición |
|---|---|
| organic | Bio Suisse · EU organic / CH-BIO · USDA organic · Demeter · Naturland · organic (unspecified). |
| fairtrade | TRUE si Fairtrade/Max Havelaar. |
| rainforest_alliance | TRUE si se menciona. |
| other_certifications | Bird Friendly, UTZ, 4C, B Corp, C.A.F.E. Practices, climate neutral (claim). |
| direct_trade | TRUE si el vendedor declara direct trade / Direkthandel / relationship coffee. |
| price_paid_to_producer_raw | Texto con precio FOB/farm-gate declarado (USD/CHF por kg o lb). |
| importer | Importador mencionado (Algrano, Nordic Approach, Falcon, Cafe Imports…). |

### Tostado y venta
| variable | definición |
|---|---|
| roast_city, roast_canton | Sede del tostador (de `sellers.csv`). |
| roast_location_declared | Lugar de tueste si la página lo declara explícitamente («geröstet in …»). |
| roaster_name | Tostador. Igual al vendedor salvo en tiendas, donde se usa la marca/vendor del producto. |
| grind_options | whole bean · ground · «whole bean; ground»; «(from text)» si solo se deduce del texto. |
| packaging_info | one-way valve · compostable · recyclable · tin · glass jar · refill / reusable · resealable. |
| language_of_page | de · fr · it · en (atributo lang de la página o detección por palabras frecuentes). |

## sellers.csv
| variable | definición |
|---|---|
| seller_id | Orden en el inventario (estable, nunca se reordena). |
| seller_name, type | tostador · tienda · cafetería-tostador. |
| city, canton | Sede (código cantonal de 2 letras). NA si no se encontró. |
| url, final_url | URL de partida y URL tras redirecciones. |
| eshop_platform | Shopify · WooCommerce · Wix · Squarespace · Jimdo · Magento · Odoo · Ecwid · … · other/unknown. |
| api | shopify_products_json · woo_store_api · none. |
| founded_year | Año de fundación si aparece en la página de inicio («seit 1936», «depuis 2017»…). |
| roasts_own | yes / no / unknown. |
| specialty_flag | yes · uncertain (tostador tradicional o de gran volumen con gama de especialidad dudosa) · no (industrial / supermercado, no se recolecta). |
| exclusion_reason | Motivo cuando specialty_flag = no. |
| how_found | Fuente (lista Kaffeemacher, guías, marketplace Röstpost, búsquedas DE/FR/IT/EN). |
| method, n_coffee_products, n_rows_in_coffees_csv, blocked | Resumen de la recolección. |

## scraping_log.csv
Una fila por sitio: método (API/HTML), fecha, n.º de ítems descargados, n.º de productos de café, n.º excluidos y
motivos, filas generadas, bloqueos (403/429), robots.txt y errores.

## Productos excluidos (excluded_products.csv)
Motivos: capsules · green coffee · drip bags · cold brew / RTD · gift box / mixed set · subscription without
identified coffee · voucher · instant / soluble · accessories / non-coffee · not coffee (other product) ·
duplicate listing (translation) · duplicate listing (catalogue tile of a product page) · subscription version
(price merged into subscription_price_chf).
La clasificación usa el nombre, la categoría de la tienda y el inicio de la descripción; los términos están en `scripts/vocab.py`:
- categoría claramente ajena al café (especias, chocolate, té, legumbres, frutos secos, limpieza…) sin palabra de café → excluido;
- en tiendas de alimentación generalistas (el café es < 40 % de su catálogo categorizado) se excluye todo artículo cuya
  categoría y nombre no mencionen café;
- descripción que empieza hablando de cápsulas (sin mención de grano/molido ni formatos ≥ 200 g) → capsules;
- lista de ingredientes que no empieza por café (popcorn, dulces…) → not coffee;
- el mismo producto publicado en dos idiomas (mismo precio, mismo origen, raíz de nombre común, distinto segmento /en/ /de/) → duplicado.

## Reglas de recolección
User-Agent identificable y genérico (`SwissSpecialtyCoffeePriceStudy/1.0 (academic research; non-commercial; polite crawler)`),
≥ 3 s entre peticiones al mismo sitio, robots.txt respetado, sin inicio de sesión ni muros de pago. Los sitios que
responden 403/429 se registran y no se reintentan.
