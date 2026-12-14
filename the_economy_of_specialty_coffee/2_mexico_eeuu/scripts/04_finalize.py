"""Phase 4: final MX / US / international files.
- canonical URLs (no query string / fragment; Shopify /collections/x/products/y -> /products/y)
- real-duplicate removal: same seller + same product (normalised name) + same weight + same price published under
  another product id / URL (collection copies, translated copies) -> one row kept, the others logged in
  excluded_products.csv. Different weights or prices of one product are legitimate formats and are never removed.
- schema: the 84 Swiss columns in the Swiss order + market_country, price_per_kg_local, price_per_kg_usd, fx_rate, fx_date
- coffees_mexico.csv, coffees_usa.csv, coffees_international.csv (CH + MX + US stacked; the Swiss file is read-only)."""
import re, unicodedata
from urllib.parse import urlparse, urlunparse
import pandas as pd
from common import OUT, DATA, ROOT

SWISS = ROOT.parent / "1_suiza" / "output" / "coffees.csv"
ch = pd.read_csv(SWISS, na_values="NA", keep_default_na=False, low_memory=False)
COLS84 = list(ch.columns)
assert len(COLS84) == 84
NEW = ["market_country", "price_per_kg_local", "price_per_kg_usd", "fx_rate", "fx_date"]
FX = pd.read_csv(DATA / "fx_rates.csv", dtype={"date": str}).sort_values("date")

df = pd.read_csv(OUT / "coffees_extract.csv", na_values="NA", keep_default_na=False, low_memory=False)
exc = pd.read_csv(OUT / "excluded_products.csv", na_values="NA", keep_default_na=False)
DUP_REASON = "duplicate listing (same seller, product, weight and price under another URL/id)"
exc = exc[exc.reason != DUP_REASON]   # idempotent: rows added by a previous run of this script


def canon(u):
    if not isinstance(u, str) or not u.startswith("http"):
        return u
    p = urlparse(u)
    path = re.sub(r"^/collections/[^/]+(/products/)", r"\1", p.path)
    return urlunparse((p.scheme, p.netloc.lower(), path, "", "", ""))


def norm(s):
    s = unicodedata.normalize("NFKD", str(s).lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


df["url"] = df.url.map(canon)
n0 = len(df)
# 1) identical rows (same product id, same format, same price)
df = df.drop_duplicates(["seller_id", "product_id", "weight_g", "price_original", "intended_use"])
n1 = len(df)
# 2) the same product listed under several product ids / URLs (same seller, name, weight, price)
# (pandas 3: astype(str) keeps missing values as NA -> fill first)
df["_k"] = df.seller_id.astype(str) + "|" + df.product_name.map(norm) + "|" + df.weight_g.fillna(-1).astype(str) + "|" + \
    df.price_original.fillna(-1).astype(str) + "|" + df.intended_use.fillna("NA").astype(str)
df["_stock"] = df.in_stock.map({True: 0, "True": 0}).fillna(1)
df = df.sort_values(["_stock"], kind="stable")
first_pid = df.groupby("_k").product_id.transform("first")
dup = df[df.product_id.astype(str) != first_pid.astype(str)]
# a product id is dropped only when ALL its rows duplicate rows of another product id (never a lone format)
pid_all_dup = dup.groupby(["seller_id", "product_id"]).size().rename("nd").reset_index().merge(
    df.groupby(["seller_id", "product_id"]).size().rename("n").reset_index(), on=["seller_id", "product_id"])
drop_pids = set(map(tuple, pid_all_dup[pid_all_dup.nd == pid_all_dup.n][["seller_id", "product_id"]].astype(str).values))
mask = [(str(a), str(b)) in drop_pids for a, b in zip(df.seller_id, df.product_id)]
dropped = df[mask].drop_duplicates(["seller_id", "product_id"])
exc = pd.concat([exc, pd.DataFrame({"seller_id": dropped.seller_id, "product_id": dropped.product_id,
                                    "product_name": dropped.product_name, "url": dropped.url,
                                    "reason": "duplicate listing (same seller, product, weight and price under another URL/id)",
                                    "product_type": None})], ignore_index=True)
df = df[[not m for m in mask]].sort_index()
print(f"rows {n0} -> {n1} (identical rows) -> {len(df)} (duplicate listings: {len(dropped)} products)")

# ------------------------------------------------------------------ new columns
df["price_per_kg_local"] = (df.price_original / df.weight_g * 1000).round(2)
df["fx_rate"] = df._fx_usd.round(6)          # USD per 1 unit of local currency (1 for USD)
df["fx_date"] = df._fx_date
df["price_per_kg_usd"] = (df.price_per_kg_local * df.fx_rate).round(2)


def ch_fx(date):
    sub = FX[FX.date <= date]
    r = sub.iloc[-1]
    return r.USD / r.CHF, r.date


ch["market_country"] = "CH"
rates = {d: ch_fx(d) for d in ch.date_scraped.unique()}
ch["fx_rate"] = ch.date_scraped.map(lambda d: round(rates[d][0], 6))
ch["fx_date"] = ch.date_scraped.map(lambda d: rates[d][1])
ch["price_per_kg_local"] = ch.price_per_kg_chf
ch["price_per_kg_usd"] = (ch.price_per_kg_chf * ch.fx_rate).round(2)

missing = [c for c in COLS84 if c not in df.columns]
assert not missing, missing
mx = df[df.market_country == "MX"][COLS84 + NEW]
us = df[df.market_country == "US"][COLS84 + NEW]
intl = pd.concat([ch[COLS84 + NEW], mx, us], ignore_index=True)
for name, d in [("coffees_mexico.csv", mx), ("coffees_usa.csv", us), ("coffees_international.csv", intl)]:
    d.to_csv(OUT / name, index=False, encoding="utf-8", na_rep="NA")
    print(name, d.shape)
exc = exc.drop_duplicates()
exc.to_csv(OUT / "excluded_products.csv", index=False, encoding="utf-8", na_rep="NA")

