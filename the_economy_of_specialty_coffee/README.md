# The economy of specialty coffee

What makes a bag of specialty coffee expensive? We scraped the online shops of specialty roasters in
**Switzerland, Mexico and the United States** (6–13 December 2026) and estimated hedonic price regressions:
the price per kilo explained by origin, variety, process, roast, bag size, certifications and more.

| Market | Rows (product × bag size) | Coffees | Sellers |
|---|---:|---:|---:|
| Switzerland | 3 945 | 1 385 | 90 |
| Mexico | 1 290 | 583 | 39 |
| United States | 16 273 | 5 274 | 80 |
| **Total** | **21 508** | **7 242** | **209** |

## Folders

| Folder | Contents |
|---|---|
| `1_suiza/` | Stage 1, Switzerland. `scripts/` (scraping pipeline), `data/` (seller lists), `output/coffees.csv` (final Swiss dataset) + `codebook.md` (every column explained) + quality-control files, `analisis_R/` (cleaning, dummies and first regressions in R). |
| `2_mexico_eeuu/` | Stage 2, Mexico and the US with the same pipeline. `output/coffees_international.csv` = CH + MX + US in one file with prices in USD/kg; `coffees_mexico.csv`, `coffees_usa.csv`; `codebook_mx_us.md`. `regresiones/` = hedonic regressions (`regresiones_hedonicas.R`), results report (`informe_regresiones.md`), tables and charts (`graficos/index.html`). |
| `3_instagram/` | The 12 posts published on Instagram (4:5 and 1:1) and the R script that re-estimates the models with a real reference category and draws them. |
| `GUIA_REGRESIONES.md` | Plain-language guide (Spanish) to the regression models and how to read them. |

## Which file do I want?

| I want… | File |
|---|---|
| The Swiss dataset | `1_suiza/output/coffees.csv` + `1_suiza/output/codebook.md` |
| All three countries | `2_mexico_eeuu/output/coffees_international.csv` + `2_mexico_eeuu/output/codebook_mx_us.md` |
| The regression results | `2_mexico_eeuu/regresiones/informe_regresiones.md` and `tablas_regresion.html` |
| All charts | `2_mexico_eeuu/regresiones/graficos/index.html` |

## Reproducing

- **Scraping (Python 3.13):** `cd 1_suiza/scripts` or `cd 2_mexico_eeuu/scripts`, `pip install -r ../requirements.txt`,
  then follow the stage README (`run_all.py` for Mexico/US). A full run takes 1–2 hours because the crawler waits
  at least 3 s between requests to each site. Results will differ slightly because shops change their prices.
- **Regressions (R):** open `the_economy_of_specialty_coffee.Rproj` in RStudio so the working directory is this
  folder, then run `1_suiza/analisis_R/limpieza_y_dummies.R`, `2_mexico_eeuu/regresiones/regresiones_hedonicas.R`
  or `3_instagram/graficos_instagram.R`.

## What is not here

The downloaded pages (`raw/`, about 1.2 GB), run logs, delivery zips and the intermediate `coffees_extract.csv`
are not published. The `raw_text` column (verbatim product description copied from each shop) was removed from
the published CSVs because that text belongs to the shops. Everything else, including the product URL, is kept.
See the [main README](../README.md) for licences and notes on the scraped data.
