"""
the internet's obsession with red flags -- step 2: analysis
reads data/*.csv (google trends, google books ngram, reddit counts via arctic shift), writes agg_*.csv and summary.txt
run: python 02_analysis.py
"""
from pathlib import Path
import pandas as pd

HERE = Path(__file__).parent
D = HERE / "data"

tr = pd.read_csv(D / "trends_terms_world_relationship_words.csv")
tr["year"] = tr.month.str[:4].astype(int)
ty = tr.drop(columns="month").groupby("year").mean().round(1).reset_index()
ty.to_csv(HERE / "agg_trends_year.csv", index=False)

ng = pd.read_csv(D / "ngram_en_per_billion_words.csv")
ng.to_csv(HERE / "agg_ngram_year.csv", index=False)

rd = pd.concat([pd.read_csv(f).assign(subreddit=f.stem.split("_")[1]) for f in sorted(D.glob("reddit_*_red_flag_titles.csv"))])
rd["pct_of_posts"] = (rd.posts_with_red_flag_in_title / rd.all_posts * 100).round(2)
rd.to_csv(HERE / "agg_reddit_year.csv", index=False)

t = ty.set_index("year"); n = ng.set_index("year"); r = rd[rd.subreddit == "datingoverthirty"].set_index("year")
pre = n.loc[:2021, "red flag"]
lines = [
    "google trends, worldwide, yearly average of the monthly 0-100 index (dec 2026 partial)",
    f"red flag: 2004 {t.loc[2004,'red flag']}, 2019 {t.loc[2019,'red flag']}, 2022 {t.loc[2022,'red flag']}, 2026 {t.loc[2026,'red flag']} "
    f"(x{t.loc[2026,'red flag']/t.loc[2019,'red flag']:.1f} vs 2019)",
    f"green flag: 2019 {t.loc[2019,'green flag']} -> 2026 {t.loc[2026,'green flag']}",
    f"gaslighting: 2015 {t.loc[2015,'gaslighting']} -> peak {t.gaslighting.max()} ({t.gaslighting.idxmax()}) -> 2026 {t.loc[2026,'gaslighting']}",
    f"love bombing: 2019 {t.loc[2019,'love bombing']} -> 2026 {t.loc[2026,'love bombing']}; toxic relationship peak {t['toxic relationship'].max()} ({t['toxic relationship'].idxmax()})",
    "google books ngram (english, per billion words, 1900-2022)",
    f"red flag: 1900 {n.loc[1900,'red flag']}, 1919 {n.loc[1919,'red flag']}, low {n['red flag'].min()} ({n['red flag'].idxmin()}), "
    f"2000 {n.loc[2000,'red flag']}, 2022 {n.loc[2022,'red flag']} (record; previous max {pre.max()} in {pre.idxmax()})",
    f"gaslighting: 2010 {n.loc[2010,'gaslighting']} -> 2022 {n.loc[2022,'gaslighting']}",
    "reddit r/datingoverthirty, posts with 'red flag' in the title",
    f"2015 {int(r.loc[2015,'posts_with_red_flag_in_title'])}, 2017 {int(r.loc[2017,'posts_with_red_flag_in_title'])}, "
    f"2022 {int(r.loc[2022,'posts_with_red_flag_in_title'])}; share of all posts 2018 {r.loc[2018,'pct_of_posts']}%, 2022 {r.loc[2022,'pct_of_posts']}%, 2025 {r.loc[2025,'pct_of_posts']}%",
]
(HERE / "summary.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
