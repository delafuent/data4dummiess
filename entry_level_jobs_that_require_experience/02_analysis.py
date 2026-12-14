"""
entry-level jobs that require experience -- step 2: analysis
reads data/hn_who_is_hiring_monthly.csv (counts per monthly 'ask hn: who is hiring?' thread), writes agg_year.csv and summary.txt
run: python 02_analysis.py
"""
from pathlib import Path
import pandas as pd

HERE = Path(__file__).parent
d = pd.read_csv(HERE / "data" / "hn_who_is_hiring_monthly.csv")
d["year"] = d.month.str[:4].astype(int)
g = d.groupby("year")[["job_posts", "mention_junior", "mention_senior", "state_years", "min_years_5plus", "mention_remote"]].sum()
g["threads"] = d.groupby("year").size()
g["junior_pct"] = (g.mention_junior / g.job_posts * 100).round(1)
g["senior_pct"] = (g.mention_senior / g.job_posts * 100).round(1)
g["senior_per_junior"] = (g.mention_senior / g.mention_junior).round(1)
g["years_stated_pct"] = (g.state_years / g.job_posts * 100).round(1)
g["five_plus_of_stated_pct"] = (g.min_years_5plus / g.state_years * 100).round(1)
g["remote_pct"] = (g.mention_remote / g.job_posts * 100).round(1)
g = g.reset_index()
g.to_csv(HERE / "agg_year.csv", index=False)

y = g.set_index("year")
early = y.loc[2012:2022]; late = y.loc[2023:2026]
five_early = early.min_years_5plus.sum() / early.state_years.sum() * 100
five_late = late.min_years_5plus.sum() / late.state_years.sum() * 100
lines = [
    f"threads: {int(g.threads.sum())}, job posts (top-level comments): {int(g.job_posts.sum()):,}",
    f"job posts per year: 2011 {int(y.loc[2011,'job_posts'])}, peak {int(y.job_posts.max())} ({int(y.job_posts.idxmax())}), 2026 {int(y.loc[2026,'job_posts'])}",
    f"mention senior: 2011 {y.loc[2011,'senior_pct']}%, 2019 {y.loc[2019,'senior_pct']}%, 2026 {y.loc[2026,'senior_pct']}%",
    f"mention junior/entry level/new grad: 2011 {y.loc[2011,'junior_pct']}%, 2016 {y.loc[2016,'junior_pct']}%, 2026 {y.loc[2026,'junior_pct']}%",
    f"senior mentions per junior mention: 2011 {y.loc[2011,'senior_per_junior']}, 2026 {y.loc[2026,'senior_per_junior']}",
    f"posts stating a number of years: {g.state_years.sum() / g.job_posts.sum() * 100:.1f}% overall",
    f"of those, minimum asked is 5+ years: 2012-2022 {five_early:.0f}%, 2023-2026 {five_late:.0f}%",
    f"mention remote: 2019 {y.loc[2019,'remote_pct']}%, 2022 {y.loc[2022,'remote_pct']}%, 2026 {y.loc[2026,'remote_pct']}%",
]
(HERE / "summary.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
