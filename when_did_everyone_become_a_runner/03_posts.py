"""
when did everyone become a runner? -- step 3: instagram posts
reads agg_trends_sports_year.csv, agg_trends_clubs_year.csv, agg_london_ballot.csv (from 02_analysis.py)
writes posts_4x5/*.png (1080x1350) and posts_1x1/*.png (1080x1080)
run: python 03_posts.py   (needs matplotlib, pandas; set FONT_DIR to a folder with Inter + JetBrains Mono)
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

FORMATS = {"4x5": (1080, 1350), "1x1": (1080, 1080)}
DPI = 100
def px(v): return v * 72 / DPI
def wrap(t, width): return "\n".join(textwrap.wrap(t, width))
SOURCE = "data: google trends, worldwide web searches, monthly 2004-2026 (dec 2026 partial), yearly averages. downloaded 14 dec 2026."

def post(name, num, title, subtitle, draw, note, legend=None, source=None):
    src_txt = source or SOURCE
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
        src = wrap(src_txt, int(92 / s))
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


sp = pd.read_csv(HERE / "agg_trends_sports_year.csv").set_index("year")
cl = pd.read_csv(HERE / "agg_trends_clubs_year.csv").set_index("year")
lb = pd.read_csv(HERE / "agg_london_ballot.csv")

# ---------------------------------------------------------------- 1. running vs other sports
def label_pos(df, cols, gap):
    """nudge end labels apart so they don't overlap"""
    v = sorted(((df[c].iloc[-1], c) for c in cols))
    out, last = {}, -1e9
    for val, c in v:
        val = max(val, last + gap); out[c] = val; last = val
    return out

def sports(fig, rect, s):
    ax = fig.add_axes([rect[0] + 40 / 1080, rect[1], rect[2] - 190 / 1080, rect[3]], facecolor=BG)
    ser = [("running", "running", ORANGE, 5, True), ("yoga", "yoga", VIOLET, 3, False),
           ("pilates", "pilates", INK, 2.2, False), ("padel", "padel", MUTED, 2.2, False),
           ("crossfit", "crossfit", MUTED, 2.2, False)]
    pos = label_pos(sp, [c for c, *_ in ser], 5.5)
    for col, lab, colr, lw, bold in ser:
        ax.plot(sp.index, sp[col], color=colr, linewidth=lw * s, zorder=3 if bold else 2, solid_capstyle="round")
        ax.scatter([sp.index[-1]], [sp[col].iloc[-1]], s=(9 * s) ** 2, color=colr, zorder=4, linewidths=0)
        ax.text(sp.index[-1] + 0.6, pos[col], f"{lab} {sp[col].iloc[-1]:.0f}", va="center", ha="left",
                fontfamily=SANS, fontweight="bold" if bold else "normal", fontsize=px(18 * s),
                color=colr if colr != MUTED else INK2, clip_on=False)
    for yr, txt, dy in ((2017, "2017: 54", 6), (2021, "pandemic\ndip: 40", -16)):
        v = sp.loc[yr, "running"]
        ax.annotate(txt, (yr, v), (yr, v + dy), ha="center", va="bottom" if dy > 0 else "top",
                    fontfamily=MONO, fontsize=px(15 * s), color=INK2,
                    arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))
    ax.set_xlim(2003.6, 2026.4); ax.set_ylim(0, 85); ax.set_yticks([0, 20, 40, 60, 80])
    ax.set_xticks([2004, 2008, 2012, 2016, 2020, 2026])
    ax.grid(axis="y", color=GRID, linewidth=0.6, zorder=0)
    style(ax, s)

post("searches_for_running", 1, "when did everyone become a runner?",
     f"worldwide google searches for 'running' hit a 20-year high: {sp.loc[2025,'running']:.0f} in 2025 and "
     f"{sp.loc[2026,'running']:.0f} in 2026, up from {sp.loc[2004,'running']:.0f} in 2004. yoga peaked back in 2017.",
     sports,
     "google doesn't tell us how many searches there are, only a 0-100 index: 100 is the busiest month for any "
     "word in this comparison (april 2026, 'running'). each line is that index averaged over the year. "
     "2026 runs to mid-december and includes an unusual spring peak that also shows up in searches for running shoes.")

# ---------------------------------------------------------------- 2. run clubs
def clubs(fig, rect, s):
    ax = fig.add_axes([rect[0] + 40 / 1080, rect[1], rect[2] - 230 / 1080, rect[3]], facecolor=BG)
    d = cl.loc[2010:]
    ser = [("run club", "'run club'", ORANGE, 5, True), ("running club", "'running club'", VIOLET, 3, False),
           ("parkrun", "'parkrun'", MUTED, 2.4, False)]
    pos = label_pos(d, [c for c, *_ in ser], 6)
    for col, lab, colr, lw, bold in ser:
        ax.plot(d.index, d[col], color=colr, linewidth=lw * s, zorder=3 if bold else 2, solid_capstyle="round")
        ax.scatter([d.index[-1]], [d[col].iloc[-1]], s=(9 * s) ** 2, color=colr, zorder=4, linewidths=0)
        ax.text(d.index[-1] + 0.4, pos[col], f"{lab} {d[col].iloc[-1]:.0f}", va="center", ha="left",
                fontfamily=SANS, fontweight="bold" if bold else "normal", fontsize=px(18 * s),
                color=colr if colr != MUTED else INK2, clip_on=False)
    v = d.loc[2023, "run club"]
    ax.annotate(f"2023: {v:.0f}", (2023, v), (2023, v - 12), ha="center", va="top", fontfamily=MONO,
                fontsize=px(15 * s), color=INK2, arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))
    ax.set_xlim(2009.7, 2026.3); ax.set_ylim(0, 85); ax.set_yticks([0, 20, 40, 60, 80])
    ax.set_xticks([2010, 2014, 2018, 2022, 2026])
    ax.grid(axis="y", color=GRID, linewidth=0.6, zorder=0)
    style(ax, s)

post("run_clubs", 2, "run clubs are having a moment",
     f"searches for 'run club' more than tripled in three years: from {cl.loc[2023,'run club']:.0f} in 2023 "
     f"to {cl.loc[2026,'run club']:.0f} in 2026. for most of the 2010s they barely moved.",
     clubs,
     "same 0-100 google index as before, but a separate comparison: 100 is the busiest month for any of these three "
     "searches. parkrun (a free 5k held every saturday in parks) fell to almost nothing in 2020 when its events "
     "stopped, and has been back near its old level since 2023.",
     legend=[("run club", ORANGE), ("running club", VIOLET), ("parkrun", MUTED)])

# ---------------------------------------------------------------- 3. london marathon ballot
def ballot(fig, rect, s):
    ax = fig.add_axes([rect[0] + 70 / 1080, rect[1], rect[2] - 70 / 1080, rect[3]], facecolor=BG)
    yrs = list(range(2011, 2028))
    d = lb.set_index("race_year")
    for i, y in enumerate(yrs):
        if y in d.index:
            v = d.loc[y, "applications"] / 1e6
            colr = ORANGE if y == 2027 else VIOLET
            ax.bar(i, v, color=colr, width=0.7, zorder=2)
            if y in (2011, 2016, 2018, 2020, 2024, 2025, 2026, 2027):
                lab = f"{v:.2f}m" if v >= 1 else f"{v*1000:.0f}k"
                ax.text(i, v + 0.025, lab, ha="center", va="bottom", fontfamily=SANS, fontweight="bold",
                        fontsize=px(14.5 * s), color=INK)
        else:
            ax.text(i, 0.03, "–", ha="center", va="bottom", fontfamily=MONO, fontsize=px(16 * s), color=MUTED)
    ax.text(yrs.index(2022), 0.16, "pandemic:\nno comparable\nballot figure", ha="center", va="bottom",
            fontfamily=MONO, fontsize=px(13 * s), color=INK2, linespacing=1.3)
    ax.set_xticks(range(len(yrs))); ax.set_xticklabels([f"'{str(y)[2:]}" for y in yrs])
    ax.set_ylim(0, 1.45); ax.set_yticks([0, 0.5, 1.0]); ax.set_yticklabels(["0", "0.5m", "1m"])
    ax.grid(axis="y", color=GRID, linewidth=0.6, zorder=0)
    style(ax, s)
    for t in ax.get_xticklabels(): t.set_fontsize(px(14 * s))

l = lb.set_index("race_year").applications
post("london_marathon_ballot", 3, "1.3 million people want to run london",
     f"applications for the london marathon ballot went from {l[2011]/1e3:.0f}k (2011 race) to {l[2027]/1e6:.2f} million "
     f"(2027 race): {l[2027]/l[2011]:.0f} times more. about 60,000 people actually finish it.",
     ballot,
     "each bar is the number of people who entered the public ballot (a lottery for a place) for that year's race. "
     "years are race years: the ballot opens about a year before. 2011-2017 are rounded figures; "
     "2018 onwards are the organisers' exact counts.",
     source="data: london marathon events press releases (2018-2027 races), marathonballot.com (2011-2017, rounded). "
            "finishers: 59,830 in 2026. collected 14 dec 2026.")

# ---------------------------------------------------------------- 4. method
def method(fig, rect, s):
    W, H = fig.get_size_inches() * DPI
    x0, y0, w, h = rect
    steps = [
        "we used google trends: it shows how popular a search is compared with other searches, worldwide, month by month since 2004.",
        "it never gives raw counts. 100 = the busiest month in each comparison; everything else is relative to that.",
        "we averaged the months into years so one viral week doesn't decide the story.",
        "searches are interest, not exercise. so we checked a hard number too: how many people enter the london marathon ballot.",
        "both point the same way: interest in running is at a record, and it has been climbing every year since 2021.",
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
     "more people searching for running doesn't prove more people run, and london is just one race. "
     "but searches, clubs and ballots all rising at once is hard to explain any other way.",
     source="data: google trends (downloaded 14 dec 2026); london marathon events; marathonballot.com.")
