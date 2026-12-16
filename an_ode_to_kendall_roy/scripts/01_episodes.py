"""
kendall roy -- step 1: episode list (season, episode, title, us air date) from wikipedia's season pages (wikitext)
writes data/episodes.csv
run: python scripts/01_episodes.py
"""
import csv, re
from pathlib import Path
import requests

HERE = Path(__file__).resolve().parent.parent
(HERE / "data").mkdir(exist_ok=True)
UA = {"User-Agent": "data4dummiess non-commercial study (python requests)"}
rows = []
for season in range(1, 5):
    url = f"https://en.wikipedia.org/w/index.php?title=Succession_season_{season}&action=raw"
    txt = requests.get(url, headers=UA, timeout=30).text
    for block in re.split(r"\{\{\s*Episode list", txt)[1:]:
        def f(key):
            m = re.search(r"\|\s*" + key + r"\s*=\s*(.*)", block)
            return m.group(1).strip() if m else ""
        n2 = re.sub(r"\D", "", f("EpisodeNumber2"))
        title = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", f("Title")).strip()
        d = re.search(r"\{\{\s*Start date\s*\|\s*(\d{4})\s*\|\s*(\d{1,2})\s*\|\s*(\d{1,2})", f("OriginalAirDate"))
        if n2 and d:
            rows.append([season, int(n2), title, f"{d.group(1)}-{int(d.group(2)):02d}-{int(d.group(3)):02d}"])
rows.sort()
with open(HERE / "data" / "episodes.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(["season", "episode", "title", "air_date_us"]); w.writerows(rows)
print(len(rows), "episodes")
for r in rows: print(*r, sep=" | ")
