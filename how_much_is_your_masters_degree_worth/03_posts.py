"""
how much is your master's degree worth? -- step 3: instagram posts
reads agg_country.csv, agg_age_main.csv, agg_field_oecd_2023.csv, agg_sector_eu27.csv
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

cty = pd.read_csv(HERE / "agg_country.csv")
age = pd.read_csv(HERE / "agg_age_main.csv")
fld = pd.read_csv(HERE / "agg_field_oecd_2023.csv")
sec = pd.read_csv(HERE / "agg_sector_eu27.csv")
NAMES = {"NZL": "new zealand", "LUX": "luxembourg", "POL": "poland", "GBR": "uk", "AUS": "australia", "EST": "estonia",
         "CAN": "canada", "DEU": "germany", "IRL": "ireland", "LVA": "latvia", "CHE": "switzerland", "SVK": "slovakia",
         "NOR": "norway", "BEL": "belgium", "EU25": "eu average", "SWE": "sweden", "LTU": "lithuania", "CZE": "czechia",
         "DNK": "denmark", "ESP": "spain", "SVN": "slovenia", "GRC": "greece", "ZAF": "south africa", "OECD": "oecd average",
         "BGR": "bulgaria", "USA": "usa", "NLD": "netherlands", "KOR": "south korea", "FIN": "finland", "HUN": "hungary",
         "ISR": "israel", "ITA": "italy", "FRA": "france", "ARG": "argentina", "MEX": "mexico", "CRI": "costa rica",
         "AUT": "austria", "CHL": "chile", "BRA": "brazil"}

FORMATS = {"4x5": (1080, 1350), "1x1": (1080, 1080)}
DPI = 100
def px(v): return v * 72 / DPI
def wrap(t, width): return "\n".join(textwrap.wrap(t, width))
SOURCE = ("data: oecd - education at a glance (earnings by educational attainment, full-time workers 25-64), "
          "latest year per country (2022-2025). downloaded 14 dec 2026.")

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


def hbars(d, val, lab, fmt, xmax, ticks, tickfmt, colors, label_px=17, name_w=170):
    def draw(fig, rect, s):
        L = name_w * s / (fig.get_size_inches()[0] * DPI)
        ax = fig.add_axes([rect[0] + L, rect[1], rect[2] - L, rect[3]], facecolor=BG)
        ax.barh(range(len(d)), d[val], color=colors, height=0.66, zorder=2)
        for i, v in enumerate(d[val]):
            ax.text(v + xmax * 0.01, i, fmt(v), va="center", ha="left", fontfamily=SANS, fontweight="bold",
                    fontsize=px(label_px * s), color=INK)
        ax.set_yticks(range(len(d))); ax.set_yticklabels(d[lab])
        ax.set_xlim(0, xmax); ax.set_xticks(ticks); ax.set_xticklabels([tickfmt(t) for t in ticks])
        ax.set_ylim(-0.6, len(d) - 0.4)
        ax.grid(axis="x", color=GRID, linewidth=0.6, zorder=0)
        style(ax, s)
        for t in ax.get_yticklabels():
            t.set_fontfamily(SANS); t.set_fontsize(px(label_px * s)); t.set_color(INK)
            if t.get_text() in ("oecd average", "eu average"): t.set_fontweight("bold")
    return draw

# 1. by country
c = cty[cty.REF_AREA != "BRA"].sort_values("premium_pct").assign(name=lambda x: x.REF_AREA.map(NAMES))
LATAM = {"ARG", "MEX", "CRI", "CHL", "BRA"}
EUROPE = {"LUX", "POL", "GBR", "EST", "DEU", "IRL", "LVA", "CHE", "SVK", "NOR", "BEL", "SWE", "LTU", "CZE", "DNK", "ESP",
          "SVN", "GRC", "BGR", "NLD", "FIN", "HUN", "ITA", "FRA", "AUT"}
cols = [INK if r in ("OECD", "EU25") else (ORANGE if r in LATAM else (VIOLET if r in EUROPE else NEON)) for r in c.REF_AREA]
o = cty.set_index("REF_AREA")
post("by_country", 1, "how much is your master's degree worth?",
     f"in the oecd, full-time workers with a master's earn {o.loc['OECD','premium_pct']:.0f}% more than those with a "
     f"bachelor's. it ranges from {o.loc['NZL','premium_pct']:.0f}% in new zealand to {o.loc['CHL','premium_pct']:.0f}% in chile.",
     hbars(c, "premium_pct", "name", lambda v: f"+{v:.0f}%", 80, [0, 20, 40, 60, 80], lambda t: f"{t}%", cols, label_px=14, name_w=150),
     "each bar compares the typical earnings of a worker with a master's (or doctorate) to one with a bachelor's, "
     "same country, ages 25-64, full-time. +22% = a master's earns 1.22 times a bachelor's. latest year available "
     "(2022-2025; greece 2018). brazil left out: its last data is from 2015.",
     legend=[("average", INK), ("latin america", ORANGE), ("europe", VIOLET), ("other", NEON)])

# 2. by age
ag = age.assign(name=lambda x: x.REF_AREA.map(NAMES)).iloc[::-1].reset_index(drop=True)
def dumbbell(fig, rect, s):
    L = 170 * s / (fig.get_size_inches()[0] * DPI)
    ax = fig.add_axes([rect[0] + L, rect[1], rect[2] - L, rect[3]], facecolor=BG)
    for i, r in ag.iterrows():
        ax.plot([r.Y25T34, r.Y55T64], [i, i], color=GRID, linewidth=3 * s, zorder=1)
        ax.scatter([r.Y25T34], [i], s=(14 * s) ** 2, color=VIOLET, zorder=3, linewidths=0)
        ax.scatter([r.Y55T64], [i], s=(14 * s) ** 2, color=ORANGE, zorder=3, linewidths=0)
        for v, col in ((r.Y25T34, VIOLET), (r.Y55T64, ORANGE)):
            right = v >= max(r.Y25T34, r.Y55T64)
            ax.text(v + (2.2 if right else -2.2), i, f"{v:.0f}%", va="center", ha="left" if right else "right",
                    fontfamily=SANS, fontweight="bold", fontsize=px(17 * s), color=col)
    ax.set_yticks(range(len(ag))); ax.set_yticklabels(ag.name)
    ax.set_xlim(-8, 72); ax.set_xticks([0, 20, 40, 60]); ax.set_xticklabels(["0%", "+20%", "+40%", "+60%"])
    ax.set_ylim(-0.6, len(ag) - 0.4)
    ax.grid(axis="x", color=GRID, linewidth=0.6, zorder=0)
    style(ax, s)
    for t in ax.get_yticklabels():
        t.set_fontfamily(SANS); t.set_fontsize(px(19 * s)); t.set_color(INK)
        if t.get_text() in ("oecd average", "eu average"): t.set_fontweight("bold")
a = age.set_index("REF_AREA")
post("by_age", 2, "the payoff grows with age",
     f"in the oecd, a master's adds {a.loc['OECD','Y25T34']:.0f}% for workers aged 25-34 and {a.loc['OECD','Y55T64']:.0f}% "
     f"for those aged 55-64. spain is the exception: the gap is about the same at every age.",
     dumbbell,
     "violet dot = extra earnings of a master's over a bachelor's for workers aged 25-34; orange dot = aged 55-64. "
     "these are different people measured in the same year, not the same people followed over time.",
     legend=[("aged 25-34", VIOLET), ("aged 55-64", ORANGE)])

# 3. by field
fl = fld.sort_values("master").reset_index(drop=True)
def field(fig, rect, s):
    L = 250 * s / (fig.get_size_inches()[0] * DPI)
    ax = fig.add_axes([rect[0] + L, rect[1], rect[2] - L, rect[3]], facecolor=BG)
    ax.axvline(100, color=INK2, linewidth=1, zorder=1)
    for i, r in fl.iterrows():
        ax.plot([r.bachelor, r.master], [i, i], color=GRID, linewidth=3 * s, zorder=1)
        ax.scatter([r.bachelor], [i], s=(14 * s) ** 2, color=VIOLET, zorder=3, linewidths=0)
        ax.scatter([r.master], [i], s=(14 * s) ** 2, color=ORANGE, zorder=3, linewidths=0)
    ax.set_yticks(range(len(fl))); ax.set_yticklabels(fl.field)
    ax.set_xlim(70, 135); ax.set_xticks([70, 80, 90, 100, 110, 120, 130])
    ax.set_xticklabels(["70", "80", "90", "100 = avg", "110", "120", "130"])
    ax.set_ylim(-0.6, len(fl) - 0.4)
    ax.grid(axis="x", color=GRID, linewidth=0.6, zorder=0)
    style(ax, s)
    for t in ax.get_yticklabels(): t.set_fontfamily(SANS); t.set_fontsize(px(19 * s)); t.set_color(INK)
f = fld.set_index("code")
post("by_field", 3, "what you study matters more than how long",
     f"if the average graduate earns 100, a master's in arts earns {f.loc['F02','master']:.0f} and a bachelor's in ict {f.loc['F06','bachelor']:.0f}. "
     f"medicine is where the master's pays most: {f.loc['F0911_0912','master']:.0f}.",
     field,
     "100 = what the average graduate earns in the same country (oecd average, 2023, ages 25-64, full-time). "
     "violet = bachelor's in that field, orange = master's or doctorate. each dot averages the countries with data, "
     "so gaps of a few points can be noise. medicine mostly requires the longer degree.",
     legend=[("bachelor's", VIOLET), ("master's", ORANGE)],
     source="data: oecd - education at a glance, earnings by field of study (2023, oecd average). "
            "downloaded 14 dec 2026.")

# 4. by sector (all tertiary)
sc = sec.sort_values("premium_pct").reset_index(drop=True)
scol = [ORANGE if v >= 60 else (VIOLET if v <= 25 else MUTED) for v in sc.premium_pct]
sx = sec.set_index("nace")
post("by_sector", 4, "a degree pays most in factories, least in finance",
     f"in the eu, a graduate (any university degree) earns {sx.loc['C','premium_pct']:.0f}% more per hour than a worker with only "
     f"secondary school in manufacturing, and {sx.loc['K','premium_pct']:.0f}% more in finance.",
     hbars(sc, "premium_pct", "sector", lambda v: f"+{v:.0f}%", 80, [0, 20, 40, 60, 80], lambda t: f"{t}%", scol, label_px=16, name_w=270),
     "careful: here we can't separate master's from bachelor's; eurostat only publishes all university degrees together. "
     "the bar is how much more graduates earn per hour than workers with upper secondary education in the same "
     "sector. in finance the gap is small because non-graduates there are already well paid (23 eur/h).",
     source="data: eurostat - structure of earnings survey 2022 (table earn_ses22_16), eu27, firms with 10+ employees, "
            "mean gross hourly earnings. downloaded 14 dec 2026.")

# 5. method
def method(fig, rect, s):
    W, H = fig.get_size_inches() * DPI
    x0, y0, w, h = rect
    steps = [
        "we used official statistics, not surveys of our own: the oecd's education at a glance and eurostat's structure of earnings survey.",
        "master's here means master's or doctorate: the oecd publishes them together. bachelor's is a first university degree.",
        "we compare full-time workers aged 25-64 in the same country and year, so a part-time job does not drag the numbers down.",
        "premium = earnings with a master's / earnings with a bachelor's - 1, using each country's latest year (2022-2025).",
        "this is not the effect of the degree itself: people who do a master's may differ in other ways (field, ambition, contacts).",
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
     "a master's pays off on average, but the average hides a lot: the country, the field and your age change the "
     "answer more than the title itself.")
