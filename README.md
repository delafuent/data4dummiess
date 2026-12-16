# data4dummiess

Open data and code behind the **Data for Dummies** posts: short, visual explainers of everyday economics,
built from data we collect ourselves. Every publication has its own folder with the scripts, the final
datasets, the analysis and the images that were posted, so anyone can check the numbers or reuse them.

| Publication | Folder | What it is |
|---|---|---|
| The economy of specialty coffee | [`the_economy_of_specialty_coffee/`](the_economy_of_specialty_coffee/) | Prices of 21 508 specialty-coffee offers (7 242 coffees, 209 sellers) scraped in Switzerland, Mexico and the United States in December 2026, plus hedonic price regressions: what makes a coffee expensive? |
| The price of modern love | [`the_price_of_modern_love/`](the_price_of_modern_love/) | What the same date (cinema, dinner, drinks, taxi) costs in 15 cities, in US dollars and in hours of minimum wage. |
| Why is every movie so long now? | [`why_is_every_movie_so_long_now/`](why_is_every_movie_so_long_now/) | Median length of 451 755 feature films on IMDb, 1930-2025: the typical film still runs about 90 minutes, but the films people watch and the year's hits got longer. |
| Are movie critics out of touch? | [`are_movie_critics_out_of_touch/`](are_movie_critics_out_of_touch/) | IMDb rating vs Metacritic metascore (from Wikidata, CC0) for 10 236 feature films, 1930-2025: the two scores move together, but audiences grade more gently, most of all for action films. |
| How much is your master's degree worth? | [`how_much_is_your_masters_degree_worth/`](how_much_is_your_masters_degree_worth/) | Earnings of master's (or doctoral) graduates vs bachelor's in 39 countries (OECD Education at a Glance), by age and field of study, plus the tertiary premium by sector in the EU (Eurostat SES 2022). |
| When did everyone become a runner? | [`when_did_everyone_become_a_runner/`](when_did_everyone_become_a_runner/) | Worldwide Google Trends interest in running vs yoga, pilates, padel and crossfit (2004-2026), searches for run clubs and parkrun, and London Marathon ballot applications (2011-2027 races). |
| The internet's obsession with red flags | [`the_internets_obsession_with_red_flags/`](the_internets_obsession_with_red_flags/) | Worldwide Google Trends searches for red flag, green flag, gaslighting, love bombing and toxic relationship (2004-2026), Google Books Ngram frequencies of the same phrases (1900-2022), and "red flag" posts in r/datingoverthirty via the Arctic Shift archive. |
| Entry-level jobs that require experience | [`entry_level_jobs_that_require_experience/`](entry_level_jobs_that_require_experience/) | Hacker News hiring threads 2011-2026: senior mentions vs junior, years of experience asked + paris snapshot (france travail). |
| The economics of skincare | [`the_economics_of_skincare/`](the_economics_of_skincare/) | 570 products from 37 brand stores: price per ml, brand premium, vitamin C serums, which ingredients cost more. |
| Is analog coming back? | [`is_analog_coming_back/`](is_analog_coming_back/) | Worldwide Google Trends searches (2004-2026) for film cameras, instax, vinyl records, record players, cassettes, walkmans, flip phones, alarm clocks, CD players, iPods and DVDs: what came back and what didn't. |
| An ode to Kendall Roy | [`an_ode_to_kendall_roy/`](an_ode_to_kendall_roy/) | who reddit talks about after each succession episode, and in what tone (550,700 comments + the guardian). |

More publications will be added as new folders.

## Quick start

- **Just want the data?** Open the CSV files in each publication's `output/` folder (or the CSV next to the
  script for smaller publications). Each folder has a codebook or README that explains every column.
- **Want to reproduce the analysis?** Python scripts need Python 3.13 and `pip install -r requirements.txt`
  (in each stage folder). R scripts are meant to be run from RStudio by opening the `.Rproj` file of the
  publication, so paths are relative to that folder.

Most of the internal documentation is in Spanish; this README and the licence files are in English.

## Licence

- **Code** (`.py`, `.R`): [MIT](LICENSE).
- **Data, tables, charts and texts** produced by this project: [CC BY 4.0](LICENSE-DATA.md).
  You can reuse them for anything, including commercially, as long as you credit *Data for Dummies*
  and link to this repository.

## About the scraped data

The coffee prices and product attributes were collected from publicly accessible web shops of coffee
roasters for non-commercial academic research, with an identifiable crawler, at least 3 seconds between
requests to the same site, respecting `robots.txt`, and without logging in or bypassing any access control.

- Only structured facts (price, weight, origin, variety, process, etc.) and the product URL are published.
  The raw downloaded pages (`raw/`) and the verbatim product descriptions (`raw_text` column) are **not**
  included, because that content belongs to the shops.
- Shop names, brands and product names belong to their owners. Prices are a snapshot of the collection
  date and may have changed.
- If you run a shop included in the data and want your entries removed, please open an issue.

The price-of-love figures come from Numbeo (user-reported prices), official minimum-wage regulations and
official exchange rates; sources and dates are listed in that folder's README and CSV.
