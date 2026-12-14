"""
why is every movie so long now? -- step 2: analysis
reads movies_imdb.csv (from 01_fetch_imdb.py). writes agg_year.csv, agg_genre.csv, summary.txt
sample rules:
  feature films: titleType movie, not adult, runtime 40-300 min, year 1930-2025 (2026 is incomplete)
  'watched' films: at least 1,000 IMDb votes
  'hits': the 25 most-voted films of each year
run: python 02_analysis.py   (needs pandas, numpy)
"""
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).parent
Y0, Y1, MINV, TOPN = 1930, 2025, 1000, 25
df = pd.read_csv(HERE / "movies_imdb.csv", dtype={"genres": str})
n_raw = len(df)
df = df[(df.is_adult == 0) & df.runtime_min.between(40, 300) & df.year.between(Y0, Y1)].copy()
df["votes"] = df.votes.fillna(0).astype(int)
df["genres"] = df.genres.fillna("")
w = df[df.votes >= MINV].copy()
top = df.sort_values("votes", ascending=False).groupby("year").head(TOPN)

def q(s, p): return s.quantile(p)
g_all, g_w, g_top = df.groupby("year").runtime_min, w.groupby("year").runtime_min, top.groupby("year").runtime_min
year = pd.DataFrame({
    "n_all": g_all.size(), "median_all": g_all.median(),
    "n_watched": g_w.size(), "median_watched": g_w.median(), "p25_watched": g_w.quantile(.25), "p75_watched": g_w.quantile(.75),
    "share_over_120_watched": w.assign(o=w.runtime_min > 120).groupby("year").o.mean(),
    "share_over_150_watched": w.assign(o=w.runtime_min >= 150).groupby("year").o.mean(),
    "n_hits": g_top.size(), "median_hits": g_top.median(),
    "share_over_120_hits": top.assign(o=top.runtime_min > 120).groupby("year").o.mean(),
    "share_over_150_hits": top.assign(o=top.runtime_min >= 150).groupby("year").o.mean(),
}).reset_index()
year.to_csv(HERE / "agg_year.csv", index=False, float_format="%.4f")

# genre x period (watched films; a film counts in each of its genres)
wg = w.assign(genre=w.genres.str.split(",")).explode("genre")
wg = wg[wg.genre != ""]
wg["period"] = pd.cut(wg.year, [1929, 1969, 1989, 1999, 2009, 2019, 2025],
                      labels=["1930-69", "1970-89", "1990s", "2000s", "2010s", "2020-25"])
gen = wg.groupby(["genre", "period"], observed=True).runtime_min.agg(["size", "median"]).reset_index()
gen.to_csv(HERE / "agg_genre.csv", index=False)

# regression: runtime (min) on year, watched films 1980-2025, with and without genre dummies
r = w[w.year >= 1980]
G = r.genres.str.get_dummies(sep=",")
G = G.loc[:, G.sum() >= 200]
X0 = np.column_stack([np.ones(len(r)), (r.year - 2000) / 10])
X1 = np.column_stack([X0, G.values])
b0 = np.linalg.lstsq(X0, r.runtime_min.values, rcond=None)[0]
b1 = np.linalg.lstsq(X1, r.runtime_min.values, rcond=None)[0]

lines = [f"raw movies with year+runtime: {n_raw}", f"feature films {Y0}-{Y1}, 40-300 min, not adult: {len(df)}",
         f"watched (>= {MINV} votes): {len(w)}", f"hits (top {TOPN}/year): {len(top)}",
         f"regression 1980-2025 watched: minutes per decade = {b0[1]:.2f} (no controls), {b1[1]:.2f} (genre dummies, {G.shape[1]} genres)", ""]
show = year[year.year.isin([1930, 1940, 1950, 1960, 1970, 1980, 1990, 2000, 2005, 2010, 2015, 2019, 2020, 2021, 2022, 2023, 2024, 2025])]
lines.append(show.to_string(index=False, float_format=lambda x: f"{x:.2f}"))
for lab, a, b in [("watched", "median_watched", "n_watched"), ("hits", "median_hits", "n_hits")]:
    dec = year.assign(dec=(year.year // 10) * 10).groupby("dec")[a].median()
    lines.append(f"\nmedian of yearly medians by decade ({lab}):\n" + dec.to_string())
piv = gen.pivot(index="genre", columns="period", values="median")
cnt = gen.pivot(index="genre", columns="period", values="size")
lines.append("\ngenre medians (watched):\n" + piv.to_string())
lines.append("\ngenre counts (watched):\n" + cnt.to_string())
lines.append("\n10 longest hits since 2015:\n" + top[top.year >= 2015].nlargest(10, "runtime_min")[["title", "year", "runtime_min", "votes"]].to_string(index=False))
(HERE / "summary.txt").write_text("\n".join(lines), encoding="utf-8")
print("\n".join(lines))
