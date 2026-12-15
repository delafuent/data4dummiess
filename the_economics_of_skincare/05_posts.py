"""
the economics of skincare -- step 5: instagram posts
reads agg_category.csv, agg_brand.csv, agg_vitamin_c.csv, agg_ingredients.csv, summary.txt (from 04_analysis.py)
writes posts_4x5/*.png (1080x1350) and posts_1x1/*.png (1080x1080)
run: python 05_posts.py   (needs matplotlib, pandas; set FONT_DIR to a folder with Inter + JetBrains Mono)
"""
import os, textwrap
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
plt.rcParams["text.parse_math"] = False   # prices use $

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

SOURCE = ("data: public catalogues (shopify products.json) of 37 skincare brands' own us stores, 15 dec 2026. "
          "list prices in usd; 570 products with a known size.")
cat = pd.read_csv(HERE / "agg_category.csv")
br = pd.read_csv(HERE / "agg_brand.csv")
vc = pd.read_csv(HERE / "agg_vitamin_c.csv")
ing = pd.read_csv(HERE / "agg_ingredients.csv")
mod = pd.read_csv(HERE / "agg_model.csv").set_index("term")
DOUBLE = (2 ** mod.loc["log_size", "b"] - 1) * 100

def hbar_axes(fig, rect, s, label_w):
    lw = label_w * s / 1080
    return fig.add_axes([rect[0] + lw, rect[1], rect[2] - lw - 90 / 1080, rect[3]], facecolor=BG)

# ---------------------------------------------------------------- 1. price per 30 ml by type
def by_type(fig, rect, s):
    ax = hbar_axes(fig, rect, s, 170)
    c = cat.sort_values("median_per_30ml")
    n = len(c)
    for i, r in enumerate(c.itertuples()):
        col = ORANGE if r.category == "eye cream" else VIOLET
        ax.barh(i, r.median_per_30ml, color=col, height=0.62, zorder=2)
        ax.text(r.median_per_30ml + 1.5, i, f"${r.median_per_30ml:.0f}", va="center", ha="left", fontfamily=SANS,
                fontweight="bold", fontsize=px(19 * s), color=INK)
        ax.text(-2, i, r.category, va="center", ha="right", fontfamily=SANS, fontsize=px(20 * s), color=INK)
    ax.set_xlim(0, c.median_per_30ml.max() * 1.12); ax.set_ylim(-0.6, n - 0.4)
    ax.set_xticks([]); ax.set_yticks([])
    style(ax, s)

cc = cat.set_index("category")
post("price_by_type", 1, "the eye cream tax",
     f"per 30 ml, the typical eye cream costs ${cc.loc['eye cream','median_per_30ml']:.0f}. the typical face moisturizer, "
     f"${cc.loc['moisturizer','median_per_30ml']:.0f}.",
     by_type,
     "each bar is the median price for 30 ml (about one small bottle) of that type of product, across 32 brands. "
     "eye creams usually come in 15 ml jars, so per ml they are the priciest thing on the shelf.")

# ---------------------------------------------------------------- 2. brand premium
def premium(fig, rect, s):
    ax = hbar_axes(fig, rect, s, 210)
    b = br.sort_values("times")
    n = len(b)
    ax.axvline(1, color=INK2, linewidth=1, zorder=1)
    for i, r in enumerate(b.itertuples()):
        col = INK if r.brand == "cosrx" else (ORANGE if r.times >= 1.95 else VIOLET)
        ax.plot([r.lo, r.hi], [i, i], color=GRID, linewidth=4 * s, zorder=2, solid_capstyle="round")
        ax.scatter([r.times], [i], s=(13 * s) ** 2, color=col, zorder=3, linewidths=0)
        ax.text(max(r.hi, r.times) * 1.06, i, f"x{r.times:.1f}", va="center", ha="left", fontfamily=SANS,
                fontweight="bold", fontsize=px(16 * s), color=INK)
        ax.text(0.37, i, r.brand, va="center", ha="right", fontfamily=SANS, fontsize=px(17 * s), color=INK)
    ax.set_xscale("log"); ax.set_xlim(0.4, 5); ax.set_ylim(-0.6, n - 0.4)
    ax.set_xticks([0.5, 1, 2, 4]); ax.set_xticklabels(["x0.5", "x1", "x2", "x4"]); ax.minorticks_off()
    ax.set_yticks([])
    ax.grid(axis="x", color=GRID, linewidth=0.6, zorder=0)
    style(ax, s)

bb = br.set_index("brand")
post("brand_premium", 2, "what you pay for the name",
     f"for the same type of product, size and key ingredients, tatcha charges {bb.loc['tatcha','times']:.1f} times what cosrx "
     f"charges per ml. e.l.f. charges {(1 - bb.loc['e.l.f.','times']) * 100:.0f}% less.",
     premium,
     "each dot is a brand's price per ml compared with cosrx (x1), after taking out product type, bottle size and "
     "15 common ingredients. the grey line is the margin of error. only brands with 8+ products with a known size.",
     legend=[("cosrx", INK), ("less than 2x", VIOLET), ("2x or more", ORANGE)])

# ---------------------------------------------------------------- 3. vitamin c serums
def vitc(fig, rect, s):
    ax = hbar_axes(fig, rect, s, 250)
    v = vc.sort_values("per_30ml")
    n = len(v)
    for i, r in enumerate(v.itertuples()):
        pct = f" ({r.vitc_pct:.0f}%)" if r.vitc_pct == r.vitc_pct else ""
        col = {10: NEON, 15: ORANGE, 20: INK}.get(r.vitc_pct, VIOLET)
        ax.barh(i, r.per_30ml, color=col, height=0.62, zorder=2)
        ax.text(r.per_30ml + 1.5, i, f"${r.per_30ml:.0f}", va="center", ha="left", fontfamily=SANS, fontweight="bold",
                fontsize=px(15 * s), color=INK)
        ax.text(-2, i, r.brand + pct, va="center", ha="right", fontfamily=SANS, fontsize=px(16 * s), color=INK)
    ax.set_xlim(0, v.per_30ml.max() * 1.12); ax.set_ylim(-0.6, n - 0.4)
    ax.set_xticks([]); ax.set_yticks([])
    style(ax, s)

v20 = vc[vc.vitc_pct == 20].iloc[0]; v15 = vc[vc.vitc_pct == 15].sort_values("per_30ml").iloc[-1]
post("vitamin_c", 3, "same vitamin, very different price",
     f"{len(vc)} vitamin c serums, from ${vc.per_30ml.min():.0f} to ${vc.per_30ml.max():.0f} for 30 ml. "
     f"{v20.brand}'s 20% serum costs ${v20.per_30ml:.0f}; {v15.brand}'s 15% one, ${v15.per_30ml:.0f}.",
     vitc,
     "each bar is one serum with vitamin c in its name, priced for 30 ml. the % is the vitamin c concentration, when "
     "the product name says it. a higher % or a fancier formula can justify part of the gap, not all of it.",
     legend=[("10%", NEON), ("15%", ORANGE), ("20%", INK), ("% not in the name", VIOLET)])

# ---------------------------------------------------------------- 4. ingredients
def ingredients(fig, rect, s):
    ax = hbar_axes(fig, rect, s, 220)
    g = ing.sort_values("times")
    n = len(g)
    ax.axvline(1, color=INK2, linewidth=1, zorder=1)
    for i, r in enumerate(g.itertuples()):
        sig = r.lo > 1 or r.hi < 1
        col = ORANGE if r.lo > 1 else (VIOLET if r.hi < 1 else MUTED)
        ax.plot([r.lo, r.hi], [i, i], color=GRID, linewidth=4 * s, zorder=2, solid_capstyle="round")
        ax.scatter([r.times], [i], s=(13 * s) ** 2, color=col, zorder=3, linewidths=0)
        lab = f"{(r.times - 1) * 100:+.0f}%"
        ax.text(r.hi + 0.015, i, lab, va="center", ha="left", fontfamily=SANS, fontweight="bold" if sig else "normal",
                fontsize=px(16 * s), color=INK if sig else INK2)
        ax.text(0.665, i, {"retinoid": "retinol / retinal", "glycolic/lactic": "glycolic / lactic acid"}.get(r.ingredient, r.ingredient), va="center", ha="right", fontfamily=SANS, fontsize=px(18 * s), color=INK)
    ax.set_xlim(0.68, 1.55); ax.set_ylim(-0.6, n - 0.4)
    ax.set_xticks([0.8, 1, 1.2, 1.4]); ax.set_xticklabels(["-20%", "0", "+20%", "+40%"])
    ax.set_yticks([])
    ax.grid(axis="x", color=GRID, linewidth=0.6, zorder=0)
    style(ax, s)

ii = ing.set_index("ingredient")
post("ingredients", 4, "most star ingredients don't change the price",
     f"once you know the brand and the type of product, only retinol (+{(ii.loc['retinoid','times']-1)*100:.0f}%) and "
     f"exfoliating acids (+{(ii.loc['glycolic/lactic','times']-1)*100:.0f}%) clearly add to the price per ml.",
     ingredients,
     "each dot is how much more (or less) a product costs per ml when its name or description mentions that ingredient, "
     "same brand, type and size. grey line: margin of error. grey dot: no clear difference. we can't see how much of "
     "each ingredient is inside.",
     legend=[("costs more", ORANGE), ("no clear difference", MUTED), ("costs less", VIOLET)])

# ---------------------------------------------------------------- 5. method
def method(fig, rect, s):
    W, H = fig.get_size_inches() * DPI
    x0, y0, w, h = rect
    steps = [
        "we downloaded the public catalogue of 37 skincare brands' own us online stores (the ones that run on shopify).",
        "we kept single skincare products with a known size: no makeup, sets, minis or body care. 570 products.",
        "price per ml = price / size. we read the type (serum, cream...) and 15 common ingredients from the name and description.",
        f"a regression compares like with like: same type, size and ingredients. a bottle twice as big costs {abs(DOUBLE):.0f}% less per ml.",
        "big names without public catalogues (the ordinary, cerave, paula's choice) are not here. list prices, not discounts.",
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
     "in skincare, the brand on the bottle moves the price far more than what's inside it.")
