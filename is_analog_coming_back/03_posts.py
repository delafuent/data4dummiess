"""
is analog coming back? -- step 3: instagram posts
reads agg_year.csv and agg_comeback.csv (from 02_analysis.py)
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



SOURCE = ("data: google trends, worldwide web searches, monthly jan 2004 - dec 2026 (dec partial), yearly averages. "
          "downloaded 15 dec 2026.")
Y = pd.read_csv(HERE / "agg_year.csv").set_index("year")
C = pd.read_csv(HERE / "agg_comeback.csv")

def label_pos(vals, gap):
    v = sorted((val, c) for c, val in vals.items())
    out, last = {}, -1e9
    for val, c in v:
        val = max(val, last + gap); out[c] = val; last = val
    return out

def lines(ser, ymax, yticks, gap, right=230, annot=()):
    def draw(fig, rect, s):
        ax = fig.add_axes([rect[0] + 40 / 1080, rect[1], rect[2] - right / 1080, rect[3]], facecolor=BG)
        d = Y.loc[:2026]
        pos = label_pos({c: d[c].iloc[-1] for c, *_ in ser}, gap)
        for col, lab, colr, lw, bold in ser:
            ax.plot(d.index, d[col], color=colr, linewidth=lw * s, zorder=3 if bold else 2, solid_capstyle="round")
            ax.scatter([d.index[-1]], [d[col].iloc[-1]], s=(9 * s) ** 2, color=colr, zorder=4, linewidths=0)
            ax.text(d.index[-1] + 0.6, pos[col], f"{lab} {d[col].iloc[-1]:.0f}", va="center", ha="left",
                    fontfamily=SANS, fontweight="bold" if bold else "normal", fontsize=px(18 * s),
                    color=INK, clip_on=False)
        for col, yr, txt, dy in annot:
            v = d.loc[yr, col]
            ax.annotate(txt, (yr, v), (yr, v + dy), ha="center", va="bottom" if dy > 0 else "top",
                        fontfamily=MONO, fontsize=px(15 * s), color=INK2,
                        arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))
        ax.set_xlim(2003.6, 2026.4); ax.set_ylim(0, ymax); ax.set_yticks(yticks)
        ax.set_xticks([2004, 2008, 2012, 2016, 2020, 2026])
        ax.grid(axis="y", color=GRID, linewidth=0.6, zorder=0)
        style(ax, s)
    return draw

# ---------------------------------------------------------------- 1. cameras
y = Y
post("film_cameras", 1, "film cameras are back in our searches",
     f"worldwide searches for 'film camera' more than doubled from their low in 2013 ({y.loc[2013,'film camera']:.0f}) "
     f"to {y.loc[2025,'film camera']:.0f} in 2025, and hit {y.loc[2026,'film camera']:.0f} in 2026. "
     f"instax went from nothing to almost as searched as polaroid.",
     lines([("polaroid", "polaroid", VIOLET, 3, False), ("instax", "instax", INK, 2.6, False),
            ("film camera", "film camera", ORANGE, 5, True), ("disposable camera", "disposable camera", MUTED, 2.4, False)],
           62, [0, 20, 40, 60], 5.5, right=270,
           annot=[("film camera", 2013, "2013: 8", -5)]),
     "google gives a 0-100 index, not raw searches: 100 is the busiest month for any word in the comparison "
     "(polaroid, october 2022). we average the months of each year. instax is fujifilm's instant camera. "
     "spring 2026 has an odd jump that shows up in many unrelated searches, so read 2026 with care.",
     legend=[("film camera", ORANGE), ("polaroid", VIOLET), ("instax", INK), ("disposable", MUTED)])

# ---------------------------------------------------------------- 2. music
post("vinyl_vs_cassette", 2, "vinyl came back. the cassette, barely.",
     f"searches for 'vinyl record' nearly tripled from their 2011 low ({y.loc[2011,'vinyl record']:.1f}) to "
     f"{y.loc[2025,'vinyl record']:.1f} in 2025. 'record player' doubled. cassettes and walkmans are still "
     f"far below 2004.",
     lines([("vinyl record", "vinyl record", ORANGE, 5, True), ("record player", "record player", VIOLET, 3, False),
            ("walkman", "walkman", INK, 2.4, False), ("cassette tape", "cassette tape", MUTED, 2.4, False)],
           40, [0, 10, 20, 30, 40], 3.2, right=270,
           annot=[("vinyl record", 2011, "2011: 3.4", 6), ("walkman", 2008, "2008: 37", 2.5)]),
     "same 0-100 index as the camera post and on the same scale, so the numbers can be compared across both. "
     "'record player' comes from a separate comparison, rescaled using polaroid as a common reference. "
     "we searched 'vinyl record', not 'vinyl', which also means floors and car wraps.",
     legend=[("vinyl record", ORANGE), ("record player", VIOLET), ("walkman", INK), ("cassette tape", MUTED)])

# ---------------------------------------------------------------- 3. scoreboard
def board(fig, rect, s):
    W, H = fig.get_size_inches() * DPI
    ax = fig.add_axes([rect[0] + 200 / 1080, rect[1], rect[2] - 260 / 1080, rect[3]], facecolor=BG)
    d = C.iloc[::-1].reset_index(drop=True)
    for i, r in d.iterrows():
        now, low = r.y2025_pct_2004, r.low_pct_2004
        colr = ORANGE if now >= 100 else (VIOLET if now >= 40 else MUTED)
        ax.plot([low, now], [i, i], color=colr, linewidth=3 * s, zorder=2, solid_capstyle="round")
        ax.scatter([low], [i], s=(8 * s) ** 2, facecolor=BG, edgecolor=colr, linewidths=2 * s, zorder=3)
        ax.scatter([now], [i], s=(10 * s) ** 2, color=colr, zorder=4, linewidths=0)
        ax.text(-12, i, r.term + ("*" if r.term == "flip phone" else ""), ha="right", va="center", fontfamily=SANS, fontsize=px(18 * s), color=INK,
                fontweight="bold" if now >= 100 else "normal")
        ax.text(max(now, low) + 9, i, f"{now:.0f}%", ha="left", va="center", fontfamily=MONO,
                fontsize=px(16 * s), color=INK, fontweight="bold")
    ax.axvline(100, color=INK2, linewidth=1, linestyle=(0, (3, 3)), zorder=1)
    ax.text(104, len(d) - 0.2, "2004 level", ha="left", va="bottom", fontfamily=MONO, fontsize=px(14 * s), color=INK2)
    ax.set_xlim(0, 340); ax.set_ylim(-0.7, len(d) + 0.4)
    ax.set_xticks([0, 100, 200, 300]); ax.set_xticklabels(["0%", "100%", "200%", "300%"]); ax.set_yticks([])
    ax.grid(axis="x", color=GRID, linewidth=0.6, zorder=0)
    style(ax, s)

post("what_came_back", 3, "what came back, and what didn't",
     "2025 searches compared with 2004. record players, disposable cameras, film cameras and vinyl records are "
     "searched more than 20 years ago. cd players, ipods and dvds never recovered.",
     board,
     "100% = how much each object was searched in 2004. the hollow dot is its lowest year, the full dot is 2025. "
     "*'flip phone' also catches new folding smartphones (galaxy z flip, razr), so part of its jump "
     "isn't nostalgia at all.",
     legend=[("above 2004", ORANGE), ("partly back", VIOLET), ("didn't come back", MUTED)])

# ---------------------------------------------------------------- 4. method
def method(fig, rect, s):
    W, H = fig.get_size_inches() * DPI
    x0, y0, w, h = rect
    steps = [
        "we used google trends: how popular a search is compared with other searches, worldwide, month by month since 2004.",
        "it never gives raw counts. 100 = the busiest month in each comparison of up to five words.",
        "we put polaroid in every comparison, so all the objects could be placed on one common scale.",
        "we averaged the months into years so one viral week (or one christmas) doesn't decide the story.",
        "we compared each object with itself: its 2004 level, its lowest year and 2025.",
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
     "searching for something isn't buying it: some people search 'flip phone' out of curiosity or nostalgia. "
     "searches show interest, worldwide and mostly in english. calculators were left out: people search "
     "'calculator' to use one online.")
