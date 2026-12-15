"""
skincare -- step 4: what do we pay for? price per ml by type, brand premium, size discount, ingredient premiums
reads data/skincare_products.csv; writes agg_category.csv, agg_brand.csv, agg_ingredients.csv, agg_vitamin_c.csv, summary.txt
model: log(price per ml) = product type + log(size) + key ingredients + brand, ols with standard errors clustered by product.
run: python 04_analysis.py   (needs pandas, numpy)
"""
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).parent
d = pd.read_csv(HERE / "data" / "skincare_products.csv")
d["ppm"] = d.price_usd / d.size_ml
ACT = ["niacinamide", "retinoid", "vitamin c", "hyaluronic acid", "salicylic acid", "glycolic/lactic", "azelaic acid",
       "peptides", "ceramides", "bakuchiol", "snail mucin", "centella", "tranexamic acid", "benzoyl peroxide", "squalane"]
MIN_BRAND = 8
REF_BRAND, REF_CAT = "cosrx", "moisturizer"
nb = d.groupby("brand").product_id.nunique()
m = d[d.brand.isin(nb[nb >= MIN_BRAND].index)].copy()
ACT = [a for a in ACT if m.loc[m[a] == 1, "product_id"].nunique() >= 10]   # ingredients in 10+ products

# ---- design matrix
X = pd.concat([pd.Series(1.0, index=m.index, name="const"),
               pd.get_dummies(m.category).drop(columns=REF_CAT).add_prefix("cat_").astype(float),
               np.log(m.size_ml).rename("log_size"),
               m[ACT].astype(float).add_prefix("act_"),
               pd.get_dummies(m.brand).drop(columns=REF_BRAND).add_prefix("brand_").astype(float)], axis=1)
y = np.log(m.ppm).values
Xv = X.values
beta, *_ = np.linalg.lstsq(Xv, y, rcond=None)
res = y - Xv @ beta
XtXi = np.linalg.pinv(Xv.T @ Xv)
meat = np.zeros((Xv.shape[1], Xv.shape[1]))
for _, idx in m.reset_index(drop=True).groupby("product_id").groups.items():
    s = Xv[idx].T @ res[idx]; meat += np.outer(s, s)
G, N, K = m.product_id.nunique(), len(y), Xv.shape[1]
V = XtXi @ meat @ XtXi * G / (G - 1) * (N - 1) / (N - K)
se = np.sqrt(np.diag(V))
coef = pd.DataFrame({"term": X.columns, "b": beta, "se": se})
coef["times"] = np.exp(coef.b); coef["lo"] = np.exp(coef.b - 1.96 * coef.se); coef["hi"] = np.exp(coef.b + 1.96 * coef.se)
r2 = 1 - (res ** 2).sum() / ((y - y.mean()) ** 2).sum()
coef.to_csv(HERE / "agg_model.csv", index=False)

# ---- tables for the posts
cat = d.groupby("category").agg(n=("product_id", "nunique"), median_ppm=("ppm", "median")).reset_index()
cat["median_per_30ml"] = cat.median_ppm * 30
cat.sort_values("median_per_30ml").to_csv(HERE / "agg_category.csv", index=False)

br = coef[coef.term.str.startswith("brand_")].assign(brand=lambda x: x.term.str[6:])
br = pd.concat([br, pd.DataFrame([{"brand": REF_BRAND, "times": 1.0, "lo": 1.0, "hi": 1.0, "b": 0, "se": 0}])])
br = br.merge(m.groupby("brand").agg(n_products=("product_id", "nunique"), median_ppm=("ppm", "median")).reset_index(), on="brand")
br.sort_values("times")[["brand", "n_products", "median_ppm", "times", "lo", "hi"]].to_csv(HERE / "agg_brand.csv", index=False)

ing = coef[coef.term.str.startswith("act_")].assign(ingredient=lambda x: x.term.str[4:])
ing = ing.merge(pd.DataFrame({"ingredient": ACT, "n_products": [m.loc[m[a] == 1, "product_id"].nunique() for a in ACT]}), on="ingredient")
ing.sort_values("times")[["ingredient", "n_products", "times", "lo", "hi"]].to_csv(HERE / "agg_ingredients.csv", index=False)

vc = d[d.title.str.contains(r"vitamin c|vit c|vita c|ascorbic|potent-c|biolumin-c|\bc\+c\b", case=False, regex=True)
      & (d.category == "serum") & ~d.title.str.contains(r"jumbo|super size", case=False)].copy()
vc["dist"] = (vc.size_ml - 30).abs()
vc["base"] = vc.title.str.lower().str.replace(r"\s*-\s*regular$", "", regex=True)
vc = vc.sort_values("dist").drop_duplicates("product_id").drop_duplicates(["brand", "base"])
vc["vitc_pct"] = vc.title.str.extract(r"(\d+)%", expand=False).astype(float)
vc["per_30ml"] = vc.ppm * 30
vc.sort_values("per_30ml")[["brand", "title", "size_ml", "price_usd", "per_30ml", "vitc_pct"]].to_csv(HERE / "agg_vitamin_c.csv", index=False)

ls = coef.set_index("term").loc["log_size"]
double = (2 ** ls.b - 1) * 100
b2 = br.set_index("brand")
lines = [
    f"rows (product x size): {len(d)}, products: {d.product_id.nunique()}, brands: {d.brand.nunique()}",
    f"model sample: {len(m)} rows, {G} products, {m.brand.nunique()} brands with {MIN_BRAND}+ products; r2 {r2:.2f}",
    "median price per 30 ml: " + ", ".join(f"{r.category} ${r.median_per_30ml:.0f}" for r in cat.sort_values('median_per_30ml').itertuples()),
    f"doubling the size changes the price per ml by {double:.0f}%",
    f"brand premium vs {REF_BRAND} (same type, size, ingredients): lowest {br.sort_values('times').iloc[0].brand} x{br.sort_values('times').iloc[0].times:.1f}, "
    f"highest {br.sort_values('times').iloc[-1].brand} x{br.sort_values('times').iloc[-1].times:.1f}",
    "brands: " + ", ".join(f"{r.brand} x{r.times:.1f}" for r in br.sort_values('times').itertuples()),
    "ingredients (x price per ml, 95% ci): " + ", ".join(f"{r.ingredient} x{r.times:.2f} [{r.lo:.2f}-{r.hi:.2f}]" for r in ing.sort_values('times').itertuples()),
    f"vitamin c serums: {len(vc)} products, per 30 ml ${vc.per_30ml.min():.0f} to ${vc.per_30ml.max():.0f}",
]
(HERE / "summary.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
