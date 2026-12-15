"""
skincare -- step 2: download the public catalogue (products.json) of each usd shopify brand store
keeps raw json per brand in raw/ (not for the repo) and writes two flat tables:
  data/products.csv.gz  (one row per product: text fields, body text without html, first 2500 chars)
  data/variants.csv.gz  (one row per variant: price, size option, availability)
run: python scripts/02_collect.py
"""
import csv, gzip, html, json, re, time
from datetime import date
from pathlib import Path
import requests

HERE = Path(__file__).resolve().parent.parent
RAW = HERE / "raw"; RAW.mkdir(exist_ok=True)
(HERE / "data").mkdir(exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (data4dummiess non-commercial price study)"}
DOMAINS = """glowrecipe.com summerfridays.com naturium.com kravebeauty.com versedskin.com tatcha.com herbivorebotanicals.com
hellobubble.com peachandlily.com cosrx.com byoma.com glossier.com sundayriley.com olehenriksen.com murad.com dermalogica.com
tula.com farmacybeauty.com firstaidbeauty.com cocokind.com stratiaskin.com timelessha.com peterthomasroth.com skinfix.com
lovekinship.com tower28beauty.com rhodeskin.com alpynbeauty.com pixibeauty.com elfcosmetics.com herocosmetics.us
starface.world dieuxskin.com anua.us medicube.us beautyofjoseon.com skin1004.com""".split()
TODAY = date.today().isoformat()

def strip(h):
    t = re.sub(r"<[^>]+>", " ", h or "")
    return re.sub(r"\s+", " ", html.unescape(t)).strip()

P = gzip.open(HERE / "data" / "products.csv.gz", "wt", newline="", encoding="utf-8")
V = gzip.open(HERE / "data" / "variants.csv.gz", "wt", newline="", encoding="utf-8")
pw, vw = csv.writer(P), csv.writer(V)
pw.writerow(["domain", "product_id", "handle", "title", "vendor", "product_type", "tags", "options", "created_at", "body"])
vw.writerow(["domain", "product_id", "variant_id", "variant_title", "option1", "option2", "option3", "sku", "price",
             "compare_at_price", "available", "grams"])
for dom in DOMAINS:
    allp = []
    for page in range(1, 25):
        try:
            r = requests.get(f"https://{dom}/products.json?limit=250&page={page}", headers=UA, timeout=30)
        except Exception as e:
            print(dom, page, "ERR", e); break
        if r.status_code != 200:
            print(dom, page, r.status_code); break
        ps = r.json().get("products", [])
        if not ps: break
        allp += ps
        time.sleep(1.2)
    (RAW / f"{dom}_{TODAY}.json").write_text(json.dumps(allp), encoding="utf-8")
    for p in allp:
        opts = "|".join(o.get("name", "") for o in p.get("options", []))
        tags = p.get("tags", [])
        tags = ",".join(tags) if isinstance(tags, list) else str(tags)
        pw.writerow([dom, p["id"], p.get("handle"), p.get("title"), p.get("vendor"), p.get("product_type"), tags[:400], opts,
                     p.get("created_at", "")[:10], strip(p.get("body_html"))[:2500]])
        for v in p.get("variants", []):
            vw.writerow([dom, p["id"], v["id"], v.get("title"), v.get("option1"), v.get("option2"), v.get("option3"), v.get("sku"),
                         v.get("price"), v.get("compare_at_price"), v.get("available"), v.get("grams")])
    print(dom, len(allp), "products", flush=True)
P.close(); V.close()
