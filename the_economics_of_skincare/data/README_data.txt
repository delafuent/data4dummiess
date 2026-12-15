probe_brands.csv: 62 brand sites probed on 15 dec 2026 for a public shopify catalogue (https://<domain>/products.json),
  with http status, products on the first page, store currency (/meta.json) and whether robots.txt disallows products.json.
products.csv.gz / variants.csv.gz (not in the repo): products.json of the 37 usd stores, flattened by scripts/02_collect.py.
skincare_products.csv: output of 03_parse.py, one row per skincare product x size: brand, title, variant, category,
  size_ml (oz -> 29.57 ml, g counted as ml), size_src, price_usd (list price), price_per_ml, 0/1 flags for 15 ingredients
  mentioned in the name or description, and the % when the text gives it next to the ingredient.
