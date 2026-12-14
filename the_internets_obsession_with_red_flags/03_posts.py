"""
the internet's obsession with red flags -- step 3: instagram posts
reads agg_trends_year.csv, agg_ngram_year.csv, agg_reddit_year.csv (from 02_analysis.py)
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


ty = pd.read_csv(HERE / "agg_trends_year.csv").set_index("year")
ng = pd.read_csv(HERE / "agg_ngram_year.csv").set_index("year")
rd = pd.read_csv(HERE / "agg_reddit_year.csv")
rd = rd[rd.subreddit == "datingoverthirty"].set_index("year")

def label_pos(vals, gap):
    """vals: {key: y}; nudge end labels apart so they don't overlap"""
    out, last = {}, -1e9
    for k, v in sorted(vals.items(), key=lambda kv: kv[1]):
        v = max(v, last + gap); out[k] = v; last = v
    return out

def lines(df, ser, xlim, ylim, yticks, xticks, gap, right=190, notes=(), yfmt=None):
    def draw(fig, rect, s):
        ax = fig.add_axes([rect[0] + 40 / 1080, rect[1], rect[2] - right / 1080, rect[3]], facecolor=BG)
        pos = label_pos({c: df[c].iloc[-1] for c, *_ in ser}, gap)
        for col, lab, colr, lw, bold in ser:
            ax.plot(df.index, df[col], color=colr, linewidth=lw * s, zorder=3 if bold else 2, solid_capstyle="round")
            ax.scatter([df.index[-1]], [df[col].iloc[-1]], s=(9 * s) ** 2, color=colr, zorder=4, linewidths=0)
            ax.text(df.index[-1] + (xlim[1] - xlim[0]) * 0.025, pos[col], f"{lab} {df[col].iloc[-1]:.0f}", va="center",
                    ha="left", fontfamily=SANS, fontweight="bold" if bold else "normal", fontsize=px(18 * s),
                    color=colr if colr != MUTED else INK2, clip_on=False)
        for x, y, txt, dy in notes:
            ax.annotate(txt, (x, y), (x, y + dy), ha="center", va="bottom" if dy > 0 else "top", fontfamily=MONO,
                        fontsize=px(15 * s), color=INK2, arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))
        ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.set_yticks(yticks); ax.set_xticks(xticks)
        if yfmt: ax.set_yticklabels([yfmt(v) for v in yticks])
        ax.grid(axis="y", color=GRID, linewidth=0.6, zorder=0)
        style(ax, s)
    return draw

# ---------------------------------------------------------------- 1. red flag searches
post("red_flag_searches", 1, "everything is a red flag now",
     f"worldwide google searches for 'red flag' more than doubled since 2019, from {ty.loc[2019,'red flag']:.0f} to "
     f"{ty.loc[2026,'red flag']:.0f}. its opposite, 'green flag', is catching on too.",
     lines(ty, [("red flag", "red flag", ORANGE, 5, True), ("green flag", "green flag", VIOLET, 3, False)],
           (2003.6, 2026.4), (0, 85), [0, 20, 40, 60, 80], [2004, 2008, 2012, 2016, 2020, 2026], 6,
           notes=[(2019, ty.loc[2019, "red flag"], f"2019: {ty.loc[2019,'red flag']:.0f}", 14)]),
     "google gives a 0-100 index, not a count: 100 is the busiest month for any word in this comparison "
     "(february and june 2026, 'red flag'). each line is that index averaged over the year; 2026 runs to mid-december. "
     "'red flag' also covers other meanings (fire warnings, gun laws), which is why it never starts at zero.")

# ---------------------------------------------------------------- 2. the vocabulary
post("the_vocabulary", 2, "gaslighting had its moment",
     f"searches for 'gaslighting' peaked in {int(ty.gaslighting.idxmax())} and have halved since. "
     f"'love bombing' (smothering someone with attention early on) barely existed before 2020.",
     lines(ty.loc[2010:], [("gaslighting", "gaslighting", ORANGE, 5, True), ("love bombing", "love bombing", VIOLET, 3, False),
                           ("toxic relationship", "toxic relationship", MUTED, 2.4, False)],
           (2009.7, 2026.3), (0, 55), [0, 10, 20, 30, 40, 50], [2010, 2014, 2018, 2022, 2026], 4.5, right=280,
           notes=[(2022, ty.loc[2022, "gaslighting"], f"2022: {ty.loc[2022,'gaslighting']:.0f}", 3)]),
     "same google comparison as the red flag chart, so the numbers can be compared: 'red flag' averaged "
     f"{ty.loc[2026,'red flag']:.0f} in 2026. merriam-webster made 'gaslighting' its word of the year in 2022.",
     legend=[("gaslighting", ORANGE), ("love bombing", VIOLET), ("toxic relationship", MUTED)])

# ---------------------------------------------------------------- 3. books
post("red_flag_in_books", 3, "a red flag used to mean something else",
     f"in english books, 'red flag' is now more common than ever: {ng.loc[2022,'red flag']:.0f} times per billion words in 2022, "
     f"above the {ng.loc[1919,'red flag']:.0f} of 1919, a year of revolutions and red banners.",
     lines(ng, [("red flag", "red flag", ORANGE, 4, True), ("gaslighting", "gaslighting", VIOLET, 3, False)],
           (1898, 2024), (0, 800), [0, 200, 400, 600, 800], [1900, 1925, 1950, 1975, 2000, 2022], 60,
           notes=[(1919, ng.loc[1919, "red flag"], "1919", 50), (1983, ng.loc[1983, "red flag"], "1983: low", -60)]),
     "google books counts how often a phrase appears in the books it has scanned each year (until 2022), "
     "per billion words. it doesn't know the meaning: the 1919 peak most likely comes from the political banner, the recent "
     "rise from 'warning sign', at work and in dating.",
     source="data: google books ngram viewer, english corpus (2022 version), no smoothing. downloaded 14 dec 2026.")

# ---------------------------------------------------------------- 4. reddit
def reddit(fig, rect, s):
    ax = fig.add_axes([rect[0] + 60 / 1080, rect[1], rect[2] - 60 / 1080, rect[3]], facecolor=BG)
    d = rd.loc[2014:2025]
    ax.bar(d.index, d.posts_with_red_flag_in_title, color=[ORANGE if y == 2022 else VIOLET for y in d.index], width=0.7, zorder=2)
    for y, v in d.posts_with_red_flag_in_title.items():
        ax.text(y, v + 5, f"{v:.0f}", ha="center", va="bottom", fontfamily=SANS, fontweight="bold", fontsize=px(15 * s), color=INK)
    ax.set_xticks(list(d.index)); ax.set_xticklabels([f"'{str(y)[2:]}" for y in d.index])
    ax.set_ylim(0, 320); ax.set_yticks([0, 100, 200, 300])
    ax.grid(axis="y", color=GRID, linewidth=0.6, zorder=0)
    style(ax, s)

post("on_reddit", 4, "1 in 100 posts in a dating forum is about a red flag",
     f"in r/datingoverthirty, posts with 'red flag' in the title went from none before 2016 to {rd.loc[2022,'posts_with_red_flag_in_title']:.0f} in 2022. "
     f"since 2021 they are about {rd.loc[2021:2025,'pct_of_posts'].mean():.0f}% of everything posted there.",
     reddit,
     "each bar counts the posts with 'red flag' in the title that year. the share is out of all "
     "posts in the forum that year. we could only count this smaller forum: the archive times out on the "
     "biggest ones like r/dating_advice.",
     source="data: reddit, via the arctic shift archive (posts in r/datingoverthirty, 2014-2025). downloaded 14 dec 2026.")

# ---------------------------------------------------------------- 5. method
def method(fig, rect, s):
    W, H = fig.get_size_inches() * DPI
    x0, y0, w, h = rect
    steps = [
        "google trends: how popular a search is worldwide, month by month since 2004, as a 0-100 index. we averaged months into years.",
        "google books: how often a phrase appears in english books each year since 1900, per billion words.",
        "reddit: we counted posts with 'red flag' in the title in a dating forum, using a public archive of reddit.",
        "none of these sources knows what a word means: 'red flag' can be a fire warning, a gun law or a political banner.",
        "but the timing fits: the dating sense took off on reddit first (2016-2019), then in searches (2020-2022).",
    ]
    cols = [ORANGE, VIOLET, INK, ORANGE, VIOLET]
    y = y0 + h - 6 / H
    for i, t in enumerate(steps):
        tw = wrap(t.lower(), int(64 / s)); n = tw.count("\n") + 1; r = 22 * s
        fig.text(x0 + r / W, y - r / H, "●", ha="center", va="center", fontsize=px(62 * s), color=cols[i], fontfamily="DejaVu Sans")
        fig.text(x0 + r / W, y - r / H, str(i + 1), ha="center", va="center", fontsize=px(22 * s), color=BG, fontfamily=MONO, fontweight="bold")
        fig.text(x0 + 64 * s / W, y - 2 / H, tw, ha="left", va="top", fontfamily=SANS, fontsize=px(24 * s), color=INK, linespacing=1.3)
        y -= (max(n * 24 * s * 1.45, 46 * s) + 24 * s) / H

post("how_we_did_it", 5, "how we did it", "five steps, zero formulas.", method,
     "more talk about red flags doesn't mean relationships got worse. more likely, we found a short, shareable "
     "word for 'something here worries me'.",
     source="data: google trends; google books ngram viewer; reddit via arctic shift. downloaded 14 dec 2026.")
