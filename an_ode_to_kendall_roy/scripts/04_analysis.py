"""
kendall roy -- step 4: who reddit talks about, in what tone, with what words; and the guardian's critics
reads data/episodes.csv, raw/comments_*.jsonl.gz, raw/guardian_succession.json
writes agg_episode.csv, agg_character.csv, agg_words.csv, agg_actor.csv, agg_guardian.csv, summary.txt
tone: vader (a standard sentiment dictionary for social media text), on sentences that name exactly one character.
run: python 04_analysis.py   (needs pandas, numpy, vaderSentiment)
"""
import gzip, json, math, re
from collections import Counter
from pathlib import Path
import numpy as np
import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

HERE = Path(__file__).resolve().parent.parent   # project folder (scripts/ is one level down)
RAW = HERE / "raw"
VADER = SentimentIntensityAnalyzer()
CHARS = {"kendall": r"\b(kendall|ken|kenny|kendo|kendog)\b", "logan": r"\blogan\b", "shiv": r"\b(shiv|siobhan)\b",
         "roman": r"\b(roman|romulus)\b", "tom": r"\b(tom|wambsgans)\b", "greg": r"\b(greg|gregory|greggy)\b",
         "connor": r"\bconnor\b"}
CRX = {c: re.compile(rx, re.I) for c, rx in CHARS.items()}
ACTOR = re.compile(r"\b(jeremy strong|jeremy|strong's performance|strong's acting)\b", re.I)
SPLIT = re.compile(r"(?<=[.!?])\s+|\n+")
WORD = re.compile(r"[a-z][a-z']+")
STOP = set("""a about above after again against all am an and any are as at be because been before being below between both but
by can could did do does doing down during each few for from further had has have having he her here hers herself him himself his
how i if in into is it its itself just me more most my myself no nor not now of off on once only or other our ours out over own
same she should so some such than that the their theirs them themselves then there these they this those through to too under
until up very was we were what when where which while who whom why will with would you your yours yourself it's he's she's i'm
don't didn't doesn't isn't wasn't can't that's there's they're you're i've i'd he'd what's let's also really even still like get
got gonna one think know going see much well way back lol yeah oh go make made say said thing things lot also episode show
season scene time ever every something someone anything people guy guys literally actually pretty kind sure though im dont cant
wasnt thats hes shes theyre youre ive""".split())
NAMES = set("kendall ken kenny kendo kendog logan shiv siobhan roman romulus tom wambsgans greg gregory greggy connor roy roys "
            "jeremy strong kieran culkin sarah snook brian cox matthew macfadyen".split())

def chars_in(text):
    return [c for c, rx in CRX.items() if rx.search(text)]

# ------------------------------------------------------------------ reddit
eps = pd.read_csv(HERE / "data" / "episodes.csv")
ep_rows, sent_rows, actor_rows = [], [], []
words = {c: Counter() for c in CHARS}
actor_words, all_words = Counter(), Counter()
for e in eps.itertuples():
    tag = f"s{e.season}e{e.episode:02d}"
    f = RAW / f"comments_{tag}.jsonl.gz"
    if not f.exists(): continue
    n = 0; men = Counter(); act = 0; act_sent = []
    for line in gzip.open(f, "rt", encoding="utf-8"):
        c = json.loads(line)
        body = c.get("body") or ""
        if body in ("[deleted]", "[removed]") or c.get("author") in ("AutoModerator",) or not body.strip(): continue
        n += 1
        low = body.lower()
        toks = [w for w in WORD.findall(low) if w not in STOP and w not in NAMES]
        all_words.update(set(toks))
        for ch in chars_in(body): men[ch] += 1
        if ACTOR.search(body):
            act += 1; act_sent.append(VADER.polarity_scores(body)["compound"]); actor_words.update(set(toks))
        for s in SPLIT.split(body):
            cs = chars_in(s)
            if len(cs) != 1: continue
            comp = VADER.polarity_scores(s)["compound"]
            sent_rows.append((e.season, e.episode, cs[0], comp))
            words[cs[0]].update(set(w for w in WORD.findall(s.lower()) if w not in STOP and w not in NAMES))
    row = dict(season=e.season, episode=e.episode, title=e.title, air_date_us=e.air_date_us, comments=n,
               actor_mentions=act, actor_sent=np.mean(act_sent) if act_sent else np.nan)
    for ch in CHARS: row[f"share_{ch}"] = men[ch] / n * 100 if n else np.nan
    ep_rows.append(row); print(tag, n, flush=True)

ep = pd.DataFrame(ep_rows)
s = pd.DataFrame(sent_rows, columns=["season", "episode", "char", "compound"])
s["pos"] = s.compound >= 0.05; s["neg"] = s.compound <= -0.05
g = s.groupby(["season", "episode", "char"]).agg(n=("compound", "size"), mean=("compound", "mean"),
                                                   pos=("pos", "mean"), neg=("neg", "mean")).reset_index()
for ch in CHARS:
    x = g[g.char == ch].drop(columns="char").rename(columns={"n": f"{ch}_n", "mean": f"{ch}_tone", "pos": f"{ch}_pos", "neg": f"{ch}_neg"})
    ep = ep.merge(x, on=["season", "episode"], how="left")
for ch in CHARS:
    ep[f"{ch}_net"] = (ep[f"{ch}_pos"] - ep[f"{ch}_neg"]) * 100     # % positive minus % negative sentences
ep.to_csv(HERE / "agg_episode.csv", index=False)

tot = s.groupby("char").agg(sentences=("compound", "size"), tone=("compound", "mean"), pos=("pos", "mean"), neg=("neg", "mean"))
tot["net"] = (tot.pos - tot.neg) * 100
tot["comments_share"] = [(ep[f"share_{c}"] * ep.comments).sum() / ep.comments.sum() for c in tot.index]

# distinctive words: weighted log-odds with an informative dirichlet prior (monroe et al. 2008), kendall vs other characters
def log_odds(a, b, prior, min_n=40):
    na, nb, n0 = sum(a.values()), sum(b.values()), sum(prior.values())
    out = []
    for w in set(a) | set(b):
        if a[w] + b[w] < min_n: continue
        p = prior[w] + 0.01
        la = math.log((a[w] + p) / (na + n0 - a[w] - p)); lb = math.log((b[w] + p) / (nb + n0 - b[w] - p))
        out.append((w, a[w], b[w], (la - lb) / math.sqrt(1 / (a[w] + p) + 1 / (b[w] + p))))
    return pd.DataFrame(out, columns=["word", "n_a", "n_b", "z"]).sort_values("z", ascending=False)
others = Counter()
for ch in CHARS:
    if ch != "kendall": others.update(words[ch])
wk = log_odds(words["kendall"], others, all_words)
wk.head(40).assign(group="kendall").to_csv(HERE / "agg_words.csv", index=False)
wa = log_odds(actor_words, all_words, all_words, min_n=15).head(30)
wa.to_csv(HERE / "agg_actor_words.csv", index=False)
act = ep.groupby("season").apply(lambda x: pd.Series({"comments": x.comments.sum(), "actor_mentions": x.actor_mentions.sum(),
        "actor_share": x.actor_mentions.sum() / x.comments.sum() * 100,
        "actor_sent": np.average(x.actor_sent.fillna(0), weights=x.actor_mentions) if x.actor_mentions.sum() else np.nan}))
act.to_csv(HERE / "agg_actor.csv")

# ------------------------------------------------------------------ the guardian
gu_rows = []
gf = RAW / "guardian_succession.json"
if gf.exists():
    for a in json.loads(gf.read_text(encoding="utf-8")):
        body = a["fields"].get("bodyText", "")
        for sn in SPLIT.split(re.sub(r"([.!?])\s", r"\1\n", body)):
            cs = chars_in(sn)
            if len(cs) == 1:
                gu_rows.append((a["webPublicationDate"][:10], cs[0], VADER.polarity_scores(sn)["compound"]))
gu = pd.DataFrame(gu_rows, columns=["date", "char", "compound"])
if len(gu):
    gu["pos"] = gu.compound >= 0.05; gu["neg"] = gu.compound <= -0.05
    gt = gu.groupby("char").agg(sentences=("compound", "size"), tone=("compound", "mean"), pos=("pos", "mean"), neg=("neg", "mean"))
    gt["net"] = (gt.pos - gt.neg) * 100
    gt.to_csv(HERE / "agg_guardian.csv")
    tot = tot.join(gt.add_prefix("guardian_"))
tot.to_csv(HERE / "agg_character.csv")

# ------------------------------------------------------------------ summary
k = ep.dropna(subset=["kendall_net"])
best = k.sort_values("kendall_net").iloc[-1]; worst = k.sort_values("kendall_net").iloc[0]
most = ep.sort_values("share_kendall").iloc[-1]
lines = [f"episodes with comments: {len(ep)}, comments: {int(ep.comments.sum()):,}, sentences naming exactly one character: {len(s):,}",
         "share of comments naming each character: " + ", ".join(f"{c} {tot.loc[c,'comments_share']:.1f}%" for c in tot.sort_values('comments_share', ascending=False).index),
         "net tone (% positive - % negative sentences): " + ", ".join(f"{c} {tot.loc[c,'net']:+.1f}" for c in tot.sort_values('net', ascending=False).index),
         f"kendall most talked about: s{most.season}e{most.episode:02d} {most.title} ({most.share_kendall:.0f}% of comments)",
         f"kendall best tone: s{best.season}e{best.episode:02d} {best.title} ({best.kendall_net:+.0f}); worst: s{worst.season}e{worst.episode:02d} {worst.title} ({worst.kendall_net:+.0f})",
         "kendall words: " + ", ".join(wk.word.head(20)),
         "jeremy strong: " + ", ".join(f"s{i} {r.actor_share:.1f}% of comments, tone {r.actor_sent:+.2f}" for i, r in act.iterrows()),
         "jeremy strong words: " + ", ".join(wa.word.head(15))]
if len(gu):
    lines.append(f"guardian: {len(gu):,} sentences; net tone " + ", ".join(f"{c} {gt.loc[c,'net']:+.1f}" for c in gt.sort_values('net', ascending=False).index))
(HERE / "summary.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
