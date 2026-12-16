"""
kendall roy -- step 2: all r/SuccessionTV comments posted in the 48 hours after each episode aired
source: arctic shift reddit archive api (arctic-shift.photon-reddit.com), non-commercial use.
asks one hour at a time, 100 comments per call, paginating by time. raw comments stay in raw/ (not for the repo).
writes raw/comments_s<season>e<episode>.jsonl.gz and data/reddit_download_log.csv
run: python scripts/02_reddit.py   (re-running skips episodes already downloaded)
"""
import csv, gzip, json, time
from datetime import datetime, timedelta, timezone
from pathlib import Path
import requests

HERE = Path(__file__).resolve().parent.parent
RAW = HERE / "raw"; RAW.mkdir(exist_ok=True)
API = "https://arctic-shift.photon-reddit.com/api/comments/search"
FIELDS = "id,body,score,created_utc,link_id,parent_id,author"
UA = {"User-Agent": "data4dummiess non-commercial study"}
HOURS = 48

def call(params, tries=8):
    for k in range(tries):
        try:
            r = requests.get(API, params=params, headers=UA, timeout=60)
            j = r.json()
            if r.status_code == 200 and "data" in j and j.get("error") is None:
                return j["data"]
            err = j.get("error") or r.status_code
        except Exception as e:
            err = type(e).__name__
        time.sleep(3 + 4 * k)
    raise RuntimeError(f"failed {params} {err}")

eps = list(csv.DictReader(open(HERE / "data" / "episodes.csv", encoding="utf-8")))
log = []
for e in eps:
    tag = f"s{int(e['season'])}e{int(e['episode']):02d}"
    out = RAW / f"comments_{tag}.jsonl.gz"
    # hbo airs at 9 pm us eastern on sunday = 01:00 utc (02:00 in winter) the next day; start at 01:00 utc
    start = datetime.fromisoformat(e["air_date_us"]).replace(tzinfo=timezone.utc) + timedelta(days=1, hours=1)
    if out.exists():
        n = sum(1 for _ in gzip.open(out, "rt", encoding="utf-8"))
        log.append([tag, start.isoformat(), n, "cached"]); print(tag, n, "cached"); continue
    seen, n = set(), 0
    with gzip.open(out.with_suffix(".tmp"), "wt", encoding="utf-8") as fh:
        for h in range(HOURS):
            a = int((start + timedelta(hours=h)).timestamp()); b = a + 3600
            after = a
            while True:
                data = call({"subreddit": "SuccessionTV", "after": after, "before": b, "limit": 100, "sort": "asc", "fields": FIELDS})
                new = [c for c in data if c["id"] not in seen]
                for c in new:
                    seen.add(c["id"]); fh.write(json.dumps(c) + "\n"); n += 1
                if len(data) < 100 or not new: break
                after = max(int(c["created_utc"]) for c in data)
                time.sleep(0.6)
            time.sleep(0.4)
    out.with_suffix(".tmp").rename(out)
    log.append([tag, start.isoformat(), n, "ok"]); print(tag, n, flush=True)
with open(HERE / "data" / "reddit_download_log.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(["episode", "window_start_utc", "comments", "status"]); w.writerows(log)
