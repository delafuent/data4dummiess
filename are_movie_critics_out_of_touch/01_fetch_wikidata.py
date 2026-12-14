"""
are movie critics out of touch? -- step 1: critic scores from wikidata
wikidata stores review scores (P444) with 'review score by' (P447): Metacritic (Q150248), Rotten Tomatoes (Q105584).
wikidata is CC0; no scraping of metacritic or rotten tomatoes.
writes raw_wikidata/*.json and critic_scores.csv (imdb_id, source, method, score_raw, score_0_100, wikidata_item)
run: python 01_fetch_wikidata.py   (standard library only)
"""
import csv, json, re, time, urllib.parse, urllib.request
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent
RAW = HERE / "raw_wikidata"; RAW.mkdir(exist_ok=True)
URL = "https://query.wikidata.org/sparql"
UA = "data4dummiess-research/1.0 (non-commercial data journalism; python urllib)"
SRC = {"Q150248": "metacritic", "Q105584": "rotten_tomatoes"}
Q = """
SELECT ?item ?imdb ?score ?by ?method ?methodLabel WHERE {
  ?item wdt:P345 ?imdb .
  FILTER(STRSTARTS(?imdb, "%s"))
  ?item p:P444 ?st .
  ?st ps:P444 ?score ; pq:P447 ?by .
  VALUES ?by { wd:Q150248 wd:Q105584 }
  OPTIONAL { ?st pq:P459 ?method . ?method rdfs:label ?methodLabel . FILTER(LANG(?methodLabel) = "en") }
}"""

def run(prefix):
    f = RAW / f"{prefix}.json"
    if f.exists(): return json.loads(f.read_text(encoding="utf-8"))
    body = urllib.parse.urlencode({"query": Q % prefix, "format": "json"}).encode()
    for attempt in range(5):
        try:
            req = urllib.request.Request(URL, data=body, headers={"User-Agent": UA, "Accept": "application/sparql-results+json"})
            with urllib.request.urlopen(req, timeout=120) as r:
                data = json.loads(r.read().decode("utf-8"))
            f.write_text(json.dumps(data), encoding="utf-8")
            return data
        except Exception as e:
            print("  retry", prefix, attempt + 1, e); time.sleep(10 * (attempt + 1))
    raise SystemExit(f"failed: {prefix}")

def to100(s):
    s = s.strip().replace(",", ".")
    m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*%", s)
    if m: return float(m.group(1))
    m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*/\s*(\d+(?:\.\d+)?)", s)
    if m and float(m.group(2)) > 0: return round(float(m.group(1)) / float(m.group(2)) * 100, 2)
    m = re.fullmatch(r"(\d+(?:\.\d+)?)", s)
    if m: return float(m.group(1))
    return None

prefixes = [f"tt{a}{b}" for a in range(0, 10) for b in range(10)]  # tt00-tt39: 7- and 8-digit ids; tt40-tt99: 7-digit ids
rows = []
for p in prefixes:
    d = run(p); n = len(d["results"]["bindings"]); print(p, n)
    for b in d["results"]["bindings"]:
        by = b["by"]["value"].rsplit("/", 1)[-1]
        rows.append([b["imdb"]["value"], SRC.get(by, by), b.get("methodLabel", {}).get("value", ""),
                     b["score"]["value"], to100(b["score"]["value"]), b["item"]["value"].rsplit("/", 1)[-1]])
    time.sleep(2)
with open(HERE / "critic_scores.csv", "w", encoding="utf-8", newline="") as fh:
    w = csv.writer(fh); w.writerow(["imdb_id", "source", "method", "score_raw", "score_0_100", "wikidata_item"]); w.writerows(rows)
(HERE / "download_date.txt").write_text(date.today().isoformat())
print("rows:", len(rows))
