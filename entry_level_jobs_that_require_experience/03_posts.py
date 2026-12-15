"""
entry-level jobs that require experience -- step 3: instagram posts
reads agg_year.csv (from 02_analysis.py) and data/indeed_hiring_lab_context.csv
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
SOURCE = "data: hacker news 'ask hn: who is hiring?' threads (apr 2011-dec 2026, 185 monthly threads, 93,719 job posts), via the hn algolia api. downloaded 14 dec 2026."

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




g = pd.read_csv(HERE / "agg_year.csv").set_index("year")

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

# ---------------------------------------------------------------- 1. senior vs junior
post("senior_vs_junior", 1, "everyone wants a senior",
     f"in hacker news' monthly job threads, {g.loc[2026,'senior_pct']:.0f}% of job posts now mention a senior role, up from "
     f"{g.loc[2011,'senior_pct']:.0f}% in 2011. junior roles stayed stuck at about 4%.",
     lines(g, [("senior_pct", "senior", ORANGE, 5, True), ("junior_pct", "junior", VIOLET, 3, False)],
           (2010.6, 2026.4), (0, 50), [0, 10, 20, 30, 40, 50], [2011, 2014, 2017, 2020, 2023, 2026], 4,
           notes=[(2019, g.loc[2019, "senior_pct"], f"2019: {g.loc[2019,'senior_pct']:.0f}%", 6)],
           yfmt=lambda v: f"{v}%"),
     f"each line is the share of job posts that mention the word: 'senior' (or sr., staff, principal) versus 'junior' "
     f"(or entry level, new grad, early career). a post can list several roles. in 2026 there were "
     f"{g.loc[2026,'senior_per_junior']:.0f} senior mentions for every junior one; in 2011, {g.loc[2011,'senior_per_junior']:.0f}.",
     legend=[("senior", ORANGE), ("junior / entry level", VIOLET)])

# ---------------------------------------------------------------- 2. years asked
def years(fig, rect, s):
    ax = fig.add_axes([rect[0] + 60 / 1080, rect[1], rect[2] - 60 / 1080, rect[3]], facecolor=BG)
    d = g.loc[2012:2026]
    ax.bar(d.index, d.five_plus_of_stated_pct, color=[ORANGE if y >= 2023 else VIOLET for y in d.index], width=0.7, zorder=2)
    for y, v in d.five_plus_of_stated_pct.items():
        ax.text(y, v + 1.2, f"{v:.0f}%", ha="center", va="bottom", fontfamily=SANS, fontweight="bold", fontsize=px(14 * s), color=INK)
    ax.set_xticks(list(d.index)); ax.set_xticklabels([f"'{str(y)[2:]}" for y in d.index])
    ax.set_ylim(0, 75); ax.set_yticks([0, 25, 50, 75]); ax.set_yticklabels(["0%", "25%", "50%", "75%"])
    ax.grid(axis="y", color=GRID, linewidth=0.6, zorder=0)
    style(ax, s)

e = g.loc[2012:2022]; l = g.loc[2023:2026]
F_E = e.min_years_5plus.sum() / e.state_years.sum() * 100
F_L = l.min_years_5plus.sum() / l.state_years.sum() * 100
post("years_asked", 2, "the bar keeps moving up",
     f"when a job post says how many years of experience it wants, the minimum is now 5 or more in {F_L:.0f}% of cases. "
     f"until 2022 it was {F_E:.0f}%.",
     years,
     f"only about 1 in 20 posts gives a number of years, so each bar is based on 100 to 640 posts a year. we took the "
     f"lowest number in each post ('3+ years', '5-7 years of experience') and counted how often it was 5 or more.",
     legend=[("2012-2022", VIOLET), ("2023-2026", ORANGE)])

# ---------------------------------------------------------------- 3. fewer jobs
def volume(fig, rect, s):
    ax = fig.add_axes([rect[0] + 80 / 1080, rect[1], rect[2] - 80 / 1080, rect[3]], facecolor=BG)
    d = g.loc[2012:2026]
    ax.bar(d.index, d.job_posts, color=[ORANGE if y == 2021 else (INK if y == 2026 else VIOLET) for y in d.index], width=0.7, zorder=2)
    for y in (2012, 2018, 2021, 2023, 2026):
        v = d.loc[y, "job_posts"]
        ax.text(y, v + 150, f"{v:,.0f}", ha="center", va="bottom", fontfamily=SANS, fontweight="bold", fontsize=px(14 * s), color=INK)
    ax.set_xticks(list(d.index)); ax.set_xticklabels([f"'{str(y)[2:]}" for y in d.index])
    ax.set_ylim(0, 11500); ax.set_yticks([0, 5000, 10000]); ax.set_yticklabels(["0", "5k", "10k"])
    ax.grid(axis="y", color=GRID, linewidth=0.6, zorder=0)
    style(ax, s)

drop = (1 - g.loc[2026, "job_posts"] / g.loc[2021, "job_posts"]) * 100
post("fewer_jobs", 3, "and fewer jobs overall",
     f"companies posted {g.loc[2021,'job_posts']:,.0f} jobs in hacker news' hiring threads in 2021 and {g.loc[2026,'job_posts']:,.0f} in 2026: "
     f"{drop:.0f}% fewer. a senior-heavy mix on a much smaller pie.",
     volume,
     "each bar is the number of job posts (top-level comments, usually one per company) in the twelve monthly "
     "threads of that year. 2021 was the post-pandemic hiring boom; the drop starts in mid-2022, when tech companies "
     "began cutting jobs.")

# ---------------------------------------------------------------- 4. indeed context
ctx = pd.read_csv(HERE / "data" / "indeed_hiring_lab_context.csv")
def tiles(fig, rect, s):
    W, H = fig.get_size_inches() * DPI
    x0, y0, w, h = rect
    items = [("69%", "of us software job postings were for senior roles in early 2026", ORANGE),
             ("4.5%", "were entry level", VIOLET),
             ("37% → 42%", "of tech postings that state experience asked for 5+ years (mid-2022 → mid-2025)", INK)]
    th = h / 3
    for i, (big, small, col) in enumerate(items):
        top = y0 + h - i * th
        fig.patches.append(plt.Rectangle((x0, top - th + 14 / H), w, th - 14 / H, transform=fig.transFigure, color=BOX, zorder=0))
        fig.text(x0 + 30 / W, top - 26 * s / H, big, ha="left", va="top", fontfamily=SANS, fontweight="bold",
                 fontsize=px(70 * s), color=col)
        fig.text(x0 + 30 / W, top - 26 * s / H - 96 * s / H, wrap(small, int(60 / s)), ha="left", va="top", fontfamily=SANS,
                 fontsize=px(24 * s), color=INK, linespacing=1.3)

post("not_just_hn", 4, "it's not just hacker news",
     "indeed, one of the biggest job sites in the us, sees the same thing across millions of postings.",
     tiles,
     "indeed's hiring lab classifies each posting as entry, mid or senior from what the job asks for. "
     "these figures are theirs, not ours: we quote them to check that hacker news isn't a strange corner of the market.",
     source="data: indeed hiring lab, 'the labor market is tilting toward seniority' (23 jul 2026) and "
            "'experience requirements have tightened amid the tech hiring freeze' (30 jul 2025).")


# ---------------------------------------------------------------- 5-6. paris (france travail, snapshot)
FT_DATE = "15 dec 2026"
ft = pd.read_csv(HERE / "data" / "france_travail_paris_2026-12-15.csv")
ft["stated"] = ft.exp_lt1 + ft.exp_1to3 + ft.exp_gt3
for c in ("exp_lt1", "exp_1to3", "exp_gt3"): ft[c + "_pct"] = ft[c] / ft.stated * 100
FT_SOURCE = (f"data: france travail (candidat.francetravail.fr), job offers in paris (75) posted on france travail itself, "
             f"counts by experience asked, read on {FT_DATE}. a snapshot of open offers, not a trend.")
EXP = [("exp_lt1_pct", "less than 1 year", NEON), ("exp_1to3_pct", "1 to 3 years", VIOLET), ("exp_gt3_pct", "more than 3 years", ORANGE)]

def stacked(rows, label_w=330, bar_h=0.62, fs=19):
    def draw(fig, rect, s):
        lw = label_w * s / 1080
        ax = fig.add_axes([rect[0] + lw, rect[1], rect[2] - lw, rect[3]], facecolor=BG)
        n = len(rows)
        for i, (_, r) in enumerate(rows.iterrows()):
            yy = n - 1 - i; left = 0
            for col, _, colr in EXP:
                v = r[col]
                ax.barh(yy, v, left=left, height=bar_h, color=colr, zorder=2, linewidth=0)
                if v >= 7:
                    ax.text(left + v / 2, yy, f"{v:.0f}%", ha="center", va="center", fontfamily=SANS, fontweight="bold",
                            fontsize=px(fs * 0.85 * s), color=BG if colr != NEON else INK)
                left += v
            ax.text(-2, yy, r.group_en, ha="right", va="center", fontfamily=SANS, fontsize=px(fs * s), color=INK)
        ax.set_xlim(0, 100); ax.set_ylim(-0.6, n - 0.4)
        ax.set_xticks([]); ax.set_yticks([])
        style(ax, s)
    return draw

a = ft.set_index("code")
post("paris_too", 5, "in paris, too",
     f"of {int(a.loc['ALL','stated']):,} job offers in paris that say how much experience they want, only "
     f"{a.loc['ALL','exp_lt1_pct']:.0f}% ask for less than a year. for managerial jobs, {a.loc['9','exp_lt1_pct']:.0f}%.",
     stacked(ft[ft.group != "domain"].assign(group_en=["all jobs", "managerial (cadre)", "non-managerial"]), label_w=300, bar_h=0.5, fs=22),
     f"each bar splits the offers that state the experience they want (100%). france travail is france's public "
     f"employment service; we read the counts from its own search filters on {FT_DATE}. "
     f"{int(a.loc['ALL','offers_total'] - a.loc['ALL','stated']):,} more offers don't say.",
     legend=[(lab, col) for _, lab, col in EXP], source=FT_SOURCE)

dom = ft[(ft.group == "domain") & (ft.stated >= 50)].sort_values("exp_gt3_pct", ascending=False)
post("paris_by_job", 6, "it depends a lot on the job",
     f"in paris, {a.loc['M18','exp_gt3_pct']:.0f}% of it and telecom offers ask for more than 3 years. in secretarial work, "
     f"{a.loc['M16','exp_lt1_pct']:.0f}% take people with less than a year.",
     stacked(dom),
     f"same france travail offers, split by job family (only families with 50+ offers that state the experience asked). "
     f"sorted by the share asking for more than 3 years.",
     legend=[(lab, col) for _, lab, col in EXP], source=FT_SOURCE)

# ---------------------------------------------------------------- 7. method
def method(fig, rect, s):
    W, H = fig.get_size_inches() * DPI
    x0, y0, w, h = rect
    steps = [
        "every month since 2011, companies post their openings in one hacker news thread, 'who is hiring?'. we read all 185 threads.",
        "each top-level comment is one job post, usually one company: 93,719 posts in total.",
        "we searched each post for words: senior (sr., staff, principal), junior (entry level, new grad, early career) and 'x years'.",
        "it's a word count, not a reading: 'senior' may describe the team, and big companies list many roles in one post.",
        "hacker news leans to us tech startups, so we checked it against indeed (us) and france travail (paris), which point the same way.",
    ]
    cols = [ORANGE, VIOLET, INK, ORANGE, VIOLET]
    y = y0 + h - 6 / H
    for i, t in enumerate(steps):
        tw = wrap(t.lower(), int(64 / s)); n = tw.count("\n") + 1; r = 22 * s
        fig.text(x0 + r / W, y - r / H, "●", ha="center", va="center", fontsize=px(62 * s), color=cols[i], fontfamily="DejaVu Sans")
        fig.text(x0 + r / W, y - r / H, str(i + 1), ha="center", va="center", fontsize=px(22 * s), color=BG, fontfamily=MONO, fontweight="bold")
        fig.text(x0 + 64 * s / W, y - 2 / H, tw, ha="left", va="top", fontfamily=SANS, fontsize=px(24 * s), color=INK, linespacing=1.3)
        y -= (max(n * 24 * s * 1.45, 46 * s) + 24 * s) / H

post("how_we_did_it", 7, "how we did it", "five steps, zero formulas.", method,
     "'entry level, 3+ years required' is not just a meme: in tech, the jobs that train beginners are a "
     "thin slice (about 4%) of a shrinking pie.")
