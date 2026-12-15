# the economics of skincare

How much of a skincare price is the product and how much is the name on the bottle? We downloaded the public catalogues (Shopify `products.json`) of 37 skincare brands' own US online stores on 15 Dec 2026 and kept single skincare products with a known size: 570 products from 32 brands (no makeup, sets, minis or body care). For each one we computed the price per ml and read the product type and 15 common ingredients from its name and description.

Key findings: per 30 ml, the median eye cream costs $98, against $21 for a face moisturizer and $6 for a cleanser. Comparing like with like (a regression of log price per ml on product type, log size, ingredients and brand, standard errors clustered by product), Tatcha and Dermalogica charge about 2.9 times what COSRX charges per ml, and e.l.f. about 36% less. Most "star" ingredients don't move the price: only retinol/retinal (+20%) and glycolic/lactic acids (+21%) clearly add to it. Twenty vitamin C serums range from $17 to $118 per 30 ml; Timeless' 20% serum costs $28, Sunday Riley's 15% one $86. A bottle twice as big costs about 35% less per ml.

Caveats: list prices, not discounts; only brands whose stores expose a public catalogue (The Ordinary, CeraVe, Paula's Choice, Kiehl's and La Mer don't); sizes and ingredients are read from text, so some are missed; we can't see how much of each ingredient is inside.

Run: `python scripts/02_collect.py` (downloads the catalogues; raw files are not in the repo) → `python 03_parse.py` → `python 04_analysis.py` → `python 05_posts.py`. The parsed table is `data/skincare_products.csv`. Details in Spanish in `LEEME.md`.
