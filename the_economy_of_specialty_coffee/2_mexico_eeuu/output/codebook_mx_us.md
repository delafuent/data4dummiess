# Codebook MX / US — changes with respect to the Swiss codebook

The Swiss codebook (`data/codebook_ch.md`, copied unchanged from `cafe_suiza_final/output/codebook.md`) remains the
reference for all 84 original columns. This file documents **only what differs** for the Mexican and US data and for
the five columns appended at the end.

## Files

| file | content |
|---|---|
| `coffees_mexico.csv` | MX sellers, 89 columns (84 Swiss + 5 new), one row per product × sale format |
| `coffees_usa.csv` | US sellers, same 89 columns |
| `coffees_international.csv` | CH + MX + US stacked, same 89 columns; Swiss rows are the unchanged Swiss file + the 5 new columns |
| `sellers.csv` | all sellers (158 CH + MX + US): the 19 Swiss columns + `market_country` + `status` (MX/US collection outcome) |
| `scraping_log.csv` | one line per MX/US seller: site, platform, method, items downloaded, coffee products, rows, status, errors |
| `excluded_products.csv` | every downloaded MX/US item not kept, with the reason |
| `outliers_to_review.csv`, `rows_missing_weight.csv` | MX/US rows for manual review (nothing removed) |
| `qc_report.md` | coverage, missing values by variable and country, USD/kg distribution, failures, limits |
| `data/fx_rates.csv` | ECB reference rates used (units per 1 EUR) |
| `data/sellers_seed_mx.txt`, `data/sellers_seed_us.txt` | seller inventory (CSV format) with stable ids M001…, U001… |

## Identifiers

- `seller_id`: `M###` (Mexico) and `U###` (United States); Swiss rows keep their integer ids (1–158). Ids are stable:
  new sellers are only appended to the seed files, never re-numbered.
- `product_id` / `variant_id`: the shop's own ids (Shopify / WooCommerce) or the JSON-LD `sku` / page URL, as in CH.

## Columns with a different meaning or content for MX / US

| column | MX / US rule |
|---|---|
| `price_original`, `currency_original` | price as published, in the shop's currency (`MXN` or `USD`). Shopify: `products.json` base-currency price. WooCommerce: Store API price and `currency_code`. |
| `price_chf` | `price_original` × CHF per unit of local currency (ECB, cross via EUR, date = `fx_date`), 4 decimals. A conversion, not a Swiss price. |
| `price_per_kg_chf` | `price_chf / weight_g × 1000` |
| `regular_price_chf`, `subscription_price_chf` | converted with the same rate. The local value is `*_chf × price_original / price_chf`. |
| `roast_canton` | **state** of the roaster: US postal code (CA, NY, …) or Mexican state abbreviation (CDMX, VER, CHIS, OAX, JAL, QRO, YUC, …). `roast_city` = city. NA when not known from the directory / candidate list. |
| `weight_g` | ounces and pounds converted: 1 oz = 28.3495 g, 1 lb = 453.592 g (12 oz → 340 g, 2 lb → 907 g, 5 lb → 2268 g). Spanish units: `gr`, `grs`, `gramos`, `kilo`, `medio kilo` (500 g), `cuarto de kilo` (250 g), `libra`. Multipacks ("20 bolsas de 500 g", "12 piezas de 340 g") give the total net weight. Formats > 10 kg (bulk sacks) are not sale formats (same 10 kg cap as CH); products whose name states > 10 kg are excluded as `wholesale / bulk pack`. In US shops a bare number in a weight option ("Size: 2") is **not** interpreted (lb vs kg ambiguous) → NA. |
| `altitude_*` | `msnm`, `m.s.n.m.`, `masl`, `metros`; feet (`ft`, `feet`, `pies`) converted × 0.3048; thousands separators with comma ("1,800–2,000 masl") accepted. |
| `origin_country` | Mexican producing regions map to `Mexico` (Chiapas, Veracruz, Oaxaca, Puebla, Nayarit, Coatepec, Xalapa, Huatusco, Soconusco, Pluma Hidalgo, Sierra Mazateca, Cuetzalan, Xilitla, Tapachula, Zongolica, Costa Grande, Atoyac, Jaltenango, Tacaná, …). Seller-address phrases ("Ciudad de México", "CDMX", "envíos a todo México", "hecho en México", "New Mexico") are removed before origin detection. Spanish words that are not origins are no longer matched ("flores" = flowers ≠ Flores/Indonesia; "Salvador", "Guerrero", "Hidalgo" as person names; "flor de jamaica" = hibiscus). |
| `variety` | Spanish spellings (`borbón`, `borbón rosado/amarillo/rojo`, `típica`) and Mexican varieties added: Garnica, Oro Azteca, Mundo Maya, Pluma Hidalgo, Mejorado, Ombligón, Bourbon Ají, Papayo, Marago (the last group only from a labelled variety field or the product name, never from free text). |
| `process` | Spanish: lavado, natural, honey/miel (only with process context), anaeróbico, maceración carbónica, doble fermentación, fermentación extendida/láctica, levadura/inoculado → experimental, beneficio húmedo/seco, vía húmeda/seca. |
| `tasting_notes_list` | Spanish descriptors normalised to English (≈120 added: piloncillo/panela, cajeta/dulce de leche, toronja, durazno, chabacano, zarzamora, jamaica → hibiscus, …). English descriptors are kept as written (lower-case). |
| `roast_level` | Spanish: claro, medio, medio-claro, medio-oscuro, oscuro, tueste alto → dark. |
| `intended_use` | Spanish/US: expreso, cafetera italiana, filtrado, goteo, prensa francesa, drip, "ambos / todos los métodos / any brew" → omni. |
| `organic` | adds `USDA organic` (USDA, CCOF, Oregon Tilth, QAI, "certified organic") and `MX organic (Certimex / SAGARPA)`; `orgánico` → organic (unspecified). |
| `fairtrade` | adds "comercio justo", Fair Trade USA, SPP (Símbolo de Pequeños Productores). |
| `other_certifications` | adds Fair for Life, shade-grown (claim), women-produced (claim). |
| `direct_trade` | adds "comercio directo", "relación directa", "direct relationship", "sourced directly". |
| `decaf`, `decaf_method` | descafeinado / sin cafeína; Mountain Water also for "agua de montaña" / Descamex; sugarcane for "caña de azúcar" / "acetato de etilo". Decaf is now read from the name and the first 1 500 characters of the description only (US pages often link to the decaf in "you may also like"). |
| `coe_or_award` | adds "Taza de Excelencia", premio/premiado, ganador, campeonato, Good Food Award. |
| `sale_type`, subscriptions | Spanish/US: suscripción, subscribe, "cada N semanas", monthly, weekly. US Shopify "selling plan" subscription discounts are not in `products.json` → `subscription_price_chf` under-reported in the US. |
| `in_stock` | Shopify `available` / WooCommerce `is_in_stock` / JSON-LD availability, as in CH. Many US shops keep past lots published as sold-out products: they are kept (`in_stock = FALSE`). |
| `language_of_page` | `es` detection added. |
| exclusions | Spanish / US-English non-coffee terms added (taza, termo, cafetera, molino, playera, gorra, curso, cápsulas, bolsitas filtrantes, café verde, tarjeta de regalo, suscripción, caja/kit/regalo/colección, variety pack, flight, sampler, K-cups, merch, gear, …). "Sun-dried natural" coffees are no longer excluded by the word "dried" (now only "dried fruit/mango/banana/apple"). |

## New columns (85–89, appended after `sale_type`)

| # | column | definition |
|---|---|---|
| 85 | `market_country` | country of the seller's market: `CH`, `MX`, `US` |
| 86 | `price_per_kg_local` | `price_original / weight_g × 1000`, in `currency_original` (MXN, USD; CHF for Swiss rows = `price_per_kg_chf`) |
| 87 | `price_per_kg_usd` | `price_per_kg_local × fx_rate` |
| 88 | `fx_rate` | USD per 1 unit of `currency_original` (1 for USD), ECB reference rates crossed through EUR |
| 89 | `fx_date` | ECB business day of the rate: the scraping date or the last ECB business day before it (Swiss rows: 2026-12-06 → 2026-12-04; MX/US rows: 2026-12-13 → 2026-12-11) |

## Currency rules

- Shopify `products.json` prices are in the shop's **base** currency. `/cart.js` and rendered pages are localised by the
  visitor's IP (Shopify Markets); the crawler ran from Europe and several US shops answered `EUR`. Cart/page currency
  is therefore **not** used: the base currency is the home-market currency (USD for US shops, MXN for MX shops).
  Check made: Onyx `products.json` 26.25 = `product.js` 2625 cents USD, while the page showed EUR 24.95.
- Seller-level correction: **M027 Café Solo Dios** — the WooCommerce Store API reports `USD`, but the shop is
  Mexican, shows "$" prices without "USD" and its price level (~296 per kg) is the MXN level of comparable Mexican
  coffees; treated as MXN (`CURRENCY_OVERRIDE` in `03_extract.py`).

## Deduplication (04_finalize.py)

1. Identical rows (same seller, product id, weight, price, intended use) → one kept.
2. The same product published under several ids/URLs (collections, translated copies): same seller + normalised
   product name + weight + price + intended use → the id with in-stock rows first is kept; another id is dropped only
   if **all** its rows duplicate rows of the kept id. Logged as
   `duplicate listing (same seller, product, weight and price under another URL/id)`.
3. URLs are canonical (no query/fragment; Shopify `/collections/x/products/y` → `/products/y`).
   Different weights or prices of one product are legitimate formats and are never removed. Products sold by
   several sellers are kept (one row per seller).

## Seller selection (specialty_flag)

- `yes`: specialty roaster (directory of specialty roasters, or own roasting + origin-level product information).
- `partial` (MX only): roaster with a specialty line and a commercial line (e.g. Veracruz traditional roasters,
  regional chains); collected, to be filtered in analysis if needed.
- `no`: commercial / supermarket / industrial brand or duplicate business; kept in `sellers.csv`, **not** collected.
