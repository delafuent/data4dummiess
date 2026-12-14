"""Phase 5: scraping_log.csv, sellers.csv (CH + MX + US), outliers_to_review.csv, rows_missing_weight.csv and
qc_report.md (coverage by seller and country, % missing by variable and country, price/kg in USD, outliers,
limitations, sellers that failed or blocked and why)."""
import json, datetime
import numpy as np
import pandas as pd
from common import RAW, OUT, ROOT

SW = ROOT.parent / "1_suiza" / "output"
det = pd.read_csv(OUT / "sellers_detect.csv", dtype=str).fillna("NA")
cnt = pd.read_csv(OUT / "extract_counts.csv", dtype={"seller_id": str})
exc = pd.read_csv(OUT / "excluded_products.csv", na_values="NA", keep_default_na=False)
intl = pd.read_csv(OUT / "coffees_international.csv", na_values="NA", keep_default_na=False, low_memory=False)
intl["seller_id"] = intl.seller_id.astype(str)
cof = intl[intl.market_country.isin(["MX", "US"])].copy()

# ------------------------------------------------------------------ scraping log (MX + US)
WHY = {"robots_disallow": "robots.txt disallows the crawler", "blocked_403": "HTTP 403 (bot protection) - not insisted",
       "blocked_429": "HTTP 429 rate limit", "exception:ConnectionError": "domain does not resolve / no website at this address",
       "exception:ConnectTimeout": "connection timeout", "http_404": "no website (404)",
       "excluded_not_specialty": "not collected: commercial / non-specialty brand or duplicate business"}
NOTE = {"U062": "content-signal reservations in robots.txt and no structured product data (Next.js app); not collected",
        "U038": "geo-IP redirect to the EU store (onyxcoffeelab.eu); the US store onyxcoffeelab.com was used"}
log = []
for _, s in det.iterrows():
    f = RAW / s.seller_id / "manifest.json"
    m = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    c = cnt[cnt.seller_id == s.seller_id]
    errs = m.get("errors", [])
    nrows = int((cof.seller_id == s.seller_id).sum())
    blocked = [e for e in errs if "blocked" in e] + ([s.detect_error] if "blocked" in s.detect_error else [])
    if nrows:
        status = "ok"
    elif s.detect_error != "NA":
        status = "failed: " + WHY.get(s.detect_error, s.detect_error)
    elif "HTML" in m.get("method", "") and m.get("n_items", 0) == 0:
        status = "failed: no product pages with structured data / no online shop found"
    else:
        status = "failed: no roasted-coffee products after classification"
    if s.seller_id in NOTE:
        status += " (" + NOTE[s.seller_id] + ")"
    log.append({
        "seller_id": s.seller_id, "seller_name": s["name"], "market_country": s.market_country,
        "site": m.get("shop_domain") or (s.final_url if s.final_url != "NA" else s.url),
        "platform": s.platform, "method": m.get("method", "not collected"),
        "date": (m.get("finished") or s.date_checked)[:10],
        "n_items_downloaded": m.get("n_items", 0), "n_catalog_pages": m.get("n_catalog_pages", 0),
        "n_products_found": int(c.n_products_found.iloc[0]) if len(c) else 0,
        "n_coffee_products": int(cof[cof.seller_id == s.seller_id].product_id.nunique()),
        "n_excluded": int(c.n_excluded.iloc[0]) if len(c) else 0,
        "excluded_by_reason": c.excluded_by_reason.iloc[0] if len(c) and isinstance(c.excluded_by_reason.iloc[0], str) else "",
        "n_rows_in_coffees_csv": nrows, "status": status,
        "blocked": "; ".join(blocked) if blocked else "",
        "robots_disallowed": "yes" if any("robots" in e for e in errs + [s.detect_error]) else "",
        "errors": " | ".join(([s.detect_error] if s.detect_error != "NA" else []) + errs[:5])[:500],
    })
log = pd.DataFrame(log)
log.to_csv(OUT / "scraping_log.csv", index=False, encoding="utf-8")

# ------------------------------------------------------------------ sellers.csv (Swiss columns + market_country)
sw = pd.read_csv(SW / "sellers.csv", dtype=str).fillna("NA")
SCOLS = list(sw.columns)
sw["market_country"] = "CH"
mu = det.rename(columns={"name": "seller_name", "platform": "eshop_platform", "found_via": "how_found"})
mu = mu.merge(log[["seller_id", "method", "n_coffee_products", "n_rows_in_coffees_csv", "blocked", "status"]], on="seller_id", how="left")
mu = mu[SCOLS + ["market_country", "status"]]
allsel = pd.concat([sw, mu], ignore_index=True)
allsel.to_csv(OUT / "sellers.csv", index=False, encoding="utf-8", na_rep="NA")

# ------------------------------------------------------------------ outliers / missing weights
q = cof.price_per_kg_usd
out = cof[(q > 300) | (q < 10)]
out[["seller_id", "seller_name", "market_country", "product_name", "variant_title", "price_original", "currency_original",
     "weight_g", "weight_raw", "price_per_kg_usd", "url"]].to_csv(OUT / "outliers_to_review.csv", index=False, encoding="utf-8", na_rep="NA")
hp = cof.price_original.notna()
cof[hp & cof.weight_g.isna()][["seller_id", "seller_name", "market_country", "product_name", "variant_title", "price_original",
                               "currency_original", "url"]].to_csv(OUT / "rows_missing_weight.csv", index=False, encoding="utf-8", na_rep="NA")

# ------------------------------------------------------------------ report
def md(df_):
    return df_.to_markdown()


L = [f"# QC report — specialty coffee prices, Mexico & United States (+ Swiss reference)\n\nGenerated {datetime.date.today().isoformat()}. "
     "Collection 2026-12-13 (MX/US); Swiss data 2026-12-06 (unchanged, read-only).\n"]
L.append("## 1. Coverage by country\n")
rows = []
for mc, d in intl.groupby("market_country", sort=False):
    sel = log[log.market_country == mc] if mc != "CH" else None
    rows.append({"market": mc,
                 "sellers attempted": len(sel) if sel is not None else len(sw),
                 "sellers not collected (non-specialty / duplicate)": int((sel.status.str.contains("non-specialty")).sum()) if sel is not None else int((sw.specialty_flag == "no").sum()),
                 "sellers with coffee rows": d.seller_id.nunique(),
                 "products": d.drop_duplicates(["seller_id", "product_id"]).shape[0], "rows (product x format)": len(d),
                 "% in stock": round(100 * (d.in_stock == True).mean(), 1),
                 "% on sale": round(100 * (d.on_sale == True).mean(), 1),
                 "rows with subscription price": int(d.subscription_price_chf.notna().sum()),
                 "median USD/kg": round(d.price_per_kg_usd.median(), 1)})
L.append(pd.DataFrame(rows).set_index("market").T.to_markdown())
L.append("\nNote: many US Shopify stores keep past lots published as sold-out products (e.g. Sey, Proud Mary, Onyx, Hydrangea). "
         "They are kept (in_stock = FALSE) as in the Swiss file; filter on `in_stock` for current-offer analyses.\n")
L.append("## 2. Coverage by seller (MX and US)\n")
cov = log[["seller_id", "seller_name", "market_country", "platform", "method", "n_items_downloaded", "n_coffee_products",
           "n_rows_in_coffees_csv", "status"]].copy()
L.append(cov.to_markdown(index=False))
L.append("\n## 3. Sellers that failed, were blocked or were not collected\n")
L.append(log[log.status != "ok"][["seller_id", "seller_name", "market_country", "site", "status"]].to_markdown(index=False))
L.append("\n## 4. Excluded items by reason (MX + US)\n")
exc["mc"] = exc.seller_id.astype(str).str[0].map({"M": "MX", "U": "US"})
L.append(exc.groupby(["reason", "mc"]).size().unstack(fill_value=0).to_markdown())
L.append("\n## 5. Missing values by variable and country (% NA over rows)\n")
L.append("For flags (decaf, organic, fairtrade, rainforest_alliance, direct_trade) NA means *not mentioned on the page*.\n")
skip = {"raw_text", "raw_file"}
miss = intl[[c for c in intl.columns if c not in skip]].isna().groupby(intl.market_country).mean().T * 100
miss = miss[["CH", "MX", "US"]].round(1)
L.append(miss.to_markdown())
key = {"weight_g": "peso", "price_original": "precio", "price_per_kg_usd": "precio/kg USD", "origin_country": "origen",
       "variety": "variedad", "process": "proceso", "altitude_mean_m": "altitud", "tasting_notes_list": "notas de cata",
       "roast_level": "tueste", "producer_name": "productor", "origin_farm_or_station": "finca/estación", "cupping_score": "puntaje SCA"}
L.append("\n### Coverage of key hedonic variables (% of rows with a value)\n")
L.append((100 - miss.loc[list(key)]).rename(index=key).round(1).to_markdown())
L.append("\n## 6. Price per kg (USD, ECB reference rates)\n")
L.append(intl.groupby("market_country").price_per_kg_usd.describe(percentiles=[.05, .25, .5, .75, .95]).round(1).loc[["CH", "MX", "US"]].to_markdown())
bins = [0, 10, 20, 30, 40, 50, 60, 80, 100, 150, 200, 300, np.inf]
lab = [f"{a}-{b}" if b != np.inf else f"{a}+" for a, b in zip(bins[:-1], bins[1:])]
h = pd.crosstab(pd.cut(intl.price_per_kg_usd, bins, labels=lab, right=False), intl.market_country)[["CH", "MX", "US"]]
L.append("\nDistribution (rows per USD/kg bin):\n")
L.append(h.to_markdown())
L.append(f"\n- MX/US rows with price/kg > 300 USD or < 10 USD: **{len(out)}** (outliers_to_review.csv). Reviewed: the high values are "
         "almost all Gesha / Best of Panama / competition lots sold in 50–125 g formats (Hydrangea, Proud Mary, Onyx, Sey); one "
         "is a placeholder price published by the shop (U026 'Eugenioides … Finca Immaculada' 4 oz at 94 218.95 USD) and should "
         "be dropped in analysis. Values < 10 USD/kg are Mexican commercial-grade coffees. Nothing was removed or edited.")
L.append(f"- MX/US rows with a price but no weight: **{int((hp & cof.weight_g.isna()).sum())}** (rows_missing_weight.csv; weight not stated in "
         "variant/name/description — never imputed).")
L.append(f"- MX/US rows without a price (sold-out placeholders at 0.00 or price not published): **{int((~hp).sum())}**.")
L.append("\n## 7. Exchange rates\n")
L.append("ECB euro reference rates (eurofxref-hist), cross via EUR, rate of the scraping date or the last ECB business day before it "
         "(data/fx_rates.csv). `fx_rate` = USD per 1 unit of local currency (1 for USD); *_chf columns of MX/US rows use the same "
         "ECB date. Swiss rows: date_scraped 2026-12-06 (Saturday) -> ECB 2026-12-04.\n")
L.append(intl.groupby(["market_country", "currency_original", "fx_date"]).fx_rate.first().to_frame().to_markdown())
L.append("\n## 8. Limits\n")
L.append("""- Public catalogue data only (no login, no paywall); robots.txt honoured; ≥ 3 s between requests to the same host. The crawler ran from a European IP: Shopify `products.json` returns base-currency (USD / MXN) prices, but `/cart.js` and rendered pages are localised by IP (EUR), so cart currency was not used and the home-market currency was assigned (see codebook).
- Onyx Coffee Lab redirects European visitors to onyxcoffeelab.eu; the US store (onyxcoffeelab.com) was collected instead.
- Shopify `products.json` is paginated (250/page); a few large catalogues hit HTTP 429 and were retried with back-off. If a page still failed it is listed in `scraping_log.csv` (errors) and the catalogue is truncated (oldest products).
- Subscription prices in US Shopify stores are mostly sold through "selling plans", which `products.json` does not expose: `subscription_price_chf` is only filled when the shop publishes a separate subscription product/variant. It is therefore under-reported in the US.
- Mexican roasters are smaller and more heterogeneous: several sites have no online shop (cafés only) or only a WhatsApp / Instagram order channel; commercial brands (supermarket / chains) are kept in sellers.csv with `specialty_flag = no` and not collected, borderline brands are collected with `specialty_flag = partial`.
- Text variables (variety, process, altitude, tasting notes, producer) come from rule-based parsing of the product description; confidence columns (`*_confidence`: alta = labelled field, media = name / near keyword, baja = free text) must be used for robustness checks. No manual QC sample was reviewed yet for MX/US (the Swiss file had three rounds).
- No value was imputed: NA = not stated on the page (or not parseable).""")
(OUT / "qc_report.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L[:12]))
