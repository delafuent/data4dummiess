# The Economics of Specialty Coffee — Mexico & United States extension

Extension of the Swiss specialty-coffee price database (3 945 rows, 84 columns, `../1_suiza/`, untouched)
to the Mexican and US markets, with the **same pipeline and schema** plus five market columns
(`market_country`, `price_per_kg_local`, `price_per_kg_usd`, `fx_rate`, `fx_date`).

## Contents

- `output/` — `coffees_mexico.csv`, `coffees_usa.csv`, `coffees_international.csv` (CH + MX + US, 89 columns),
  `sellers.csv` (all sellers, with `market_country`), `scraping_log.csv`, `excluded_products.csv`,
  `outliers_to_review.csv`, `rows_missing_weight.csv`, `qc_report.md`, `codebook_mx_us.md` (changes vs the Swiss
  codebook), intermediate `coffees_extract.csv`, `extract_counts.csv`, `sellers_detect.csv`.
- `data/` — `sellers_seed_mx.txt`, `sellers_seed_us.txt` (seller inventory, ids M###/U###, append-only),
  `fx_rates.csv` (ECB), `codebook_ch.md` (Swiss codebook, reference for the 84 original columns).
- `scripts/` — reproducible pipeline (Python 3.13, `pip install -r requirements.txt`).
- `raw/` — downloaded API responses and pages (needed to re-run the extraction offline).

> **Public version:** `raw/`, the intermediate `coffees_extract.csv` and `deliverables_mx_us.zip` are not included
> in this repository, and the `raw_text` column (verbatim product-page text) was removed from the published CSVs.
> Run `python run_all.py` to rebuild them.

## Pipeline

| step | script | what it does |
|---|---|---|
| 0 | `00_fetch_sources.py` | downloads the discovery sources (lotandorigin.com roaster API, coffee.artfood.tv/mx, queromaiscafe.com.br/mx, almanegra.cafe) |
| 0c | `00c_build_sellers.py` | builds the seed inventories (directory + candidate lists; append-only ids) |
| 1 | `01_detect_platforms.py` | homepage of each seller, platform detection, probe of Shopify / WooCommerce APIs (`python 01_detect_platforms.py M060 M061` re-detects only those ids) |
| 2 | `02_collect.py` | Shopify `products.json`, WooCommerce Store API, otherwise sitemap / link crawl + JSON-LD / Squarespace `?format=json`; resumable (`--force <ids>` to redo) |
| 2b | `02b_fx.py` | ECB `eurofxref-hist.zip` → `data/fx_rates.csv` |
| 3 | `03_extract.py` | one row per product × format, Spanish/English parsing, currency conversion → `coffees_extract.csv` |
| 4 | `04_finalize.py` | canonical URLs, duplicate removal, 89-column schema, the three country files |
| 5 | `05_qc_report.py` | `scraping_log.csv`, `sellers.csv`, outliers, `qc_report.md` |

```
cd scripts
python run_all.py             # full run (≈1–2 h: ≥3 s between requests to the same host)
python run_all.py --offline   # re-extract from raw/ (steps 3–5) and rebuild the zip
python run_all.py --zip       # only rebuild deliverables_mx_us.zip
```

Crawler etiquette: User-Agent `SpecialtyCoffeePriceStudy/1.0 (academic price research; polite crawler, 3s delay,
honours robots.txt)`, `Accept-Language: es-MX, en-US`, robots.txt honoured, ≥ 3 s per host, HTTP 429 → back-off,
HTTP 403 → not insisted, no login, no paywall, no checkout. Collection date: 2026-12-13.
