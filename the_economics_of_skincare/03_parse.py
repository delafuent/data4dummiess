"""
skincare -- step 3: from the raw catalogue tables to one row per skincare product (size, price per ml, category, actives)
reads data/products.csv.gz, data/variants.csv.gz; writes data/skincare_products.csv
run: python 03_parse.py
"""
import re
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).parent
p = pd.read_csv(HERE / "data" / "products.csv.gz", dtype=str).fillna("")
v = pd.read_csv(HERE / "data" / "variants.csv.gz", dtype={"product_id": str}).fillna("")
BRAND = {"glowrecipe.com": "glow recipe", "summerfridays.com": "summer fridays", "naturium.com": "naturium",
         "kravebeauty.com": "krave", "versedskin.com": "versed", "tatcha.com": "tatcha", "herbivorebotanicals.com": "herbivore",
         "hellobubble.com": "bubble", "peachandlily.com": "peach & lily", "cosrx.com": "cosrx", "byoma.com": "byoma",
         "glossier.com": "glossier", "sundayriley.com": "sunday riley", "olehenriksen.com": "ole henriksen", "murad.com": "murad",
         "dermalogica.com": "dermalogica", "tula.com": "tula", "farmacybeauty.com": "farmacy", "firstaidbeauty.com": "first aid beauty",
         "cocokind.com": "cocokind", "stratiaskin.com": "stratia", "timelessha.com": "timeless", "peterthomasroth.com": "peter thomas roth",
         "skinfix.com": "skinfix", "lovekinship.com": "kinship", "tower28beauty.com": "tower 28", "rhodeskin.com": "rhode",
         "alpynbeauty.com": "alpyn", "pixibeauty.com": "pixi", "elfcosmetics.com": "e.l.f.", "herocosmetics.us": "hero",
         "starface.world": "starface", "dieuxskin.com": "dieux", "anua.us": "anua", "medicube.us": "medicube",
         "beautyofjoseon.com": "beauty of joseon", "skin1004.com": "skin1004"}

# ---- what is not a single skincare product
EXCLUDE = re.compile(r"\b(bundle|set|kit|duo|trio|routine|regimen|collection|gift|sample|mini|travel|trial|short-dated|deluxe|discovery|value|"
                     r"refill|recharge|pouch|bag|merch|hat|tee|shirt|sweatshirt|hoodie|card|insurance|protection|tool|brush|"
                     r"sponge|roller|gua sha|headband|mirror|device|led|supplement|gumm|capsule|candle|fragrance|perfume|"
                     r"eau de|parfum|shampoo|conditioner|hair|body|hand|deodorant|patch|patches|pimple|lip|blush|bronzer|"
                     r"concealer|foundation|mascara|brow|eyeliner|eyeshadow|palette|highlighter|highlight|powder|tint|stick|primer|"
                     r"setting spray|makeup|lash|nail|tan|spf.*tint|virtual|vault|bonus|free|subscription|replenish)\b", re.I)
CATS = [("eye cream", r"\beye\b"),
        ("sunscreen", r"\b(spf|sunscreen|sun screen|sun serum|uv)\b"),
        ("cleanser", r"\b(cleanser|cleansing|face wash|wash|cleansing balm|micellar|makeup remover)\b"),
        ("exfoliant", r"\b(exfoliat\w*|peel|aha|bha|resurfacing|scrub|polish)\b"),
        ("mask", r"\b(mask|masque)\b"),
        ("toner", r"\b(toner|essence|mist|tonic|toning)\b"),
        ("face oil", r"\b(face oil|facial oil)\b"),
        ("serum", r"\b(serum|ampoule|booster|concentrate|drops)\b"),
        ("moisturizer", r"\b(moisturi[sz]er|cream|creme|crème|lotion|gel cream|emulsion|balm|jelly)\b"),
        ("serum", r"\b(treatment|retinol|retinal|niacinamide)\b"),
        ("face oil", r"\boil\b")]
ACTIVES = {"niacinamide": r"niacinamide", "retinoid": r"retinol|retinal|retinaldehyde|retinoid|retinyl|hpr\b|granactive",
           "vitamin c": r"vitamin c|ascorbic|ascorbyl|tetrahexyldecyl|\bvit c\b", "hyaluronic acid": r"hyaluronic|hyaluronate",
           "salicylic acid": r"salicylic|\bbha\b", "glycolic/lactic": r"glycolic|lactic|mandelic|\baha\b",
           "azelaic acid": r"azelaic", "peptides": r"peptide", "ceramides": r"ceramide", "bakuchiol": r"bakuchiol",
           "snail mucin": r"snail|mucin", "centella": r"centella|cica|madecassoside", "tranexamic acid": r"tranexamic",
           "benzoyl peroxide": r"benzoyl", "squalane": r"squalane"}
SIZE = re.compile(r"(\d+(?:[.,]\d+)?)\s*(ml|mL|ML|fl\.?\s*oz|oz|g)\b")

def size_ml(text):
    """all sizes in a text, in ml (g counted as ml; oz -> 29.57 ml)"""
    out = []
    for n, u in SIZE.findall(text or ""):
        n = float(n.replace(",", ".")); u = u.lower().replace(" ", "").replace(".", "")
        ml = n * 29.5735 if "oz" in u else n
        if 3 <= ml <= 1000: out.append(round(ml, 1))
    return out

def cluster(sizes):
    """distinct sizes, treating values within 4% as the same (30 ml = 1.01 oz)"""
    out = []
    for x in sorted(sizes):
        if not out or x > out[-1] * 1.04: out.append(x)
    return out

def category(t):
    for c, rx in CATS:
        if re.search(rx, t, re.I): return c
    return ""

rows = []
for _, r in p.iterrows():
    title = r.title
    text_short = f"{title} {r.product_type}"
    if EXCLUDE.search(text_short) or EXCLUDE.search(r.product_type): continue
    cat = category(title) or category(r.product_type)
    if not cat: continue
    vv = v[(v.domain == r.domain) & (v.product_id == r.product_id)]
    if vv.empty: continue
    body = r.body
    for _, x in vv.iterrows():
        vt = " ".join(str(s) for s in (x.variant_title, x.option1, x.option2, x.option3))
        if re.search(r"refill|mini|travel|set|duo|bundle|value|jumbo|2[- ]?pack|3[- ]?pack|subscri", vt, re.I): continue
        s = size_ml(vt) or size_ml(title)
        src = "variant/title"
        if not s:
            bs = cluster(size_ml(body[:2500]))
            if len(bs) == 1 and len(vv) == 1: s, src = bs, "body"
        if not s: continue
        price = float(x.price or 0)
        if price < 4: continue   # free gifts, samples, placeholder prices
        txt = f"{title} {body}".lower()
        act = {a: int(bool(re.search(rx, txt))) for a, rx in ACTIVES.items()}
        conc = {}
        for a, rx in ACTIVES.items():
            m = re.search(r"(\d+(?:\.\d+)?)\s?%\s*(?:" + rx + ")", txt) or re.search(r"(?:" + rx + r")[^.%]{0,12}?(\d+(?:\.\d+)?)\s?%", txt)
            conc[a + "_pct"] = float(m.group(1)) if m and float(m.group(1)) <= 40 else np.nan
        rows.append(dict(domain=r.domain, brand=BRAND[r.domain], product_id=r.product_id, variant_id=x.variant_id, title=title,
                         variant=x.variant_title, category=cat, size_ml=s[0], size_src=src, price_usd=price,
                         available=x.available, price_per_ml=price / s[0], **act, **conc))
d = pd.DataFrame(rows)
# one row per product+size (drop duplicate colour/scent variants with same size and price)
d = d.drop_duplicates(["domain", "product_id", "size_ml", "price_usd"])
d.to_csv(HERE / "data" / "skincare_products.csv", index=False)
print(len(d), "rows,", d.product_id.nunique(), "products,", d.brand.nunique(), "brands")
print(d.brand.value_counts().to_string())
print(d.category.value_counts().to_string())
