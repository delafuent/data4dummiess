"""step 2: yearly averages on a common scale + comeback table.
comparisons g1, g3, g4 share the same top term ('polaroid', oct 2022 = 100), so they are on one scale.
g2 (vinyl, cassette, cd player, record player) is rescaled with polaroid as anchor.
g5 (dvd, ipod, mp3 player, camcorder) is on its own scale (dvd dec 2004 = 100); only used as % of 2004."""
import pandas as pd, pathlib
HERE = pathlib.Path(__file__).parent
m = pd.read_csv(HERE / "trends_monthly.csv")
m["year"] = m.month.str[:4].astype(int)
y = m.groupby(["comparison", "term", "year"])["index"].mean().unstack(["comparison", "term"])
k = y[("g3_music2", "polaroid")].sum() / y[("g2_music", "polaroid")].sum()
out = {}
for (g, t) in y.columns:
    if t == "polaroid" and g != "g1_cameras":
        continue
    out[t] = y[(g, t)] * (k if g == "g2_music" else 1)
Y = pd.DataFrame(out).round(2)
Y.index.name = "year"
Y.to_csv(HERE / "agg_year.csv")

items = ["flip phone", "record player", "disposable camera", "film camera", "vinyl record", "polaroid",
         "alarm clock", "typewriter", "turntable", "cassette tape", "walkman", "cd player", "dvd", "ipod", "mp3 player"]
rows = []
for t in items:
    s = Y[t]; base = s[2004]; low = s.loc[:2024]
    rows.append({"term": t, "y2004": round(s[2004], 2), "low_year": int(low.idxmin()), "low": round(low.min(), 2),
                 "y2025": round(s[2025], 2), "y2026": round(s[2026], 2),
                 "low_pct_2004": round(100 * low.min() / base), "y2025_pct_2004": round(100 * s[2025] / base),
                 "x_vs_low": round(s[2025] / low.min(), 2) if low.min() > 0 else None})
C = pd.DataFrame(rows).sort_values("y2025_pct_2004", ascending=False)
C.to_csv(HERE / "agg_comeback.csv", index=False)
with open(HERE / "summary.txt", "w") as f:
    f.write(f"g2 rescale factor (polaroid anchor): {k:.3f}\n\n")
    f.write(C.to_string(index=False) + "\n")
print(open(HERE / "summary.txt").read())
