# are movie critics out of touch?

Audience score (IMDb rating) vs critic score (Metacritic metascore, taken from Wikidata, CC0) for 10,236 feature films released 1930–2025 with at least 1,000 IMDb ratings.

Key findings: the two scores move together (correlation 0.71), but audiences grade more gently (typical gap +6 points out of 100). Action films show the largest gap (+11); documentaries none (−1). Critics rate pre-1960 classics higher than audiences do.

Run: `python 01_fetch_wikidata.py` → `python 02_analysis.py` (needs `movies_imdb.csv` from `../why_is_every_movie_so_long_now/01_fetch_imdb.py`, not in the repo because of its size; the script looks for it in `../5_movies_so_long/`, edit the path if you keep it elsewhere) → `python 03_posts.py`. Details in Spanish in `LEEME.md`.

Post 04 shows film posters, which belong to their studios and distributors; the poster files are not included in this repo. To render it, put them in posters/ (see 03_posts.py).
