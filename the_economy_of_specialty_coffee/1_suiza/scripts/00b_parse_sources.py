"""Parse the downloaded directory pages into data/candidates_raw.csv (one row per mention)."""
import re, json, csv
from bs4 import BeautifulSoup
from urllib.parse import urlparse
from common import RAW, DATA

rows = []

# 1) Kaffeemacher "Alle Schweizer Kaffeeröstereien" (accordion by canton)
for fn in ["kaffeemacher_ch_pages_schweizer_roestereien.html", "kaffeemacher_ch_fr_pages_torrefacteurs_suisses.html"]:
    s = BeautifulSoup((RAW / "sources" / fn).read_text(encoding="utf-8"), "lxml")
    for det in s.select("details.accordion"):
        head = det.find("summary").get_text(" ", strip=True)
        canton = re.sub(r"^(Röstereien (im|in|in der|im Kanton)|Torréfacteurs? (dans le|du|de|en|à)?)\s*", "", head).strip()
        for p in det.select(".accordion__content p"):
            a = p.find("a", href=True)
            name = (p.find("strong") or a or p).get_text(" ", strip=True)
            addr = p.get_text(" ", strip=True).replace(name, "", 1).strip(" ,")
            m = re.search(r"\b(\d{4})\s+([^,]+)$", addr)
            rows.append({"name": name, "url": a["href"] if a else "", "address": addr,
                         "plz": m.group(1) if m else "", "city": m.group(2).strip() if m else "",
                         "canton_hint": canton, "source": "kaffeemacher.ch roaster list (" + fn.split("_pages_")[1].split(".")[0] + ")"})

# 2) Other guides: keep external links whose text looks like a name (manual review later)
SKIP = ("facebook", "instagram", "twitter", "x.com", "linkedin", "youtube", "pinterest", "google", "tiktok",
        "apple.com", "wikipedia", "amazon", "tripadvisor", "spotify")
for f in (RAW / "sources").glob("links_*.json"):
    if "kaffeemacher" in f.name:
        continue
    src_host = f.name[6:].split("_")[0]
    for l in json.loads(f.read_text(encoding="utf-8")):
        h = urlparse(l["href"]).netloc.lower()
        if not h or any(k in h for k in SKIP) or src_host.replace("www", "") in h.replace(".", "_"):
            continue
        rows.append({"name": l["text"], "url": l["href"], "address": "", "plz": "", "city": "",
                     "canton_hint": "", "source": f.name[6:-5]})

with open(DATA / "candidates_raw.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)
print(len(rows), "mentions")
