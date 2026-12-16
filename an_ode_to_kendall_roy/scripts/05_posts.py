"""
an ode to kendall roy -- step 5: instagram posts
reads agg_episode.csv, agg_character.csv, agg_words.csv, agg_actor.csv, agg_actor_words.csv (from 04_analysis.py)
writes posts_4x5/*.png (1080x1350) and posts_1x1/*.png (1080x1080)
run: python 05_posts.py   (needs matplotlib, pandas; set FONT_DIR to a folder with Inter + JetBrains Mono)
"""
import os, textwrap
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
plt.rcParams["text.parse_math"] = False

HERE = Path(__file__).resolve().parent.parent   # the agg_*.csv live one level above scripts/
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

def hbar_axes(fig, rect, s, label_w):
    lw = label_w * s / 1080
    return fig.add_axes([rect[0] + lw, rect[1], rect[2] - lw - 90 / 1080, rect[3]], facecolor=BG)


ep = pd.read_csv(HERE / "agg_episode.csv")
ch = pd.read_csv(HERE / "agg_character.csv").set_index("char")
wd = pd.read_csv(HERE / "agg_words.csv")
act = pd.read_csv(HERE / "agg_actor.csv")
aw = pd.read_csv(HERE / "agg_actor_words.csv")
N_COM = int(ep.comments.sum())
SOURCE = (f"data: {N_COM:,} comments on r/successiontv in the 48 hours after each of the 39 episodes "
          "(reddit archive via arctic shift). tone: vader sentiment dictionary.")

# ---------------------------------------------------------------- 1. who gets talked about
def share(fig, rect, s):
    ax = hbar_axes(fig, rect, s, 150)
    c = ch.sort_values("comments_share")
    for i, (name, r) in enumerate(c.iterrows()):
        col = ORANGE if name == "kendall" else VIOLET
        ax.barh(i, r.comments_share, color=col, height=0.62, zorder=2)
        ax.text(r.comments_share + 0.2, i, f"{r.comments_share:.1f}%", va="center", ha="left", fontfamily=SANS,
                fontweight="bold", fontsize=px(20 * s), color=INK)
        ax.text(-0.3, i, name, va="center", ha="right", fontfamily=SANS, fontsize=px(22 * s), color=INK)
    ax.set_xlim(0, c.comments_share.max() * 1.15); ax.set_ylim(-0.6, len(c) - 0.4)
    ax.set_xticks([]); ax.set_yticks([])
    style(ax, s)

post("most_talked_about", 1, "the number one boy",
     f"in {N_COM:,} reddit comments written right after each episode, kendall is the roy people name the most: "
     f"1 in {100 / ch.loc['kendall', 'comments_share']:.0f} comments. more than logan himself.",
     share,
     "each bar is the share of comments that name that character (first name or nickname: ken, kenny, kendo...). "
     "a comment can name several characters, so bars don't add up to 100%.")

# ---------------------------------------------------------------- 2. episode by episode
PEAKS = {(1, 6): ("the vote", 27.6), (1, 10): ("the\naccident", 24.6), (2, 10): ("the press\nconference", 25.4),
         (3, 3): ("the\ndisruption", 25.8), (4, 3): ("logan\ndies", 21.0), (4, 10): ("the\nfinale", 22.4)}
def by_episode(fig, rect, s):
    W, H = fig.get_size_inches() * DPI
    ax = fig.add_axes([rect[0] + 50 / W, rect[1] + 40 / H, rect[2] - 60 / W, rect[3] - 50 / H], facecolor=BG)
    x, xt = [], []
    pos = 0
    for sea in range(1, 5):
        e = ep[ep.season == sea]
        xs = list(pos + np.arange(len(e)))
        x += xs; xt.append((np.mean(xs), f"season {sea}"))
        pos += len(e) + 2
    ep["x"] = x
    for r in ep.itertuples():
        col = ORANGE if (r.season, r.episode) in PEAKS and (r.season, r.episode) != (4, 3) else VIOLET
        ax.bar(r.x, r.share_kendall, color=col, width=0.78, zorder=2)
    for sea in range(1, 5):
        e = ep[ep.season == sea]
        ax.plot(e.x, e.share_logan, color=INK, linewidth=2.2 * s, zorder=3, marker="o", markersize=3.5 * s)
    for (sea, n), (lab, yy) in PEAKS.items():
        r = ep[(ep.season == sea) & (ep.episode == n)].iloc[0]
        ax.text(r.x, yy, lab, ha="center", va="bottom", fontfamily=SANS, fontweight="bold", fontsize=px(17 * s),
                color=INK, linespacing=1.05)
    ax.set_ylim(0, 31.5); ax.set_xlim(-0.8, ep.x.max() + 0.8)
    ax.set_yticks([0, 10, 20, 30]); ax.set_yticklabels(["0", "10%", "20%", "30%"])
    ax.set_xticks([p for p, _ in xt]); ax.set_xticklabels([l for _, l in xt])
    ax.grid(axis="y", color=GRID, linewidth=0.6, zorder=0)
    style(ax, s)

post("episode_by_episode", 2, "every big kendall moment lights up the thread",
     "the share of comments about kendall jumps when his story explodes: the failed vote, the accident, "
     "the press conference, the finale. it dips when logan dies.",
     by_episode,
     "each bar is one episode: the share of comments that name kendall. the black line is the same for logan. "
     "labels are what happens to kendall in that episode.",
     legend=[("kendall", VIOLET), ("kendall's big moments", ORANGE), ("logan", INK)])

# ---------------------------------------------------------------- 3. his words
THEME = {
    "the accident": (ORANGE, ["waiter", "water", "accident", "manslaughter", "driving", "car", "killing", "killer", "killed", "wheel"]),
    "the struggle": (VIOLET, ["manic", "drug", "drugs", "addict", "addiction", "sober", "suicide", "bipolar"]),
    "his people": (INK, ["rava", "stewy", "naomi", "jess", "colin", "sophie", "frank", "father"]),
}
def words(fig, rect, s):
    W, H = fig.get_size_inches() * DPI
    x0, y0, w, h = rect
    colw = w / 3
    for j, (theme, (col, ws)) in enumerate(THEME.items()):
        d = wd[wd.word.isin(ws)].sort_values("z", ascending=False)
        x = x0 + j * colw
        fig.text(x, y0 + h, theme, ha="left", va="top", fontfamily=SANS, fontweight="bold", fontsize=px(24 * s), color=col)
        zmax = wd[~wd.word.str.contains("'")].z.max()
        for i, r in enumerate(d.itertuples()):
            yy = y0 + h - (52 * s + i * 54 * s) / H
            fig.text(x, yy, r.word, ha="left", va="top", fontfamily=MONO, fontsize=px(22 * s), color=INK)
            bw = (colw - 30 / W) * r.z / zmax
            fig.patches.append(plt.Rectangle((x, yy - 40 * s / H), bw, 6 * s / H, transform=fig.transFigure, color=col))

post("his_words", 3, "what people say when they say kendall",
     "the words that show up far more next to kendall's name than next to any other roy: "
     "the accident, the drugs and the people around him.",
     words,
     "we compared the words in sentences about kendall with sentences about the other six characters. the longer the "
     "line, the more typical of kendall the word is. 'rava' is his ex-wife, 'stewy' his friend, 'naomi' and 'jess' "
     "his partner and his assistant.")

# ---------------------------------------------------------------- 4. tone: fans vs critics
def tone(fig, rect, s):
    H = fig.get_size_inches()[1] * DPI
    ax = hbar_axes(fig, [rect[0], rect[1] + 44 / H, rect[2], rect[3] - 44 / H], s, 150)
    c = ch.sort_values("net")
    ax.axvline(0, color=INK2, linewidth=1, zorder=1)
    for i, (name, r) in enumerate(c.iterrows()):
        ax.plot([r.net, r.guardian_net], [i, i], color=GRID, linewidth=5 * s, zorder=2, solid_capstyle="round")
        ax.scatter([r.net], [i], s=(15 * s) ** 2, color=ORANGE if name == "kendall" else VIOLET, zorder=3, linewidths=0)
        ax.scatter([r.guardian_net], [i], s=(15 * s) ** 2, facecolor=BG, edgecolor=INK, linewidths=2 * s, zorder=3)
        ax.text(-4.2, i, name, va="center", ha="right", fontfamily=SANS, fontsize=px(22 * s), color=INK)
    ax.set_xlim(-3.5, 21); ax.set_ylim(-0.6, len(c) - 0.4)
    ax.set_xticks([0, 5, 10, 15, 20]); ax.set_xticklabels(["0", "+5", "+10", "+15", "+20"])
    ax.set_yticks([])
    ax.grid(axis="x", color=GRID, linewidth=0.6, zorder=0)
    style(ax, s)

post("fans_vs_critics", 4, "loved, but rarely in a happy sentence",
     f"kendall is the most discussed roy, yet the words around his name are among the darkest: "
     f"{ch.loc['kendall','net']:+.1f} on reddit and {ch.loc['kendall','guardian_net']:+.1f} in the guardian, "
     f"the lowest there. comic relief connor scores {ch.loc['connor','net']:+.1f}.",
     tone,
     "score = % of positive sentences minus % of negative ones, among sentences naming only that character. it measures "
     "the mood of the words (crash, addiction, betrayal), not whether people like him. "
     f"guardian: {int(ch.guardian_sentences.sum()):,} sentences from 288 articles, 2018-2026.",
     legend=[("reddit", VIOLET), ("the guardian", INK)],
     source=SOURCE + " critics: guardian api.")

# ---------------------------------------------------------------- 5. jeremy strong
def actor(fig, rect, s):
    W, H = fig.get_size_inches() * DPI
    x0, y0, w, h = rect
    ax = fig.add_axes([x0 + 50 / W, y0 + h * 0.42, w - 60 / W, h * 0.55], facecolor=BG)
    for r in act.itertuples():
        col = ORANGE if r.season == 3 else VIOLET
        ax.bar(r.season, r.actor_sent, color=col, width=0.6, zorder=2)
        ax.text(r.season, r.actor_sent + 0.02, f"{r.actor_sent:+.2f}", ha="center", va="bottom", fontfamily=SANS,
                fontweight="bold", fontsize=px(22 * s), color=INK)
        ax.text(r.season, -0.06, f"season {r.season}\n{int(r.actor_mentions):,} comments", ha="center", va="top",
                fontfamily=MONO, fontsize=px(15 * s), color=INK2, linespacing=1.3)
    ax.set_ylim(0, 0.8); ax.set_xlim(0.4, 4.6)
    ax.set_xticks([]); ax.set_yticks([0, 0.25, 0.5, 0.75]); ax.set_yticklabels(["0", "+0.25", "+0.50", "+0.75"])
    ax.grid(axis="y", color=GRID, linewidth=0.6, zorder=0)
    style(ax, s)
    show = ["method", "actor", "performance", "emmy", "interview", "new\u00a0yorker", "podcast", "profile", "pretentious", "craft"]
    fig.text(x0, y0 + h * 0.26, "words typical of comments about him", ha="left", va="top", fontfamily=SANS,
             fontweight="bold", fontsize=px(20 * s), color=INK)
    fig.text(x0, y0 + h * 0.26 - 36 * s / H, wrap("  ·  ".join(show), int(60 / s)), ha="left", va="top",
             fontfamily=MONO, fontsize=px(20 * s), color=VIOLET, linespacing=1.5)

post("jeremy_strong", 5, "and the actor behind him",
     "comments about jeremy strong stay positive, but less so each season. the biggest drop comes in season 3, "
     "the season a new yorker profile on his method acting got everyone talking about how he works.",
     actor,
     "each bar is the average tone of the comments that mention jeremy strong in that season, from -1 (very negative) "
     "to +1 (very positive). only about 1 in 200 comments mentions the actor; season 1 has just 18.")

# ---------------------------------------------------------------- 6. method
def method(fig, rect, s):
    W, H = fig.get_size_inches() * DPI
    x0, y0, w, h = rect
    steps = [
        f"we collected every comment posted on r/successiontv in the 48 hours after each of the 39 episodes: {N_COM:,} comments.",
        "we found the characters each comment names, by first name or nickname (ken, kenny, kendo, shiv, greggy...).",
        "we split comments into sentences and kept those naming exactly one character, so each mood belongs to one roy.",
        "a sentiment dictionary (vader) scores each sentence as positive, negative or neutral. we did the same with 288 guardian articles.",
        "we compared the words around kendall with those around the others. tone reads the words, not the love: sarcasm fools it.",
    ]
    cols = [ORANGE, VIOLET, INK, ORANGE, VIOLET]
    y = y0 + h - 6 / H
    for i, t in enumerate(steps):
        tw = wrap(t.lower(), int(64 / s)); n = tw.count("\n") + 1; r = 22 * s
        fig.text(x0 + r / W, y - r / H, "●", ha="center", va="center", fontsize=px(62 * s), color=cols[i], fontfamily="DejaVu Sans")
        fig.text(x0 + r / W, y - r / H, str(i + 1), ha="center", va="center", fontsize=px(22 * s), color=BG, fontfamily=MONO, fontweight="bold")
        fig.text(x0 + 64 * s / W, y - 2 / H, tw, ha="left", va="top", fontfamily=SANS, fontsize=px(24 * s), color=INK, linespacing=1.3)
        y -= (max(n * 24 * s * 1.45, 46 * s) + 24 * s) / H

post("how_we_did_it", 6, "how we did it", "five steps, zero formulas.", method,
     "kendall is the character people talk about most, and the one whose story pulls the words darkest.",
     source=SOURCE + " critics: guardian api.")
