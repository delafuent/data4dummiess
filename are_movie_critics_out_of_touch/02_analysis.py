"""
are movie critics out of touch? -- step 2: analysis
reads ../5_movies_so_long/movies_imdb.csv (audience = imdb rating) and critic_scores.csv (critics = metascore)
writes summary.txt + agg_*.csv
run: python 02_analysis.py   (needs pandas, numpy)
"""
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).parent
mv = pd.read_csv(HERE.parent / "5_movies_so_long" / "movies_imdb.csv", dtype={"genres": str})
mv = mv[(mv.is_adult == 0) & mv.runtime_min.between(40, 300) & mv.year.between(1930, 2025) & (mv.votes >= 1000)].copy()
cs = pd.read_csv(HERE / "critic_scores.csv")
L = [f"critic_scores rows: {len(cs)}", "by source x method:\n" + cs.groupby(["source", "method"], dropna=False).size().to_string(),
     f"unparsed scores: {cs.score_0_100.isna().sum()}", "examples raw:\n" + cs.groupby("source").score_raw.apply(lambda s: list(s.head(8))).to_string()]

# metascore: one per film (if several statements, take the median)
mc = cs[(cs.source == "metacritic") & cs.score_0_100.between(0, 100)]
mc = mc[~mc.method.fillna("").str.contains("user", case=False)]
mc = mc.groupby("imdb_id").score_0_100.median().rename("metascore")
rt = cs[(cs.source == "rotten_tomatoes") & cs.score_raw.astype(str).str.contains("%") & ~cs.method.fillna("").str.contains("audience|popcorn", case=False)]
rt = rt.groupby("imdb_id").score_0_100.median().rename("tomatometer")
d = mv.merge(mc, left_on="tconst", right_index=True, how="inner").merge(rt, left_on="tconst", right_index=True, how="left")
d["audience"] = d.rating * 10
d["gap"] = d.audience - d.metascore
d.to_csv(HERE / "films_matched.csv", index=False)
L += [f"\nmatched films (>=1000 votes, metascore): {len(d)}  with tomatometer too: {d.tomatometer.notna().sum()}",
      f"year range: {d.year.min()}-{d.year.max()}; by decade:\n" + d.groupby((d.year // 10) * 10).size().to_string(),
      f"corr(imdb, metascore) = {d.audience.corr(d.metascore):.3f}",
      f"median imdb*10 = {d.audience.median():.1f}, median metascore = {d.metascore.median():.1f}, median gap = {d.gap.median():.1f}, mean gap = {d.gap.mean():.2f}",
      f"share audience > critics by 10+: {(d.gap >= 10).mean():.3f}; critics > audience by 10+: {(d.gap <= -10).mean():.3f}; within 10: {(d.gap.abs() < 10).mean():.3f}",
      f"sd imdb*10 = {d.audience.std():.2f}, sd metascore = {d.metascore.std():.2f}"]

# binned relation: metascore bins of 10 -> imdb quantiles
d["mbin"] = (d.metascore // 10 * 10).clip(10, 90)
rel = d.groupby("mbin").audience.agg(n="size", p25=lambda s: s.quantile(.25), median="median", p75=lambda s: s.quantile(.75)).reset_index()
rel.to_csv(HERE / "agg_relation.csv", index=False, float_format="%.2f"); L.append("\nimdb*10 by metascore bin:\n" + rel.to_string(index=False))
# grid for a heatmap
grid = d.assign(a=(d.audience // 5 * 5).clip(10, 95), m=(d.metascore // 5 * 5).clip(0, 95)).groupby(["m", "a"]).size().rename("n").reset_index()
grid.to_csv(HERE / "agg_grid.csv", index=False)

# genre
g = d.assign(genre=d.genres.fillna("").str.split(",")).explode("genre")
g = g[g.genre != ""]
gg = g.groupby("genre").agg(n=("gap", "size"), median_gap=("gap", "median"), mean_gap=("gap", "mean"),
                            median_imdb=("audience", "median"), median_meta=("metascore", "median")).query("n >= 150").sort_values("median_gap")
gg.to_csv(HERE / "agg_genre.csv", float_format="%.2f"); L.append("\ngap by genre (n>=150):\n" + gg.round(1).to_string())
# decade
dd = d.groupby((d.year // 10) * 10).agg(n=("gap", "size"), median_gap=("gap", "median"), median_imdb=("audience", "median"), median_meta=("metascore", "median"))
dd.to_csv(HERE / "agg_decade.csv", float_format="%.2f"); L.append("\ngap by release decade:\n" + dd.round(1).to_string())
# popularity
d["vbin"] = pd.cut(d.votes, [999, 10_000, 50_000, 200_000, 1_000_000, 1e9], labels=["1k-10k", "10k-50k", "50k-200k", "200k-1m", "1m+"])
vv = d.groupby("vbin", observed=True).agg(n=("gap", "size"), median_gap=("gap", "median"), median_imdb=("audience", "median"), median_meta=("metascore", "median"))
vv.to_csv(HERE / "agg_votes.csv", float_format="%.2f"); L.append("\ngap by number of imdb ratings:\n" + vv.round(1).to_string())
# regression: gap on genre dummies + decade + log votes
G = d.genres.fillna("").str.get_dummies(sep=","); G = G.loc[:, G.sum() >= 150].drop(columns=["Drama"], errors="ignore")
D = pd.get_dummies((d.year // 10 * 10).astype(int), prefix="dec", drop_first=True).astype(float)
X = pd.concat([pd.Series(1.0, index=d.index, name="const"), np.log10(d.votes).rename("log10_votes"), G.astype(float), D], axis=1)
b = np.linalg.lstsq(X.values, d.gap.values, rcond=None)[0]
L.append("\nregression gap ~ log10(votes) + genre dummies (ref: no genre flag; Drama dropped) + decade dummies:\n" +
         pd.Series(b, index=X.columns).round(2).to_string())
# top disagreements among popular films
pop = d[d.votes >= 100_000]
cols = ["title", "year", "rating", "metascore", "gap", "votes"]
L.append(f"\npopular films (>=100k votes): {len(pop)}")
L.append("\naudience loves, critics don't (top 15):\n" + pop.nlargest(15, "gap")[cols].to_string(index=False))
L.append("\ncritics love, audience doesn't (top 15):\n" + pop.nsmallest(15, "gap")[cols].to_string(index=False))
if d.tomatometer.notna().sum() > 100:
    t = d[d.tomatometer.notna()]
    L.append(f"\nrobustness, tomatometer: n={len(t)}, corr(imdb, tomatometer)={t.audience.corr(t.tomatometer):.3f}, corr(meta, tomatometer)={t.metascore.corr(t.tomatometer):.3f}")
(HERE / "summary.txt").write_text("\n".join(L), encoding="utf-8")
print("\n".join(L))
