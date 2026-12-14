"""
why is every movie so long now? -- step 1: download + filter IMDb data
source: IMDb Non-Commercial Datasets (https://datasets.imdbws.com/), personal / non-commercial use.
writes: raw/title.basics.tsv.gz, raw/title.ratings.tsv.gz, movies_imdb.csv
movies_imdb.csv = every titleType=='movie' with startYear and runtimeMinutes, joined to ratings (votes may be empty).
run: python 01_fetch_imdb.py   (standard library only)
"""
import csv, gzip, sys, urllib.request
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent
RAW = HERE / "raw"; RAW.mkdir(exist_ok=True)
BASE = "https://datasets.imdbws.com/"
FILES = ["title.basics.tsv.gz", "title.ratings.tsv.gz"]
csv.field_size_limit(10**7)

for f in FILES:
    p = RAW / f
    if not p.exists() or "--refresh" in sys.argv:
        print("downloading", f); urllib.request.urlretrieve(BASE + f, p)
    print(f, round(p.stat().st_size / 1e6, 1), "MB")

def rows(name):
    with gzip.open(RAW / name, "rt", encoding="utf-8", newline="") as fh:
        yield from csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE)

ratings = {r["tconst"]: (r["averageRating"], r["numVotes"]) for r in rows("title.ratings.tsv.gz")}
n_all = n_keep = 0
with open(HERE / "movies_imdb.csv", "w", encoding="utf-8", newline="") as out:
    w = csv.writer(out)
    w.writerow(["tconst", "title", "year", "runtime_min", "genres", "is_adult", "rating", "votes"])
    for r in rows("title.basics.tsv.gz"):
        if r["titleType"] != "movie": continue
        n_all += 1
        if r["startYear"] == r"\N" or r["runtimeMinutes"] == r"\N": continue
        rt, nv = ratings.get(r["tconst"], ("", ""))
        w.writerow([r["tconst"], r["primaryTitle"], r["startYear"], r["runtimeMinutes"],
                    "" if r["genres"] == r"\N" else r["genres"], r["isAdult"], rt, nv])
        n_keep += 1
(HERE / "download_date.txt").write_text(date.today().isoformat())
print(f"movies: {n_all}, with year + runtime: {n_keep} -> movies_imdb.csv")
