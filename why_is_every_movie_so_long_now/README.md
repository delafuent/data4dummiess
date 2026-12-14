# Why is every movie so long now?

Are films longer than they used to be? It depends on which films. The typical feature film still runs about
90 minutes, but the films people actually watch, and above all the year's hits, have got longer.

## Files

| File | What it is |
|---|---|
| `01_fetch_imdb.py` | Downloads IMDb's `title.basics` and `title.ratings` to `raw/` and writes `movies_imdb.csv` (neither is included here: ~240 MB and 29 MB). Standard library only. |
| `02_analysis.py` | Filters, aggregates and writes `agg_year.csv`, `agg_genre.csv` and `summary.txt` (with the regression). Needs pandas and numpy. |
| `agg_year.csv` | One row per year: medians, quartiles and share of films over 120 / 150 minutes for all films, watched films and hits. |
| `agg_genre.csv` | Median length by genre and period (watched films). |
| `agg_genre_main.csv` | 1990s vs 2020-25 by genre, used in post 3 (genres with fewer than ~80 films in a period left out). |
| `03_posts.py` | Draws the posts in `posts_4x5/` and `posts_1x1/`. Needs matplotlib and pandas. |
| `LEEME.md` | Full notes in Spanish. |

Run order: `python 01_fetch_imdb.py`, `python 02_analysis.py`, `python 03_posts.py`.

## Sample

- Feature films (`titleType = movie`), not adult, 40-300 minutes, released 1930-2025: 451 755.
- "Films people watch": at least 1 000 IMDb ratings: 48 405.
- "The hits": the 25 most-rated films of each year: 2 400.

## Caveats

New films need time to reach 1 000 ratings and big ones get there first, so 2023-2025 may look slightly
longer; the all-films line, which has no such filter, stays flat. IMDb data are used under IMDb's
non-commercial licence (this project is non-commercial); downloaded 14 December 2026.

Licences: see the [main README](../README.md).
