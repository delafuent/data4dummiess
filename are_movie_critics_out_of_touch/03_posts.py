"""
are movie critics out of touch? -- step 3: instagram posts
reads agg_relation.csv, agg_genre.csv, agg_decade.csv, top_disagreements.csv (from 02_analysis.py / summary.txt)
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

rel = pd.read_csv(HERE / "agg_relation.csv")
gen = pd.read_csv(HERE / "agg_genre.csv")
dec = pd.read_csv(HERE / "agg_decade.csv")
top = pd.read_csv(HERE / "top_disagreements.csv")
N_FILMS, CORR, MED_IMDB, MED_META, MED_GAP = 10236, 0.713, 66, 60, 6   # from summary.txt
SH_AUD, SH_CRIT, SH_CLOSE = 0.403, 0.111, 0.486

FORMATS = {"4x5": (1080, 1350), "1x1": (1080, 1080)}
DPI = 100
def px(v): return v * 72 / DPI
def wrap(t, width): return "\n".join(textwrap.wrap(t, width))
SOURCE = ("data: audience = imdb rating (imdb non-commercial datasets); critics = metascore from metacritic, "
          "as recorded on wikidata (cc0). both read 14 dec 2026. 10,236 feature films (1930-2025) with both scores "
          "and at least 1,000 imdb ratings.")

def post(name, num, title, subtitle, draw, note, legend=None, source=None):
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
        src = wrap(source or SOURCE, int(92 / s))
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


# ---------------------------------------------------------------- 1. do they agree?
def relation(fig, rect, s):
    L = 70 * s / (fig.get_size_inches()[0] * DPI)
    ax = fig.add_axes([rect[0] + L, rect[1] + 40 / (fig.get_size_inches()[1] * DPI), rect[2] - L, rect[3] - 40 / (fig.get_size_inches()[1] * DPI)], facecolor=BG)
    x = rel.mbin + 5
    ax.plot([10, 100], [10, 100], color=MUTED, linewidth=2 * s, linestyle=(0, (4, 4)), zorder=1)
    ax.text(88, 95, "perfect agreement", fontfamily=MONO, fontsize=px(15 * s), color=INK2, ha="right", va="center")
    ax.fill_between(x, rel.p25, rel.p75, color=VIOLET, alpha=0.18, linewidth=0, zorder=2)
    ax.plot(x, rel["median"], color=VIOLET, linewidth=3.4 * s, marker="o", markersize=9 * s, zorder=3)
    for xi, yi in zip(x, rel["median"]):
        ax.text(xi, yi + 3.2, f"{yi/10:.1f}", ha="center", va="bottom", fontfamily=SANS, fontweight="bold", fontsize=px(17 * s), color=INK)
    ax.set_xlim(10, 100); ax.set_ylim(10, 100)
    ax.set_xticks([15, 25, 35, 45, 55, 65, 75, 85, 95]); ax.set_xticklabels(["10s", "20s", "30s", "40s", "50s", "60s", "70s", "80s", "90s"])
    ax.set_yticks([20, 40, 60, 80, 100]); ax.set_yticklabels(["2", "4", "6", "8", "10"])
    ax.grid(axis="y", color=GRID, linewidth=0.6, zorder=0)
    style(ax, s)
    ax.set_xlabel("critics: metascore (out of 100)", fontfamily=MONO, fontsize=px(16 * s), color=INK2, labelpad=10)
    ax.set_ylabel("audience: imdb rating (out of 10)", fontfamily=MONO, fontsize=px(16 * s), color=INK2, labelpad=10)

post("do_they_agree", 1, "are movie critics out of touch?",
     "mostly no: when critics like a film, audiences usually like it too. but audiences grade more gently: "
     "critics use the whole scale, audiences mostly land between 5 and 8.",
     relation,
     "we group films by their critic score (metascore 10s, 20s ... 90s). the dot is the typical imdb rating of each "
     "group, and the shaded band is where the middle half of films fall. if critics and audiences agreed exactly, "
     "the line would follow the dashed diagonal. it rises, but much more gently.",
     legend=[("typical imdb rating", VIOLET), ("middle half of films", "#C9C2E8")])

# ---------------------------------------------------------------- 2. by genre
g = gen.sort_values("median_gap")
def genre_bars(fig, rect, s):
    L = 150 * s / (fig.get_size_inches()[0] * DPI)
    ax = fig.add_axes([rect[0] + L, rect[1], rect[2] - L, rect[3]], facecolor=BG)
    cols = [ORANGE if v > 0 else VIOLET for v in g.median_gap]
    ax.barh(range(len(g)), g.median_gap, color=cols, height=0.62, zorder=2)
    for i, v in enumerate(g.median_gap):
        lab = f"+{v:.0f}" if v > 0 else f"{v:.0f}"
        ax.text(v + (0.25 if v >= 0 else -0.25), i, lab, va="center", ha="left" if v >= 0 else "right",
                fontfamily=SANS, fontweight="bold", fontsize=px(17 * s), color=INK)
    ax.axvline(0, color=INK2, linewidth=1)
    ax.set_yticks(range(len(g))); ax.set_yticklabels([x.lower() for x in g.genre])
    ax.set_xlim(-2.5, 13); ax.set_xticks([0, 4, 8, 12]); ax.set_xticklabels(["0", "+4", "+8", "+12"])
    ax.set_ylim(-0.6, len(g) - 0.4)
    ax.grid(axis="x", color=GRID, linewidth=0.6, zorder=0)
    style(ax, s)
    for lab in ax.get_yticklabels(): lab.set_fontfamily(SANS); lab.set_fontsize(px(18 * s)); lab.set_color(INK)
a = gen.set_index("genre")
post("by_genre", 2, "action is where they disagree most",
     f"on a typical action film, the audience score is {a.loc['Action','median_gap']:.0f} points above the critics' "
     f"(out of 100). on documentaries they basically agree.",
     genre_bars,
     "each bar is the typical gap for that genre: imdb rating x 10 minus metascore. +11 means audiences give "
     "11 more points out of 100 than critics. a film with several genres counts in each one.",
     legend=[("critics higher", VIOLET), ("audiences higher", ORANGE)])

# ---------------------------------------------------------------- 3. by decade
def decade_bars(fig, rect, s):
    ax = fig.add_axes(rect, facecolor=BG)
    x = range(len(dec))
    cols = [VIOLET if v < 0 else ORANGE for v in dec.median_gap]
    ax.bar(list(x), dec.median_gap, color=cols, width=0.62, zorder=2)
    for i, v in enumerate(dec.median_gap):
        lab = f"+{v:g}" if v > 0 else f"{v:g}"
        ax.text(i, v + (0.5 if v >= 0 else -0.5), lab, ha="center", va="bottom" if v >= 0 else "top",
                fontfamily=SANS, fontweight="bold", fontsize=px(17 * s), color=INK)
    ax.axhline(0, color=INK2, linewidth=1)
    ax.set_xticks(list(x)); ax.set_xticklabels([f"{d}s" for d in dec.year])
    ax.set_ylim(-14, 12); ax.set_yticks([-10, -5, 0, 5, 10]); ax.set_yticklabels(["-10", "-5", "0", "+5", "+10"])
    ax.grid(axis="y", color=GRID, linewidth=0.6, zorder=0)
    style(ax, s)
    for lab in ax.get_xticklabels(): lab.set_fontsize(px(14 * s))
post("by_decade", 3, "critics love the classics more than we do",
     "for films from before the 1960s, critics score higher than audiences. from the 1980s to the 2010s, audiences "
     "score higher. for 2020s films the gap is almost gone.",
     decade_bars,
     "each bar is the typical gap for films released in that decade: imdb rating x 10 minus metascore. "
     "violet = critics higher, orange = audiences higher. careful with old films: only the famous ones "
     "have a metascore (from reviews of re-releases), so the 1930s-50s bars are about classics, not typical films.",
     legend=[("critics higher", VIOLET), ("audiences higher", ORANGE)])

# ---------------------------------------------------------------- 4. biggest disagreements
POSTERS = HERE / "posters"   # not in the repo: posters belong to their studios (see README)
def poster_file(title):
    slug = "".join(ch if ch.isalnum() else "_" for ch in title.lower()).strip("_")
    for ext in (".jpg", ".jpeg", ".png", ".webp"):
        p = POSTERS / (slug + ext)
        if p.exists(): return p
    return None

def show_poster(fig, title, x, y, w, h):
    """draw the poster (fit to a 2:3 box, centre-cropped) with its top-left corner at figure coords (x, y)"""
    ax = fig.add_axes([x, y - h, w, h]); ax.set_axis_off()
    p = poster_file(title)
    if p is None:
        ax.add_patch(plt.Rectangle((0, 0), 1, 1, color=GRID, transform=ax.transAxes))
        return
    from PIL import Image
    im = Image.open(p).convert("RGB")
    W0, H0 = im.size; target = 2 / 3
    if W0 / H0 > target:
        nw = int(H0 * target); im = im.crop(((W0 - nw) // 2, 0, (W0 - nw) // 2 + nw, H0))
    else:
        nh = int(W0 / target); im = im.crop((0, (H0 - nh) // 2, W0, (H0 - nh) // 2 + nh))
    ax.imshow(im, aspect="auto", interpolation="lanczos")

def table(fig, rect, s):
    W, H = fig.get_size_inches() * DPI
    x0, y0, w, h = rect
    y = y0 + h
    blocks = [("audiences loved it, critics didn't", ORANGE, top[top.side == "audience"].head(5)),
              ("critics loved it, audiences didn't", VIOLET, top[(top.side == "critics") & (top.title != "Snow White")].head(5))]
    row = min(72 * s, (h * H - 2 * 68 * s - 22 * s) / 10)   # row height in px, fits the space
    ph = row - 8 * s      # poster height in px
    pw = ph * 2 / 3
    tx = x0 + (pw + 18 * s) / W
    for head, col, d in blocks:
        fig.text(x0, y, head, ha="left", va="top", fontfamily=SANS, fontweight="bold", fontsize=px(24 * s), color=col)
        y -= 42 * s / H
        fig.text(x0 + w * 0.74, y, "imdb", ha="right", va="top", fontfamily=MONO, fontsize=px(15 * s), color=INK2)
        fig.text(x0 + w, y, "metascore", ha="right", va="top", fontfamily=MONO, fontsize=px(15 * s), color=INK2)
        y -= 26 * s / H
        for r in d.itertuples():
            show_poster(fig, r.title, x0, y, pw / W, ph / H)
            mid = y - ph / 2 / H
            fig.text(tx, mid, f"{r.title.lower()} ({r.year})", ha="left", va="center", fontfamily=SANS, fontsize=px(22 * s), color=INK)
            fig.text(x0 + w * 0.74, mid, f"{r.imdb_rating:.1f}", ha="right", va="center", fontfamily=SANS, fontweight="bold", fontsize=px(22 * s), color=INK)
            fig.text(x0 + w, mid, f"{r.metascore:.0f}", ha="right", va="center", fontfamily=SANS, fontweight="bold", fontsize=px(22 * s), color=INK)
            y -= row / H
        y -= 22 * s / H
post("biggest_disagreements", 4, "the biggest disagreements",
     "among films with at least 100,000 imdb ratings.",
     table,
     "imdb is out of 10, metascore out of 100: multiply imdb by 10 to compare. we left out snow white (2025): "
     "its 2.2 on imdb came with a wave of protest ratings, so it says more about that than about taste.",
     source=SOURCE.replace("10,236 feature films (1930-2025) with both scores and at least 1,000 imdb ratings.", "posters: (c) their studios and distributors, shown small for commentary."))

# ---------------------------------------------------------------- 5. method
def method(fig, rect, s):
    W, H = fig.get_size_inches() * DPI
    x0, y0, w, h = rect
    steps = [
        "audience = the imdb rating (out of 10) from imdb's public datasets. critics = the metascore (out of 100), the average of professional reviews collected by metacritic.",
        "metacritic has no public data, so we did not scrape it: we took the metascores that wikidata, the open database behind wikipedia, records for each film.",
        "we kept feature films from 1930-2025 with at least 1,000 imdb ratings and a metascore: 10,236 films.",
        f"gap = imdb x 10 - metascore. typical film: imdb {MED_IMDB/10:.1f}, metascore {MED_META}. audiences are 10+ points kinder on {SH_AUD*100:.0f}% of films, critics on {SH_CRIT*100:.0f}%.",
        f"the two scores move together (correlation {CORR:.2f}; 1 would be perfect). rotten tomatoes' critic score agrees closely with the metascore (0.89).",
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
     "a gap is not a verdict on who is right. critics watch everything and use the whole scale; imdb voters "
     "choose what they watch, and mostly rate films they expected to enjoy.")
