"""Phase 1b: visit each seller's homepage (robots.txt respected), detect e-shop platform,
test the structured product APIs, and write output/sellers.csv + output/scraping_log_detect.csv."""
import re, json, csv, datetime, sys
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse
import pandas as pd
from bs4 import BeautifulSoup
from common import get, robots_ok, DATA, OUT, RAW, base_url

seed = pd.concat([pd.read_csv(DATA / "sellers_seed_mx.txt", dtype=str), pd.read_csv(DATA / "sellers_seed_us.txt", dtype=str)],
                 ignore_index=True).fillna("NA").replace("", "NA")
ONLY = set(sys.argv[1:])   # optional: re-detect only these seller ids (others kept from the previous run)


# The crawler runs from a European IP: some US shops redirect to their EU store (prices in EUR).
# The home-market (US) store is used instead; its products.json is served in the base currency (USD).
GEO_OVERRIDE = {"U038": "https://onyxcoffeelab.com"}


def detect(html, headers):
    h = html.lower()
    hd = {k.lower(): v.lower() for k, v in headers.items()}
    if "cdn.shopify.com" in h or "shopify.theme" in h or "x-shopify-stage" in hd or "x-shopid" in hd:
        return "Shopify"
    if "woocommerce" in h or "wc-block" in h or "/wp-content/plugins/woocommerce" in h:
        return "WooCommerce"
    if "wp-content" in h:
        return "WordPress (no WooCommerce detected)"
    for key, name in [("static.wixstatic.com", "Wix"), ("mitiendanube", "Tiendanube"), ("nuvemshop", "Tiendanube"), ("bigcommerce", "BigCommerce"), ("vtex", "VTEX"), ("jumpseller", "Jumpseller"), ("squarespace", "Squarespace"), ("shopware", "Shopware"),
                      ("magento", "Magento"), ("prestashop", "PrestaShop"), ("webflow", "Webflow"),
                      ("jimdo", "Jimdo"), ("ecwid", "Ecwid"), ("odoo", "Odoo"), ("weebly", "Weebly"),
                      ("mycommerce", "MyCommerce"), ("gambio", "Gambio"), ("strato", "Strato"), ("sumup", "SumUp"),
                      ("wizishop", "WiziShop"), ("bigcommerce", "BigCommerce"), ("hostpoint", "Hostpoint"),
                      ("nuxt", "custom (Nuxt)"), ("__next", "custom (Next.js)")]:
        if key in h:
            return name
    return "other/unknown"


def year_founded(text):
    m = re.search(r"(?:seit|depuis|since|desde|fundad[oa]\s+en|est\.?|established(?:\s+in)?|dal|gegründet(?:\s+\w+)?|fondée?\s+en|founded\s+in)\s+(1[89]\d\d|20[0-2]\d)", text, re.I)
    return m.group(1) if m else "NA"


def one(row):
    rec = dict(row)
    rec.update(final_url="NA", http_status="NA", platform="NA", api="NA", language_of_site="NA",
               founded_year="NA", detect_error="", date_checked=datetime.date.today().isoformat())
    if row["url"] == "NA" or row["specialty_flag"] == "no":
        rec["detect_error"] = "no_url" if row["url"] == "NA" else "excluded_not_specialty"
        return rec
    url = row["url"] if row["url"].startswith("http") else "https://" + row["url"]
    r, err = get(url)
    if r is None:
        rec["detect_error"] = err
        return rec
    rec["http_status"] = r.status_code
    rec["final_url"] = base_url(r.url)
    if row["seller_id"] in GEO_OVERRIDE:   # geo-IP redirect to a foreign store: use the home-market store
        rec["final_url"] = GEO_OVERRIDE[row["seller_id"]]
    if err or r.status_code >= 400:
        rec["detect_error"] = err or f"http_{r.status_code}"
        return rec
    d = RAW / str(row["seller_id"]); d.mkdir(exist_ok=True)
    (d / "homepage.html").write_text(r.text, encoding="utf-8")
    soup = BeautifulSoup(r.text, "lxml")
    rec["language_of_site"] = (soup.html.get("lang", "NA")[:2] if soup.html else "NA") or "NA"
    rec["platform"] = detect(r.text, r.headers)
    rec["founded_year"] = year_founded(soup.get_text(" ", strip=True))
    base = rec["final_url"]
    # Probe structured APIs (both: platform detection on the homepage is not always conclusive)
    if rec["platform"] in ("Shopify", "other/unknown"):
        rr, e = get(base + "/products.json?limit=1")
        if rr is not None and rr.status_code == 200 and rr.text.strip().startswith("{") and '"products"' in rr.text[:50]:
            rec["platform"], rec["api"] = "Shopify", "shopify_products_json"
        elif rec["platform"] == "Shopify":
            rec["api"] = f"none ({e or (rr.status_code if rr is not None else '')})"
    if rec["platform"].startswith(("WooCommerce", "WordPress")):
        rr, e = get(base + "/wp-json/wc/store/products?per_page=1")
        if rr is not None and rr.status_code == 200 and rr.text.strip().startswith("["):
            rec["platform"], rec["api"] = "WooCommerce", "woo_store_api"
        else:
            rec["api"] = f"none ({e or (rr.status_code if rr is not None else '')})"
    if rec["api"] == "NA":
        rec["api"] = "none"
    print(row["seller_id"], row["name"][:30], rec["platform"], rec["api"], flush=True)
    return rec


todo = [r for _, r in seed.iterrows() if not ONLY or r["seller_id"] in ONLY]
with ThreadPoolExecutor(10) as ex:
    recs = list(ex.map(one, todo))
df = pd.DataFrame(recs).astype(str).replace({"": "NA", "nan": "NA"})
if ONLY and (OUT / "sellers_detect.csv").exists():
    old = pd.read_csv(OUT / "sellers_detect.csv", dtype=str).fillna("NA")
    df = pd.concat([old[~old.seller_id.isin(ONLY)], df.astype(str)], ignore_index=True)
    df = df.set_index("seller_id").loc[[s for s in seed.seller_id if s in set(df.seller_id)]].reset_index()
df.to_csv(OUT / "sellers_detect.csv", index=False, encoding="utf-8")
print(df.platform.value_counts(dropna=False).to_string())
print(df.detect_error.value_counts().to_string())


