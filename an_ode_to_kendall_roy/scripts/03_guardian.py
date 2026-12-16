"""
kendall roy -- step 3: the guardian's articles about succession (episode recaps, reviews, interviews), via the
guardian open platform api (free developer key, non-commercial). full texts stay in raw/ (not for the repo).
key: environment variable GUARDIAN_KEY, or the file ..\\_keys\\guardian_key.txt next to this project folder.
writes raw/guardian_succession.json and data/guardian_articles.csv (date, type, headline, url, word count)
run: python scripts/03_guardian.py
"""
import csv, json, os, time
from pathlib import Path
import requests

HERE = Path(__file__).resolve().parent.parent
RAW = HERE / "raw"; RAW.mkdir(exist_ok=True)
KEY = os.environ.get("GUARDIAN_KEY") or (HERE.parent / "_keys" / "guardian_key.txt").read_text().strip()
arts, page = [], 1
while True:
    r = requests.get("https://content.guardianapis.com/search", timeout=60, params={
        "tag": "tv-and-radio/succession", "from-date": "2018-01-01", "to-date": "2026-12-15", "page-size": 50,
        "page": page, "order-by": "oldest", "show-fields": "headline,bodyText,wordcount,byline", "show-tags": "tone",
        "api-key": KEY}).json()["response"]
    arts += r["results"]
    print("page", page, "of", r["pages"], len(arts), flush=True)
    if page >= r["pages"]: break
    page += 1; time.sleep(1)
(RAW / "guardian_succession.json").write_text(json.dumps(arts), encoding="utf-8")
with open(HERE / "data" / "guardian_articles.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(["date", "tone", "headline", "url", "wordcount"])
    for a in arts:
        tone = ",".join(t["webTitle"] for t in a.get("tags", []))
        w.writerow([a["webPublicationDate"][:10], tone, a["fields"].get("headline", ""), a["webUrl"], a["fields"].get("wordcount", "")])
print(len(arts), "articles")
