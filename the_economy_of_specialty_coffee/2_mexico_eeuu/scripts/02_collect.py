"""Phase 2: collect all products of every seller.
Shopify -> /products.json ; WooCommerce -> Store API ; otherwise sitemap/HTML crawl of product pages
(JSON-LD + Squarespace ?format=json). Raw responses are saved under raw/<seller_id>/ with a manifest.json.
Sellers that already have raw/<id>/manifest.json are skipped (resumable). Use --force <id> to redo one."""
import json, re, sys, datetime, gzip, time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin, urlparse
import pandas as pd
from bs4 import BeautifulSoup
from common import get, OUT, RAW
HARD = re.compile(r"kapsel|capsul|mühle|grinder|maschine|machine|tasse|becher|filterpapier|waage|kocher|tamper|kurs|gutschein|tee(?![a-z])", re.I)

MAX_HTML_PAGES = 150
sel = pd.read_csv(OUT / "sellers_detect.csv", dtype=str).fillna("NA")
force = set(sys.argv[sys.argv.index("--force") + 1:]) if "--force" in sys.argv else set()

COFFEEISH = re.compile(r"kaffee|coffee|caf[eé]|caff[eè]|espresso|filter|bohne|grain|chicco|blend|origin|"
                       r"ethiop|kenya|colomb|brasil|brazil|guatem|hondur|peru|rwanda|burundi|salvador|"
                       r"nicaragua|mexic|costa|panama|bolivi|ecuador|yemen|indones|sumatra|uganda|tanzan|decaf", re.I)
PRODUCTISH = re.compile(r"/(products?|productos?|tienda|cafes|cafés|produkte?|produits?|prodotti|shop|store|boutique|negozio|p|item|artikel|marktplatz|marketplace|sortiment|kaffees|coffees|"
                        r"kaffee|coffee|cafe|caffe|espresso|filter)[/-]", re.I)


def save(d, name, text):
    (d / name).write_text(text, encoding="utf-8")


LOCAL_CUR = {"MX": "MXN", "US": "USD"}


def shopify(base, d, man):
    allp = []
    cur = LOCAL_CUR.get(man.get("market_country"), "USD")
    for page in range(1, 41):
        r, e = get(f"{base}/products.json?limit=250&page={page}")
        for wait in (60, 120, 240):   # HTTP 429: back off and retry (never faster than the polite delay)
            if e != "blocked_429":
                break
            time.sleep(wait)
            r, e = get(f"{base}/products.json?limit=250&page={page}")
        if r is None or r.status_code != 200:
            man["errors"].append(f"products.json page {page}: {e or r.status_code}")
            break
        save(d, f"shopify_p{page}.json", r.text)
        prods = r.json().get("products", [])
        allp += prods
        if len(prods) < 250:
            break
    man["n_items"] = len(allp)
    man["files"] = [f.name for f in d.glob("shopify_p*.json")]
    # currency of the shop (products.json has no currency): read from /cart.js or meta
    r, e = get(f"{base}/cart.js")
    if r is not None and r.status_code == 200:
        try:
            man["currency"] = r.json().get("currency")
        except Exception:
            pass


def woo(base, d, man):
    allp = []
    for page in range(1, 41):
        r, e = get(f"{base}/wp-json/wc/store/products?per_page=100&page={page}")
        if r is None or r.status_code != 200:
            if page == 1 or (r is not None and r.status_code not in (400, 404)):
                man["errors"].append(f"store api page {page}: {e or r.status_code}")
            break
        save(d, f"woo_p{page}.json", r.text)
        prods = r.json()
        allp += prods
        if len(prods) < 100:
            break
    # per-variation prices (Store API lists variation ids only)
    var_ids = []
    for p in allp:
        # variation prices are only needed when the variations do not all share one price
        blob = p.get("name", "") + " " + " ".join(c.get("name", "") for c in p.get("categories", [])) + " " + \
            " ".join(t.get("name", "") for a in p.get("attributes", []) for t in a.get("terms", []))
        if p.get("type") == "variable" and (p.get("prices") or {}).get("price_range") and not HARD.search(p.get("name", "")) \
                and (COFFEEISH.search(blob) or re.search(r"\d+\s?(?:g|gr|kg)(?![a-z])", blob, re.I)):
            var_ids += [v["id"] for v in p.get("variations", [])]
    variations = {}
    if var_ids:
        # all variations in pages of 100 (one request per 100 variations instead of one per variation)
        want = set(var_ids)
        for page in range(1, 121):
            r, e = get(f"{base}/wp-json/wc/store/products?type=variation&per_page=100&page={page}")
            if r is None or r.status_code != 200 or not r.text.strip().startswith("["):
                break
            vs = r.json()
            for v in vs:
                if v.get("id") in want:
                    variations[v["id"]] = v
            if len(vs) < 100 or want <= set(variations):
                break
        missing = [v for v in var_ids if v not in variations]
        for vid in missing[:300]:   # fallback: one request per variation
            r, e = get(f"{base}/wp-json/wc/store/products/{vid}")
            if r is not None and r.status_code == 200:
                variations[vid] = r.json()
            else:
                man["errors"].append(f"variation {vid}: {e or (r.status_code if r is not None else '')}")
    save(d, "woo_variations.json", json.dumps(variations, ensure_ascii=False))
    man["n_items"] = len(allp)
    man["n_variations"] = len(variations)


def sitemap_urls(base):
    urls, todo, seen = [], [base + "/sitemap.xml", base + "/sitemap_index.xml"], set()
    r, e = get(base + "/robots.txt", check_robots=False)
    if r is not None and r.status_code == 200:
        todo = re.findall(r"(?im)^sitemap:\s*(\S+)", r.text) + todo
    while todo and len(seen) < 25:
        sm = todo.pop(0)
        if sm in seen:
            continue
        seen.add(sm)
        r, e = get(sm)
        if r is None or r.status_code != 200:
            continue
        txt = r.text
        if sm.endswith(".gz"):
            try:
                txt = gzip.decompress(r.content).decode("utf-8", "ignore")
            except Exception:
                pass
        locs = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", txt)
        if "<sitemapindex" in txt:
            # product sitemaps first
            locs.sort(key=lambda u: 0 if re.search(r"product|produkt|shop|store", u, re.I) else 1)
            todo += [l for l in locs if not re.search(r"image|video|tag|author|blog|post-sitemap|categor", l, re.I)]
        else:
            urls += locs
    return list(dict.fromkeys(u.replace("&amp;", "&") for u in urls))


def link_crawl(base, d):
    """Fallback when there is no sitemap: homepage + shop-like pages, one level deep."""
    r, e = get(base)
    if r is None or r.status_code != 200:
        return []
    s = BeautifulSoup(r.text, "lxml")
    host = urlparse(base).netloc
    links = {urljoin(base, a["href"]).split("#")[0] for a in s.find_all("a", href=True)}
    links = {l for l in links if urlparse(l).netloc == host}
    hubs = [l for l in links if re.search(r"shop|store|boutique|kaffee|coffee|caf|produkt|product|negozio|sortiment", l, re.I)][:12]
    for h in hubs:
        r, e = get(h)
        if r is not None and r.status_code == 200:
            s = BeautifulSoup(r.text, "lxml")
            links |= {urljoin(h, a["href"]).split("#")[0] for a in s.find_all("a", href=True)
                      if urlparse(urljoin(h, a["href"])).netloc == host}
    return sorted(links)


def jsonld_products(html):
    out = []
    for m in re.finditer(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', html, re.S | re.I):
        try:
            data = json.loads(m.group(1).strip())
        except Exception:
            continue
        stack = data if isinstance(data, list) else [data]
        while stack:
            x = stack.pop()
            if isinstance(x, dict):
                t = x.get("@type")
                if t == "Product" or (isinstance(t, list) and "Product" in t) or t == "ProductGroup":
                    out.append(x)
                for v in x.values():
                    if isinstance(v, (list, dict)):
                        stack.append(v)
            elif isinstance(x, list):
                stack += x
    return out


def html_collect(base, d, man, platform):
    urls = sitemap_urls(base)
    man["sitemap_urls"] = len(urls)
    method = "sitemap+HTML"
    if not urls:
        urls = link_crawl(base, d)
        method = "link-crawl+HTML"
    host = urlparse(base).netloc.replace("www.", "")
    urls = [u for u in urls if urlparse(u).netloc.replace("www.", "") == host
            and not re.search(r"\.(jpg|jpeg|png|webp|pdf|svg)$|/blog|/news|/tag/|/author/|/cart|/checkout|/account|/konto|/login", u, re.I)]
    # drop translated duplicates of the same page (/de/x, /en/x, /fr/x ...): keep the first language seen
    seen_paths, dedup = set(), []
    for u in urls:
        k = re.sub(r"^/(de|en|fr|it|es|es-mx|en-us|en-mx|de-ch|fr-ch|it-ch|en-ch)(?=/|$)", "", urlparse(u).path.rstrip("/"))
        if k not in seen_paths:
            seen_paths.add(k); dedup.append(u)
    urls = dedup
    prodlike = [u for u in urls if PRODUCTISH.search(urlparse(u).path)]
    pool = prodlike if prodlike else urls
    # coffee-looking URLs first
    pool.sort(key=lambda u: 0 if COFFEEISH.search(urlparse(u).path) else 1)
    pool = pool[:MAX_HTML_PAGES]
    man["method"] = method
    pages, n_prod, catalog, n_cat = [], 0, [], 0
    (d / "html").mkdir(exist_ok=True)
    for i, u in enumerate(pool):
        r, e = get(u)
        if r is None or r.status_code != 200:
            man["errors"].append(f"{u}: {e or (r.status_code if r is not None else '')}")
            if e and e.startswith("blocked"):
                break  # do not insist on a blocking site
            continue
        prods = jsonld_products(r.text)
        sq = None
        if platform == "Squarespace" and ("/shop/" in u or "/p/" in u or prods):
            rr, ee = get(u + ("&" if "?" in u else "?") + "format=json")
            if rr is not None and rr.status_code == 200 and rr.text.startswith("{"):
                sq = rr.json().get("item")
        is_prod = bool(prods) or bool(sq) or re.search(r'property="og:type"\s+content="(?:og:)?product"', r.text, re.I)
        if not is_prod:
            # price-list / catalogue pages without product schema (several coffees + CHF prices on one page)
            txt = BeautifulSoup(r.text, "lxml").get_text(" ", strip=True)
            if n_cat < 30 and len(re.findall(r"(?:MXN|USD|US\$|\$)\s?\d+[.,]?\d*|\d+[.,]\d{2}\s?(?:MXN|USD|mxn)", txt)) >= 1 \
                    and COFFEEISH.search(txt) and re.search(r"\d+\s?(?:g|gr|kg|oz|lbs?)(?![a-z])", txt, re.I):
                fn = f"html/cat_{n_cat:03d}.html"
                save(d, fn, r.text)
                catalog.append({"url": r.url, "file": fn})
                n_cat += 1
            continue
        fn = f"html/{len(pages):04d}.html"
        save(d, fn, r.text)
        if sq:
            save(d, fn.replace(".html", "_sqs.json"), json.dumps(sq, ensure_ascii=False))
        pages.append({"url": r.url, "file": fn, "jsonld": prods, "squarespace": bool(sq)})
        n_prod += 1
    save(d, "html_pages.json", json.dumps(pages, ensure_ascii=False))
    save(d, "catalog_pages.json", json.dumps(catalog, ensure_ascii=False))
    man["n_items"] = n_prod
    man["n_catalog_pages"] = n_cat
    man["pages_visited"] = len(pool)


SHOP_HOSTS = re.compile(r"shop|store|boutique|negozio|myshopify|ecwid|sumupstore|square\.site|webshop", re.I)


def external_shop(base, d, row):
    """Seller homepage links to a separate e-shop domain (e.g. derkaffee.ch -> derkaffeeshop.ch)."""
    f = d / "homepage.html"
    if not f.exists():
        return None
    host = urlparse(base).netloc.replace("www.", "")
    stem = re.split(r"[.-]", host)[0]
    cands = []
    for h in re.findall(r'href="(https?://[^"]+)"', f.read_text(encoding="utf-8")):
        hh = urlparse(h).netloc.lower().replace("www.", "")
        if not hh or hh == host or re.search(r"instagram|facebook|google|youtube|linkedin|twitter|tiktok|paypal|"
                                             r"wordpress|wix|jimdo|competethemes|cloudfront|fonts|gstatic|tools\.", hh):
            continue
        if SHOP_HOSTS.search(hh) and (stem[:5] in hh.replace("-", "") or "myshopify" in hh or "ecwid" in hh):
            cands.append(f"https://{urlparse(h).netloc}")
    return cands[0] if cands else None


def probe_api(base):
    r, e = get(base + "/products.json?limit=1")
    if r is not None and r.status_code == 200 and r.text.strip().startswith("{") and '"products"' in r.text[:50]:
        return "shopify"
    r, e = get(base + "/wp-json/wc/store/products?per_page=1")
    if r is not None and r.status_code == 200 and r.text.strip().startswith("["):
        return "woo"
    return None


def run(row):
    sid = row["seller_id"]
    d = RAW / sid
    d.mkdir(exist_ok=True)
    if (d / "manifest.json").exists() and sid not in force:
        old = json.loads((d / "manifest.json").read_text(encoding="utf-8"))
        redo = "--redo-empty" in sys.argv and "HTML" in old.get("method", "") and old.get("n_items", 0) == 0 \
            and not old.get("n_catalog_pages") and not any("blocked" in e for e in old.get("errors", []))
        if not redo and "--probe-html" in sys.argv and "HTML" in old.get("method", "") \
                and not any("blocked" in e for e in old.get("errors", [])):
            redo = probe_api(old.get("shop_domain") or old["base"]) is not None
        if not redo:
            return
    man = {"seller_id": sid, "name": row["name"], "base": row["final_url"], "platform": row["platform"],
           "market_country": row["market_country"],
           "method": "NA", "n_items": 0, "errors": [], "started": datetime.datetime.now().isoformat(timespec="seconds")}
    base = row["final_url"]
    try:
        if row["specialty_flag"] == "no":
            man["method"] = "skipped (not specialty)"
        elif base == "NA" or row["detect_error"] != "NA":
            man["method"] = "skipped (" + (row["detect_error"] if row["detect_error"] != "NA" else "no site") + ")"
        elif row["api"] == "shopify_products_json":
            man["method"] = "API (Shopify products.json)"
            shopify(base, d, man)
        elif row["api"] == "woo_store_api":
            man["method"] = "API (WooCommerce Store API)"
            woo(base, d, man)
        elif probe_api(base):
            # homepage did not reveal the platform, but the structured API answers
            if probe_api(base) == "shopify":
                man["method"] = "API (Shopify products.json, found by probe)"
                shopify(base, d, man)
            else:
                man["method"] = "API (WooCommerce Store API, found by probe)"
                woo(base, d, man)
        else:
            shop = external_shop(base, d, row)
            if shop:
                man["shop_domain"] = shop
                api = probe_api(shop)
                if api == "shopify":
                    man["method"] = "API (Shopify products.json, separate shop domain)"
                    shopify(shop, d, man)
                elif api == "woo":
                    man["method"] = "API (WooCommerce Store API, separate shop domain)"
                    woo(shop, d, man)
                else:
                    html_collect(shop, d, man, row["platform"])
                    man["method"] += " (separate shop domain)"
            else:
                html_collect(base, d, man, row["platform"])
    except Exception as ex:
        man["errors"].append(f"crash: {type(ex).__name__}: {ex}")
    man["finished"] = datetime.datetime.now().isoformat(timespec="seconds")
    save(d, "manifest.json", json.dumps(man, ensure_ascii=False, indent=1))
    print(sid, row["name"][:30], man["method"], man["n_items"], len(man["errors"]), "errors", flush=True)


rows = [r for _, r in sel.iterrows()]
with ThreadPoolExecutor(10) as ex:
    list(ex.map(run, rows))
print("done")

