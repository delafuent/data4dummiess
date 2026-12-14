# Quality report — Swiss specialty coffee price database

Generated 2026-12-06.

## Coverage

- Sellers in inventory: **158** (121 specialty, 34 uncertain, 3 excluded as non-specialty)
- Sellers with at least one coffee row: **90**
- Coffee products: **1398**; rows (product × format): **3945**
- Items downloaded and excluded as non-coffee or out of scope: **8101** (see excluded_products.csv)

Sellers by e-shop platform (all inventory):

| platform                            |   n |
|:------------------------------------|----:|
| WooCommerce                         |  37 |
| no website / not reachable          |  35 |
| Shopify                             |  32 |
| other/unknown                       |  21 |
| Wix                                 |   8 |
| WordPress (no WooCommerce detected) |   7 |
| Squarespace                         |   6 |
| Jimdo                               |   4 |
| Odoo                                |   2 |
| Ecwid                               |   2 |
| Magento                             |   2 |
| Strato                              |   1 |
| custom (Next.js)                    |   1 |

Sellers with coffee rows, by collection method:

| method                                            |   n |
|:--------------------------------------------------|----:|
| API (WooCommerce Store API)                       |  32 |
| API (Shopify products.json)                       |  30 |
| sitemap+HTML                                      |  20 |
| link-crawl+HTML                                   |   3 |
| API (Shopify products.json, separate shop domain) |   3 |
| sitemap+HTML (separate shop domain)               |   1 |
| API (WooCommerce Store API, separate shop domain) |   1 |

Sellers by canton (inventory):

|    |   BE |   ZH |   SG |   unknown |   AG |   VD |   BS |   TI |   LU |   BL |   GR |   GE |   FR |   GL |   NE |   SZ |   SO |   AR |   JU |   NW |   OW |   SH |   TG |   VS |   ZG |
|:---|-----:|-----:|-----:|----------:|-----:|-----:|-----:|-----:|-----:|-----:|-----:|-----:|-----:|-----:|-----:|-----:|-----:|-----:|-----:|-----:|-----:|-----:|-----:|-----:|-----:|
| n  |   36 |   28 |   15 |        11 |    8 |    8 |    7 |    7 |    6 |    5 |    5 |    4 |    2 |    2 |    2 |    2 |    2 |    1 |    1 |    1 |    1 |    1 |    1 |    1 |    1 |

Excluded items by reason:

| reason                                                          |    n |
|:----------------------------------------------------------------|-----:|
| not coffee (other product)                                      | 5070 |
| accessories / non-coffee                                        | 2268 |
| capsules                                                        |  332 |
| duplicate listing (translation)                                 |  134 |
| gift box / mixed set                                            |  110 |
| duplicate listing (catalogue tile of a product page)            |   88 |
| subscription without identified coffee                          |   45 |
| cold brew / RTD                                                 |   22 |
| green coffee                                                    |   11 |
| instant / soluble                                               |    8 |
| subscription version (price merged into subscription_price_chf) |    7 |
| drip bags                                                       |    4 |
| accessories / non-coffee (implausible price per kg)             |    2 |

## Price per kg (CHF)

|                  |   count |   mean |   std |   min |   5% |   25% |   50% |   75% |   95% |   max |
|:-----------------|--------:|-------:|------:|------:|-----:|------:|------:|------:|------:|------:|
| price_per_kg_chf |    3709 |     55 |  51.7 |    15 |   24 |    30 |  44.4 |  62.3 | 104.1 | 749.9 |

Distribution (price_per_kg_chf, values >300 grouped in the last bin):

| bin | n |
|---|---|
| 0–20 | 19 █ |
| 20–30 | 873 ████████████████████████████████████████████████████████████ |
| 30–40 | 669 █████████████████████████████████████████████ |
| 40–50 | 626 ███████████████████████████████████████████ |
| 50–60 | 505 ██████████████████████████████████ |
| 60–80 | 517 ███████████████████████████████████ |
| 80–100 | 284 ███████████████████ |
| 100–150 | 118 ████████ |
| 150–200 | 34 ██ |
| 200–300+ | 64 ████ |

- Rows with price/kg > 300 CHF: **32**; < 20 CHF: **19** → listed in outliers_to_review.csv

## Integrity checks

- Rows with a CHF price: 3922 / 3945
- Rows with price but **no weight_g**: **213** (price_per_kg cannot be computed; listed in rows_missing_weight.csv)
- Rows with price and weight but no price_per_kg: 0
- Rows whose price is not in CHF (kept in price_original/currency_original): 0
- Rows with missing price (variant price not published / not retrievable): 23
- Same coffee sold by more than one seller (normalised name + origin): **51** groups, 124 products (duplicates_across_sellers.csv)
- Products sold by a shop (tienda) whose roaster is also in the inventory: 51

## Missing values by variable

Share of NA over all rows. Variables marked ⚠ have > 50 % NA and are not usable as regressors without imputation or a dedicated sub-sample.

| variable | % NA | |
|---|---|---|
| product_id | 0.0 |  |
| variant_id | 0.0 |  |
| seller_id | 0.0 |  |
| seller_name | 0.0 |  |
| seller_type | 0.0 |  |
| product_name | 0.0 |  |
| variant_title | 0.0 |  |
| url | 0.0 |  |
| date_scraped | 0.0 |  |
| source_method | 0.0 |  |
| currency_original | 0.0 |  |
| coe_or_award | 0.0 |  |
| extraction_overall_confidence | 0.0 |  |
| sale_type | 0.0 |  |
| language_of_page | 0.0 |  |
| roaster_name | 0.0 |  |
| price_original | 0.6 |  |
| on_sale | 0.6 |  |
| price_chf | 0.6 |  |
| in_stock | 5.2 |  |
| weight_g_confidence | 5.5 |  |
| weight_raw | 5.5 |  |
| weight_g | 5.5 |  |
| price_per_kg_chf | 6.0 |  |
| roast_city | 7.1 |  |
| roast_canton | 7.1 |  |
| is_blend | 10.1 |  |
| origin_country_raw | 26.8 |  |
| n_origins | 27.0 |  |
| origin_country | 27.0 |  |
| origin_country_confidence | 27.0 |  |
| grind_options | 29.0 |  |
| origin_iso3 | 31.0 |  |
| species | 39.7 |  |
| intended_use_raw | 42.5 |  |
| intended_use | 42.5 |  |
| tasting_notes_confidence | 52.2 | ⚠ |
| tasting_notes | 52.2 | ⚠ |
| n_tasting_notes | 53.8 | ⚠ |
| tasting_notes_list | 53.8 | ⚠ |
| roast_level_raw | 60.9 | ⚠ |
| process_confidence | 62.9 | ⚠ |
| process | 62.9 | ⚠ |
| roast_level | 63.3 | ⚠ |
| roast_level_confidence | 63.3 | ⚠ |
| variety_confidence | 75.1 | ⚠ |
| variety | 75.1 | ⚠ |
| blend_countries | 75.4 | ⚠ |
| variety_raw | 75.5 | ⚠ |
| altitude_raw | 76.7 | ⚠ |
| altitude_confidence | 76.9 | ⚠ |
| altitude_min_m | 76.9 | ⚠ |
| altitude_max_m | 76.9 | ⚠ |
| altitude_mean_m | 76.9 | ⚠ |
| organic | 77.3 | ⚠ |
| process_raw | 88.6 | ⚠ |
| producer_name | 88.9 | ⚠ |
| origin_region | 90.1 | ⚠ |
| decaf | 93.4 | ⚠ |
| packaging_info | 93.7 | ⚠ |
| fairtrade | 95.2 | ⚠ |
| cupping_score_raw | 95.2 | ⚠ |
| cupping_score | 95.2 | ⚠ |
| origin_farm_or_station | 95.4 | ⚠ |
| importer | 95.5 | ⚠ |
| body_raw | 95.7 | ⚠ |
| lot_type | 95.8 | ⚠ |
| direct_trade | 96.3 | ⚠ |
| decaf_method | 96.7 | ⚠ |
| acidity_raw | 97.3 | ⚠ |
| coe_or_award_detail | 97.4 | ⚠ |
| other_certifications | 97.7 | ⚠ |
| score_source | 97.8 | ⚠ |
| harvest_year | 97.9 | ⚠ |
| harvest_raw | 97.9 | ⚠ |
| price_paid_to_producer_raw | 99.1 | ⚠ |
| rainforest_alliance | 99.3 | ⚠ |
| subscription_price_chf | 99.3 | ⚠ |
| cooperative | 99.4 | ⚠ |
| regular_price_chf | 99.7 | ⚠ |
| roast_location_declared | 99.7 | ⚠ |
| sweetness_raw | 99.8 | ⚠ |

### Key regression variables with > 50 % NA

`variety` (75 %), `process` (63 %), `altitude_mean_m` (77 %), `harvest_year` (98 %), `cupping_score` (95 %), `tasting_notes_list` (54 %), `roast_level` (63 %), `decaf` (93 %), `organic` (77 %), `fairtrade` (95 %), `direct_trade` (96 %), `lot_type` (96 %), `producer_name` (89 %), `origin_region` (90 %)

Note: for flags such as decaf, organic, fairtrade, direct_trade, NA means *not mentioned*; FALSE is only used when the page says so explicitly (see codebook).

## Manual QC (3 × 30 random products checked by hand against the stored page)

Round 1 = first extraction (`qc_sample_30_round1.csv`). Every error found led to a fix in the extraction rules. Round 2 = a new random sample (`qc_sample_30_round2.csv`) drawn after those fixes; its errors were fixed too. Round 3 = a third random sample (`qc_sample_30_round3.csv`) of the data after the round-2 fixes. Most round-3 errors were also fixed and re-checked (`fixed_in_final_data` in `qc_manual_review.csv`), so the **round-3 column is a slightly pessimistic estimate of the error rate of the delivered coffees.csv**.

Error = value contradicts the page (wrong/partial) or NA although the page states it (missed). Inclusion rate is over all 30; other variables over the in-scope products whose page lets one check them.

| variable             |   round 1 error % |   round 2 error % |   round 3 error % | round 3 errors / checked   |
|:---------------------|------------------:|------------------:|------------------:|:---------------------------|
| altitude             |               0   |               7.1 |              10.7 | 3/28 (2 wrong, 1 missed)   |
| cupping_score        |             nan   |               0   |               0   | 0/28 (0 wrong, 0 missed)   |
| decaf                |               0   |               0   |               0   | 0/28 (0 wrong, 0 missed)   |
| in_scope (inclusion) |              36.7 |               6.7 |               6.7 | 2/30 (2 wrong, 0 missed)   |
| intended_use         |              10.5 |              10.7 |               3.6 | 1/28 (0 wrong, 1 missed)   |
| is_blend             |               5.3 |               0   |               0   | 0/28 (0 wrong, 0 missed)   |
| organic              |               0   |               0   |               0   | 0/28 (0 wrong, 0 missed)   |
| origin               |              10.5 |              14.3 |              10.7 | 3/28 (2 wrong, 1 missed)   |
| price                |               0   |               3.6 |               0   | 0/28 (0 wrong, 0 missed)   |
| process              |              15.8 |               7.1 |              10.7 | 3/28 (1 wrong, 2 missed)   |
| roast_level          |              36.8 |               7.1 |               7.1 | 2/28 (1 wrong, 1 missed)   |
| species              |               0   |               3.6 |               0   | 0/28 (0 wrong, 0 missed)   |
| tasting_notes        |              26.3 |              35.7 |              21.4 | 6/28 (1 wrong, 5 missed)   |
| variety              |              26.3 |              14.3 |               0   | 0/28 (0 wrong, 0 missed)   |
| weight               |               0   |              16   |               0   | 0/26 (0 wrong, 0 missed)   |

Main sources of error found: non-coffee items of general food stores (round 1), 'honey' tasting notes read as honey process, roast degrees written as 'mittlere Röstung' / 'légère' / 'Full city', soft hyphens hiding country names, weights only present in embedded page JSON (Röstpost), Shopify shipping weight taken as net weight. Tasting notes remain the least reliable variable: they are often only in running prose.
