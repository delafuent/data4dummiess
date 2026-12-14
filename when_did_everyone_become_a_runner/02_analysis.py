"""
when did everyone become a runner? -- step 2: analysis
reads data/*.csv (google trends exports + london marathon ballot), writes agg_*.csv and summary.txt
run: python 02_analysis.py
"""
from pathlib import Path
import pandas as pd

HERE = Path(__file__).parent
D = HERE / "data"

def yearly(fn):
    d = pd.read_csv(D / fn)
    d["year"] = d.month.str[:4].astype(int)
    return d.drop(columns="month").groupby("year").mean().round(1).reset_index()

sp = yearly("trends_terms_world_sports.csv")
cl = yearly("trends_terms_world_clubs.csv")
rw = yearly("trends_terms_world_running_words.csv")
sp.to_csv(HERE / "agg_trends_sports_year.csv", index=False)
cl.to_csv(HERE / "agg_trends_clubs_year.csv", index=False)
rw.to_csv(HERE / "agg_trends_running_words_year.csv", index=False)
lb = pd.read_csv(D / "london_marathon_ballot.csv")
lb[["race_year", "applications", "exact"]].to_csv(HERE / "agg_london_ballot.csv", index=False)

s = sp.set_index("year"); c = cl.set_index("year"); l = lb.set_index("race_year")
pre = s.loc[2004:2024, "running"]
m = pd.read_csv(D / "trends_terms_world_sports.csv").set_index("month")
lines = [
    "google trends, worldwide, yearly average of the monthly 0-100 index",
    f"running: 2004 {s.loc[2004,'running']}, previous peak {pre.max()} ({pre.idxmax()}), 2021 low {s.loc[2021,'running']}, "
    f"2025 {s.loc[2025,'running']}, 2026 {s.loc[2026,'running']} (dec 2026 partial)",
    f"running 2026 vs 2021: x{s.loc[2026,'running']/s.loc[2021,'running']:.2f}; 2025 vs 2021: x{s.loc[2025,'running']/s.loc[2021,'running']:.2f}",
    f"top months: {m.running.sort_values(ascending=False).head(3).to_dict()}",
    f"yoga 2017 {s.loc[2017,'yoga']} -> 2026 {s.loc[2026,'yoga']}; pilates 2021 {s.loc[2021,'pilates']} -> 2026 {s.loc[2026,'pilates']}; "
    f"padel 2019 {s.loc[2019,'padel']} -> 2026 {s.loc[2026,'padel']}; crossfit peak {s.crossfit.max()} ({s.crossfit.idxmax()}) -> 2026 {s.loc[2026,'crossfit']}",
    f"run club: 2023 {c.loc[2023,'run club']} -> 2025 {c.loc[2025,'run club']} -> 2026 {c.loc[2026,'run club']} "
    f"(x{c.loc[2026,'run club']/c.loc[2023,'run club']:.1f}); parkrun 2019 {c.loc[2019,'parkrun']}, 2026 {c.loc[2026,'parkrun']}",
    f"london marathon ballot: 2011 {l.loc[2011,'applications']:,} -> 2020 {l.loc[2020,'applications']:,} -> 2027 {l.loc[2027,'applications']:,} "
    f"(x{l.loc[2027,'applications']/l.loc[2011,'applications']:.1f} vs 2011, x{l.loc[2027,'applications']/l.loc[2020,'applications']:.1f} vs 2020)",
]
(HERE / "summary.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
