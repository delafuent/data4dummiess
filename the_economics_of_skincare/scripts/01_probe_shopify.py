"""
skincare -- step 1: which brand sites are shopify stores with a public products.json?
writes data/probe_brands.csv (domain, status, n_first_page, currency, robots_blocks_products_json)
run: python scripts/01_probe_shopify.py
"""
import csv, json, time
from pathlib import Path
import requests

HERE = Path(__file__).resolve().parent.parent
(HERE / "data").mkdir(exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (data4dummiess non-commercial price study)"}
DOMAINS = """theinkeylist.com glowrecipe.com summerfridays.com naturium.com goodmolecules.com kravebeauty.com
versedskin.com youthtothepeople.com tatcha.com herbivorebotanicals.com hellobubble.com mytopicals.com peachandlily.com
cosrx.com byoma.com theordinary.com paulaschoice.com drunkelephant.com cerave.com laroche-posay.us skinceuticals.com
glossier.com kiehls.com sundayriley.com olehenriksen.com murad.com dermalogica.com drdennisgross.com tula.com
farmacybeauty.com firstaidbeauty.com biossance.com osea.com cocokind.com stratiaskin.com geekandgorgeous.com
timelessha.com peterthomasroth.com skinfix.com lovekinship.com tower28beauty.com rhodeskin.com alpynbeauty.com
pixibeauty.com elfcosmetics.com herocosmetics.us starface.world dieuxskin.com beminimalist.co anua.us medicube.us
beautyofjoseon.com roundlab.us skin1004.com isntree.com purito.com krave.com cremedelamer.com vanicream.com
facetheory.com revolutionbeauty.com bybi.com""".split()

def get(url):
    try:
        r = requests.get(url, headers=UA, timeout=20)
        return r.status_code, r.text
    except Exception as e:
        return "ERR " + type(e).__name__, ""

rows = []
for dom in DOMAINS:
    base = "https://" + dom
    st, txt = get(base + "/products.json?limit=250&page=1")
    n = ""
    if st == 200:
        try: n = len(json.loads(txt).get("products", []))
        except Exception: st = "200-notjson"
    cur = ""
    if st == 200:
        s2, t2 = get(base + "/meta.json")
        try: cur = json.loads(t2).get("currency", "")
        except Exception: pass
    s3, rob = get(base + "/robots.txt")
    blocks = any(l.strip().lower().startswith("disallow") and "products.json" in l.lower() for l in rob.splitlines())
    rows.append([dom, st, n, cur, blocks])
    print(dom, st, n, cur, blocks, flush=True)
    time.sleep(1.5)

with open(HERE / "data" / "probe_brands.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["domain", "status", "n_first_page", "currency", "robots_blocks_products_json"]); w.writerows(rows)
