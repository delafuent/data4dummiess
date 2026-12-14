# Cafés de especialidad tostados vendidos en Suiza — versión final (2026-12-06)

- `output/` — resultados: `coffees.csv` (3945 filas, 1398 cafés, 90 vendedores), `sellers.csv` (158 vendedores),
  `codebook.md`, `quality_report.md`, `scraping_log.csv`, `excluded_products.csv`, ficheros de revisión
  (outliers, filas sin peso, duplicados entre vendedores) y el QC manual (`qc_manual_review.csv`, `qc_error_rates.csv`,
  `qc_sample_30_round1/2/3.csv`).
- `data/` — inventario semilla de vendedores (`sellers_seed.csv`) y candidatos de los directorios.
- `scripts/` — pipeline reproducible (Python 3.13, `pip install -r requirements.txt`), en este orden:
  `00_fetch_sources.py` → `00b_parse_sources.py` → `00c_build_sellers.py` → `01_detect_platforms.py` →
  `02_collect.py` (descarga; ≥3 s entre peticiones por sitio, respeta robots.txt) → `03_extract.py` →
  `05_qc_manual_review.py` → `04_qc_report.py`. Vocabularios y reglas de exclusión en `vocab.py`.
- `raw/` (páginas y respuestas API descargadas, ~835 MB) no se publica en este repositorio (pesa demasiado y es
  contenido de terceros). Para regenerarlo, ejecuta `02_collect.py`. Sin `raw/`, `03_extract.py` no puede volver a ejecutarse.
- En la versión publicada, `output/coffees.csv` no incluye la columna `raw_text` (texto íntegro de la ficha del producto).

Esta versión sustituye a `cafe_suiza.zip` (pipeline anterior con otros scripts: rules.py, 01_probe_sellers.py…).
