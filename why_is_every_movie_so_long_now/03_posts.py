"""
why is every movie so long now? -- step 3: instagram posts
reads agg_year.csv (02_analysis.py) and agg_genre_main.csv (1990s vs 2020-25 medians, from agg_genre.csv)
writes posts_4x5/*.png (1080x1350) and posts_1x1/*.png (1080x1080)
run: python 03_posts.py   (needs matplotlib, pandas; uses Inter + JetBrains Mono if found)
"""
import os, textwrap
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

HERE = Path(__file__).parent
OUT = Path(os.environ.get("POSTS_OUT", HERE))
FONT_DIRS = [os.environ.get("FONT_DIR", "/tmp/fonts"), "/usr/share/fonts", r"C:\Windows\Fonts",
             os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "Windows", "Fonts")]
WANT = {"Inter-Regular.ttf", "Inter-Bold.ttf", "Inter-Regular.otf", "Inter-Bold.otf",
        "JetBrainsMono-Regular.ttf", "JetBrainsMono-Bold.ttf"}
SANS, MONO = "DejaVu Sans", "DejaVu Sans Mono"
for d in FONT_DIRS:
    if d and Path(d).exists():
        for p in Path(d).rglob("*"):
            if p.name in WANT: fm.fontManager.addfont(str(p))
names = {f.name for f in fm.fontManager.ttflist}
if "Inter" in names: SANS = "Inter"
if "JetBrains Mono" in names: MONO = "JetBrains Mono"

NEON, ORANGE, VIOLET, BG, INK = "#DAFF04", "#FE572B", "#6A5AC7", "#F3EFEC", "#211F20"
INK2, BOX, GRID, MUTED = "#5a5657", "#FAF8F6", "#DDD7D2", "#A9A3A0"

yr = pd.read_csv(HERE / "agg_year.csv")
gen = pd.read_csv(HERE / "agg_genre_main.csv")
yr["hits_5y"] = yr.median_hits.rolling(5, center=False, min_periods=5).mean()

FORMATS = {"4x5": (1080, 1350), "1x1": (1080, 1080)}
DPI = 100
def px(v): return v * 72 / DPI
def wrap(t, width): return "\n".join(textwrap.wrap(t, width))
SOURCE = ("data: imdb non-commercial datasets (title.basics + title.ratings), downloaded 14 dec 2026. "
          "feature films released 1930-2025, 40-300 minutes, adult titles excluded.")

def post(name, num, title, subtitle, draw, note, legend=None):
    title, subtitle, note = title.lower(), subtitle.lower(), note.lower()
    for f, (W, H) in FORMATS.items():
        s = 0.86 if f == "1x1" else 1
        fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI, facecolor=BG)
        M = 66 / W
        y = 1 - 62 / H
        t = wrap(title, int(36 / s))
        fig.text(M, y, t, ha="left", va="top", fontfamily=SANS, fontweight="bold", fontsize=px(48 * s), color=INK, linespacing=1.12)
        y -= (48 * s * 1.25 * (t.count("\n") + 1) + 14) / H
        st = wrap(subtitle, int(64 / s))
        fig.text(M, y, st, ha="left", va="top", fontfamily=SANS, fontsize=px(27 * s), color=INK2, linespacing=1.3)
        y -= (27 * s * 1.42 * (st.count("\n") + 1) + 34) / H
        if legend:
            x = M
            for lab, col in legend:
                fig.text(x, y, "●", ha="left", va="center", fontsize=px(24 * s), color=col, fontfamily="DejaVu Sans")
                fig.text(x + 28 / W, y, lab, ha="left", va="center", fontfamily=MONO, fontsize=px(19 * s), color=INK)
                x += (28 + 11.6 * s * len(lab) + 40) / W
            y -= 44 / H
        nt = wrap(note, int(84 / s))
        box_h = (21 * s * 1.38 * (nt.count("\n") + 2) + 56) / H
        src = wrap(SOURCE, int(92 / s))
        src_h = (15 * s * 1.4 * (src.count("\n") + 1) + 40) / H
        bottom = src_h + box_h + 30 / H
        draw(fig, [M, bottom, 1 - 2 * M, y - bottom - 10 / H], s)
        fig.patches.append(plt.Rectangle((M, src_h), 1 - 2 * M, box_h, transform=fig.transFigure, color=BOX, zorder=0))
        fig.text(M + 28 / W, src_h + box_h - 26 / H, "how to read it", ha="left", va="top", fontfamily=SANS,
                 fontweight="bold", fontsize=px(21 * s), color=INK)
        fig.text(M + 28 / W, src_h + box_h - 26 / H - 21 * s * 1.45 / H, nt, ha="left", va="top", fontfamily=SANS,
                 fontsize=px(21 * s), color=INK, linespacing=1.38)
        fig.text(M, src_h - 22 / H, src, ha="left", va="top", fontfamily=MONO, fontsize=px(15 * s), color=INK2, linespacing=1.4)
        d = OUT / f"posts_{f}"; d.mkdir(parents=True, exist_ok=True)
        fig.savefig(d / f"{num:02d}_{name}_{f}.png", dpi=DPI, facecolor=BG)
        plt.close(fig)
    print("post", num, name)

def style(ax, s):
    for sp in ax.spines.values(): sp.set_visible(False)
    ax.tick_params(length=0, pad=8)
    for lab in ax.get_xticklabels() + ax.get_yticklabels():
        lab.set_fontfamily(MONO); lab.set_fontsize(px(16 * s)); lab.set_color(INK2)

# ---------------------------------------------------------------- 1. three lines
def lines(fig, rect, s):
    L = 70 * s / (fig.get_size_inches()[0] * DPI)
    R = 120 * s / (fig.get_size_inches()[0] * DPI)
    ax = fig.add_axes([rect[0] + L, rect[1], rect[2] - L - R, rect[3]], facecolor=BG)
    d = yr[yr.year >= 1950]
    ser = [("median_all", MUTED, "all films"), ("median_watched", VIOLET, "films people watch"), ("hits_5y", ORANGE, "the hits")]
    for col, c, _ in ser:
        ax.plot(d.year, d[col], color=c, linewidth=3.2 * s, solid_capstyle="round", zorder=3)
        v = d[col].iloc[-1]
        ax.text(2026.5, v, f"{v:.0f} min", va="center", ha="left", fontfamily=SANS, fontweight="bold",
                fontsize=px(20 * s), color=c if c != MUTED else INK2)
    ax.set_xlim(1948, 2025.5); ax.set_ylim(80, 135)
    ax.set_xticks([1950, 1970, 1990, 2010, 2025]); ax.set_yticks([80, 90, 100, 110, 120, 130])
    ax.set_yticklabels([f"{t}" for t in [80, 90, 100, 110, 120, 130]])
    ax.grid(axis="y", color=GRID, linewidth=0.6, zorder=0)
    style(ax, s)

w19, w25 = yr.set_index("year").loc[2019, "median_watched"], yr.set_index("year").loc[2025, "median_watched"]
post("movies_are_longer", 1, "why is every movie so long now?",
     f"not every movie: the typical film still runs about 90 minutes. but the films people actually watch "
     f"went from {w19:.0f} minutes in 2019 to {w25:.0f} in 2025, and the hits run over two hours.",
     lines,
     "each line is the median length of that year's films: half run longer, half shorter. all films = every "
     "feature film on imdb. films people watch = at least 1,000 ratings on imdb. the hits = the 25 most-rated "
     "films of each year (average of the last 5 years, because 25 films jump around a lot).",
     legend=[("all films", MUTED), ("films people watch", VIOLET), ("the hits", ORANGE)])

# ---------------------------------------------------------------- 2. share over two hours, by decade
dec = yr[yr.year >= 1950].assign(dec=lambda x: (x.year // 10) * 10).groupby("dec")[["share_over_120_hits", "share_over_120_watched"]].mean()
def decades(fig, rect, s):
    ax = fig.add_axes(rect, facecolor=BG)
    x = range(len(dec)); bw = 0.38
    ax.bar([i - bw / 2 for i in x], dec.share_over_120_hits * 100, width=bw, color=ORANGE, zorder=2)
    ax.bar([i + bw / 2 for i in x], dec.share_over_120_watched * 100, width=bw, color=VIOLET, zorder=2)
    for i, (h, w) in enumerate(zip(dec.share_over_120_hits, dec.share_over_120_watched)):
        ax.text(i - bw / 2, h * 100 + 1.2, f"{h*100:.0f}%", ha="center", va="bottom", fontfamily=SANS, fontweight="bold", fontsize=px(17 * s), color=INK)
        ax.text(i + bw / 2, w * 100 + 1.2, f"{w*100:.0f}%", ha="center", va="bottom", fontfamily=SANS, fontsize=px(17 * s), color=INK)
    ax.set_xticks(list(x)); ax.set_xticklabels([f"{d}s" if d < 2020 else "2020-25" for d in dec.index])
    ax.set_ylim(0, 70); ax.set_yticks([0, 20, 40, 60]); ax.set_yticklabels(["0%", "20%", "40%", "60%"])
    ax.grid(axis="y", color=GRID, linewidth=0.6, zorder=0)
    style(ax, s)
h80, h20 = dec.loc[1980, "share_over_120_hits"], dec.loc[2020, "share_over_120_hits"]
post("over_two_hours", 2, "the two-hour blockbuster is the new normal",
     f"in the 1980s, {h80*100:.0f}% of the year's hits ran over two hours. in the 2020s it's {h20*100:.0f}%.",
     decades,
     "each bar is the share of films longer than 120 minutes, averaged over the decade. orange = the 25 most-rated "
     "films of each year. violet = all films with at least 1,000 imdb ratings. 2020-25 is six years, "
     "not a full decade.",
     legend=[("the hits", ORANGE), ("films people watch", VIOLET)])

# ---------------------------------------------------------------- 3. genres, 1990s vs 2020-25
g = gen.assign(diff=gen.median_2020_25 - gen.median_1990s).sort_values("diff")
def dumbbell(fig, rect, s):
    L = 150 * s / (fig.get_size_inches()[0] * DPI)
    ax = fig.add_axes([rect[0] + L, rect[1], rect[2] - L, rect[3]], facecolor=BG)
    for i, r in enumerate(g.itertuples()):
        ax.plot([r.median_1990s, r.median_2020_25], [i, i], color=GRID, linewidth=3 * s, zorder=1)
        ax.scatter([r.median_1990s], [i], s=(13 * s) ** 2, color=VIOLET, zorder=3, linewidths=0)
        ax.scatter([r.median_2020_25], [i], s=(13 * s) ** 2, color=ORANGE, zorder=3, linewidths=0)
        lab = f"+{r.diff:.0f}" if r.diff > 0 else ("±0" if r.diff == 0 else f"{r.diff:.0f}")
        ax.text(max(r.median_1990s, r.median_2020_25) + 1.6, i, lab, va="center", ha="left", fontfamily=SANS,
                fontweight="bold", fontsize=px(17 * s), color=INK)
    ax.set_yticks(range(len(g))); ax.set_yticklabels([x.lower() for x in g.genre])
    ax.set_xlim(80, 125); ax.set_xticks([80, 90, 100, 110, 120]); ax.set_xticklabels(["80 min", "90", "100", "110", "120"])
    ax.set_ylim(-0.6, len(g) - 0.4)
    ax.grid(axis="x", color=GRID, linewidth=0.6, zorder=0)
    style(ax, s)
    for lab in ax.get_yticklabels(): lab.set_fontfamily(SANS); lab.set_fontsize(px(18 * s)); lab.set_color(INK)
top3 = g.sort_values("diff", ascending=False).head(3)
post("by_genre", 3, "family and action films grew the most",
     f"median length, 1990s vs 2020-25. {top3.genre.iloc[0].lower()} +{top3['diff'].iloc[0]:.0f} min, "
     f"{top3.genre.iloc[1].lower()} +{top3['diff'].iloc[1]:.0f}, {top3.genre.iloc[2].lower()} +{top3['diff'].iloc[2]:.0f}. "
     "horror barely moved.",
     dumbbell,
     "each row is a genre. violet dot = median length in the 1990s, orange dot = in 2020-25; the number is the "
     "change in minutes. films with at least 1,000 imdb ratings. a film with several genres counts in each one.",
     legend=[("1990s", VIOLET), ("2020-25", ORANGE)])

# ---------------------------------------------------------------- 4. method
def method(fig, rect, s):
    W, H = fig.get_size_inches() * DPI
    x0, y0, w, h = rect
    steps = [
        "we downloaded imdb's public list of every film: release year, length and genres, plus the number of ratings.",
        "we kept feature films from 1930 to 2025 between 40 and 300 minutes (shorts, adult titles and errors out).",
        "three groups: all films; films people watch (at least 1,000 ratings); the hits (25 most-rated films of each year).",
        "we use the median, not the average, so one 4-hour epic does not move the line.",
        "a regression on 1980-2025 says films people watch add about 1.5 minutes per decade, 1.7 if we compare films of the same genre.",
    ]
    cols = [ORANGE, VIOLET, INK, ORANGE, VIOLET]
    y = y0 + h - 6 / H
    for i, t in enumerate(steps):
        tw = wrap(t.lower(), int(64 / s)); n = tw.count("\n") + 1; r = 22 * s
        fig.text(x0 + r / W, y - r / H, "●", ha="center", va="center", fontsize=px(62 * s), color=cols[i], fontfamily="DejaVu Sans")
        fig.text(x0 + r / W, y - r / H, str(i + 1), ha="center", va="center", fontsize=px(22 * s), color=BG, fontfamily=MONO, fontweight="bold")
        fig.text(x0 + 64 * s / W, y - 2 / H, tw, ha="left", va="top", fontfamily=SANS, fontsize=px(24 * s), color=INK, linespacing=1.3)
        y -= (max(n * 24 * s * 1.45, 46 * s) + 24 * s) / H

post("how_we_did_it", 4, "how we did it", "five steps, zero formulas.", method,
     "careful with the last few years: a new film needs time to reach 1,000 ratings, and the big ones get there "
     "first. that can make recent years look a bit longer. the all-films line, which has no such filter, stays flat.")
