"""Phase 4: sellers.csv, scraping_log.csv, outliers/duplicates for manual review, QC sample, quality_report.md."""
import json, re, unicodedata, datetime
import pandas as pd
import numpy as np
from common import RAW, OUT

det = pd.read_csv(OUT / "sellers_detect.csv", dtype=str).fillna("NA")
cof = pd.read_csv(OUT / "coffees.csv", na_values="NA", keep_default_na=False, low_memory=False)
exc = pd.read_csv(OUT / "excluded_products.csv", na_values="NA", keep_default_na=False)
cnt = pd.read_csv(OUT / "extract_counts.csv", dtype={"seller_id": str})

# ------------------------------------------------------------------ scraping log + sellers.csv
log = []
for _, s in det.iterrows():
    f = RAW / s.seller_id / "manifest.json"
    m = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    c = cnt[cnt.seller_id == s.seller_id]
    errs = m.get("errors", [])
    blocked = [e for e in errs if "blocked" in e] + ([s.detect_error] if "blocked" in s.detect_error else [])
    log.append({
        "seller_id": int(s.seller_id), "seller_name": s["name"], "site": m.get("shop_domain") or (s.final_url if s.final_url != "NA" else s.url),
        "platform": s.platform, "method": m.get("method", "not collected"),
        "date": (m.get("finished") or s.date_checked)[:10],
        "n_items_downloaded": m.get("n_items", 0), "n_catalog_pages": m.get("n_catalog_pages", 0),
        "n_products_found": int(c.n_products_found.iloc[0]) if len(c) else 0,
        "n_coffee_products": int(c.n_coffee_products.iloc[0]) if len(c) else 0,
        "n_excluded": int(c.n_excluded.iloc[0]) if len(c) else 0,
        "excluded_by_reason": c.excluded_by_reason.iloc[0] if len(c) and isinstance(c.excluded_by_reason.iloc[0], str) else "",
        "n_rows_in_coffees_csv": int((cof.seller_id == int(s.seller_id)).sum()),
        "blocked": "; ".join(blocked) if blocked else "",
        "robots_disallowed": "yes" if any("robots" in e for e in errs + [s.detect_error]) else "",
        "errors": " | ".join(([s.detect_error] if s.detect_error != "NA" else []) + errs[:5])[:500],
    })
log = pd.DataFrame(log)
log.to_csv(OUT / "scraping_log.csv", index=False, encoding="utf-8")

sellers = det[["seller_id", "name", "type", "city", "canton", "url", "final_url", "platform", "api", "founded_year",
               "roasts_own", "specialty_flag", "exclusion_reason", "found_via", "language_of_site"]].copy()
sellers["seller_id"] = sellers.seller_id.astype(int)
sellers = sellers.merge(log[["seller_id", "method", "n_coffee_products", "n_rows_in_coffees_csv", "blocked"]], on="seller_id", how="left")
sellers = sellers.rename(columns={"name": "seller_name", "platform": "eshop_platform", "found_via": "how_found"})
sellers.to_csv(OUT / "sellers.csv", index=False, encoding="utf-8", na_rep="NA")

# ------------------------------------------------------------------ outliers, duplicates, QC sample
cof["ppk"] = cof.price_per_kg_chf
out = cof[(cof.ppk > 300) | (cof.ppk < 20)]
out[["seller_id", "seller_name", "product_name", "variant_title", "price_chf", "weight_g", "weight_raw", "price_per_kg_chf", "url"]] \
    .to_csv(OUT / "outliers_to_review.csv", index=False, encoding="utf-8", na_rep="NA")


def norm(s):
    s = unicodedata.normalize("NFKD", str(s).lower()).encode("ascii", "ignore").decode()
    s = re.sub(r"\b(\d+\s?(g|kg|gr)|bio|organic|espresso|filter|bohnen|beans|whole bean|ground|gemahlen|coffee|kaffee|cafe|caffe)\b", " ", s)
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


prod = cof.drop_duplicates(["seller_id", "product_id"]).copy()
prod["key"] = prod.product_name.map(norm) + " | " + prod.origin_country.fillna("")
dups = prod[prod.key.str.len() > 8].groupby("key").filter(lambda g: g.seller_id.nunique() > 1)
dups = dups[["key", "seller_id", "seller_name", "seller_type", "roaster_name", "product_name", "origin_country", "url"]].sort_values("key")
dups.to_csv(OUT / "duplicates_across_sellers.csv", index=False, encoding="utf-8", na_rep="NA")
# resale: product at a 'tienda' whose roaster_name matches another seller
names = {norm(n) for n in det.name}
resale = prod[(prod.seller_type == "tienda") & (prod.roaster_name.map(norm) != prod.seller_name.map(norm)) & prod.roaster_name.map(lambda r: norm(r) in names)]

qc = prod.sample(min(30, len(prod)), random_state=2026)  # round 2 (round 1 used 42, before the QC fixes)
qc_cols = ["seller_id", "seller_name", "product_id", "product_name", "url", "price_chf", "weight_g", "origin_country", "is_blend",
           "variety", "process", "altitude_mean_m", "tasting_notes_list", "roast_level", "intended_use", "decaf", "organic",
           "cupping_score", "raw_file"]
# fresh random sample of the current file, for further manual checks (rounds 1-3 are kept in qc_sample_30_round*.csv)
qc[qc_cols].to_csv(OUT / "qc_sample_30_unreviewed.csv", index=False, encoding="utf-8", na_rep="NA")

# ------------------------------------------------------------------ report
skip = {"ppk", "raw_text", "raw_file"}
miss = cof[[c for c in cof.columns if c not in skip]].isna().mean().sort_values()
key_vars = ["price_chf", "weight_g", "price_per_kg_chf", "on_sale", "in_stock", "origin_country", "is_blend", "variety", "process",
            "altitude_mean_m", "harvest_year", "cupping_score", "tasting_notes_list", "roast_level", "intended_use", "decaf",
            "organic", "fairtrade", "direct_trade", "grind_options", "lot_type", "producer_name", "origin_region"]
q = cof.ppk.dropna()
hist = np.histogram(q.clip(upper=300), bins=[0, 20, 30, 40, 50, 60, 80, 100, 150, 200, 300.1])
L = []
L.append(f"# Quality report — Swiss specialty coffee price database\n\nGenerated {datetime.date.today().isoformat()}.\n")
L.append("## Coverage\n")
L.append(f"- Sellers in inventory: **{len(det)}** ({(det.specialty_flag=='yes').sum()} specialty, {(det.specialty_flag=='uncertain').sum()} uncertain, {(det.specialty_flag=='no').sum()} excluded as non-specialty)")
L.append(f"- Sellers with at least one coffee row: **{cof.seller_id.nunique()}**")
L.append(f"- Coffee products: **{len(prod)}**; rows (product × format): **{len(cof)}**")
L.append(f"- Items downloaded and excluded as non-coffee or out of scope: **{len(exc)}** (see excluded_products.csv)\n")
L.append("Sellers by e-shop platform (all inventory):\n")
L.append(det.platform.replace("NA", "no website / not reachable").value_counts().to_frame("n").to_markdown())
L.append("\nSellers with coffee rows, by collection method:\n")
L.append(log[log.n_rows_in_coffees_csv > 0].method.value_counts().to_frame("n").to_markdown())
L.append("\nSellers by canton (inventory):\n")
L.append(det.canton.replace("NA", "unknown").value_counts().to_frame("n").T.to_markdown())
L.append("\nExcluded items by reason:\n")
L.append(exc.reason.value_counts().to_frame("n").to_markdown())
L.append("\n## Price per kg (CHF)\n")
L.append(q.describe(percentiles=[.05, .25, .5, .75, .95]).round(1).to_frame("price_per_kg_chf").T.to_markdown())
L.append("\nDistribution (price_per_kg_chf, values >300 grouped in the last bin):\n")
L.append("| bin | n |\n|---|---|")
for a, b, n in zip(hist[1][:-1], hist[1][1:], hist[0]):
    L.append(f"| {a:.0f}–{min(b,300):.0f}{'+' if b > 300 else ''} | {n} {'█' * int(60 * n / max(hist[0].max(), 1))} |")
L.append(f"\n- Rows with price/kg > 300 CHF: **{(q > 300).sum()}**; < 20 CHF: **{(q < 20).sum()}** → listed in outliers_to_review.csv")
L.append("\n## Integrity checks\n")
has_price = cof.price_chf.notna()
L.append(f"- Rows with a CHF price: {has_price.sum()} / {len(cof)}")
L.append(f"- Rows with price but **no weight_g**: **{(has_price & cof.weight_g.isna()).sum()}** (price_per_kg cannot be computed; listed in rows_missing_weight.csv)")
L.append(f"- Rows with price and weight but no price_per_kg: {(has_price & cof.weight_g.notna() & cof.ppk.isna()).sum()}")
L.append(f"- Rows whose price is not in CHF (kept in price_original/currency_original): {(cof.currency_original.fillna('CHF') != 'CHF').sum()}")
L.append(f"- Rows with missing price (variant price not published / not retrievable): {(~has_price).sum()}")
cof[has_price & cof.weight_g.isna()][["seller_id", "seller_name", "product_name", "variant_title", "price_chf", "url"]] \
    .to_csv(OUT / "rows_missing_weight.csv", index=False, encoding="utf-8", na_rep="NA")
L.append(f"- Same coffee sold by more than one seller (normalised name + origin): **{dups.key.nunique()}** groups, {len(dups)} products (duplicates_across_sellers.csv)")
L.append(f"- Products sold by a shop (tienda) whose roaster is also in the inventory: {len(resale)}")
L.append("\n## Missing values by variable\n")
L.append("Share of NA over all rows. Variables marked ⚠ have > 50 % NA and are not usable as regressors without imputation or a dedicated sub-sample.\n")
L.append("| variable | % NA | |\n|---|---|---|")
for v, r in miss.items():
    L.append(f"| {v} | {100*r:.1f} | {'⚠' if r > .5 else ''} |")
L.append("\n### Key regression variables with > 50 % NA\n")
L.append(", ".join(f"`{v}` ({100*miss[v]:.0f} %)" for v in key_vars if v in miss and miss[v] > .5) or "none")
L.append("\nNote: for flags such as decaf, organic, fairtrade, direct_trade, NA means *not mentioned*; FALSE is only used when the page says so explicitly (see codebook).")
qf = OUT / "qc_error_rates.csv"
if qf.exists():
    er = pd.read_csv(qf)
    L.append("\n## Manual QC (3 × 30 random products checked by hand against the stored page)\n")
    L.append("Round 1 = first extraction (`qc_sample_30_round1.csv`). Every error found led to a fix in the extraction "
             "rules. Round 2 = a new random sample (`qc_sample_30_round2.csv`) drawn after those fixes; its errors were "
             "fixed too. Round 3 = a third random sample (`qc_sample_30_round3.csv`) of the data after the round-2 fixes. "
             "Most round-3 errors were also fixed and re-checked (`fixed_in_final_data` in `qc_manual_review.csv`), so the "
             "**round-3 column is a slightly pessimistic estimate of the error rate of the delivered coffees.csv**.\n")
    L.append("Error = value contradicts the page (wrong/partial) or NA although the page states it (missed). "
             "Inclusion rate is over all 30; other variables over the in-scope products whose page lets one check them.\n")
    piv = er.pivot(index="variable", columns="round", values="error_rate_pct")
    last = er["round"].max()
    n2 = er[er["round"] == last].set_index("variable")
    piv.columns = [f"round {c} error %" for c in piv.columns]
    piv[f"round {last} errors / checked"] = [f"{int(n2.loc[v, 'n_errors'])}/{int(n2.loc[v, 'n_checked'])} "
                                       f"({int(n2.loc[v, 'n_wrong'])} wrong, {int(n2.loc[v, 'n_missed'])} missed)" if v in n2.index else ""
                                       for v in piv.index]
    L.append(piv.reset_index().to_markdown(index=False))
    L.append("\nMain sources of error found: non-coffee items of general food stores (round 1), 'honey' tasting notes read as "
             "honey process, roast degrees written as 'mittlere Röstung' / 'légère' / 'Full city', soft hyphens hiding "
             "country names, weights only present in embedded page JSON (Röstpost), Shopify shipping weight taken as net weight. "
             "Tasting notes remain the least reliable variable: they are often only in running prose.")
(OUT / "quality_report.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L[:40]))
