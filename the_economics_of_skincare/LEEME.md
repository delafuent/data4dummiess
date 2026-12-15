# la economía del skincare

**Pregunta:** ¿cuánto pagamos por el producto y cuánto por la marca?

**Datos**
- Catálogos públicos (`products.json` de Shopify) de las tiendas online propias en EE.UU. de 37 marcas, descargados el 15 dic 2026 (`scripts/02_collect.py`). Se probaron 62 marcas (`data/probe_brands.csv`); 44 exponen su catálogo y se usaron las 37 con precios en USD. Ninguna lo bloquea en robots.txt. Sephora quedó fuera porque sus términos prohíben el scraping. The Ordinary, CeraVe, Paula's Choice, Kiehl's y La Mer no exponen su catálogo.
- `03_parse.py` deja solo productos individuales de cuidado facial con tamaño conocido (sin maquillaje, sets, minis, muestras, recambios ni cuidado corporal): 570 productos de 32 marcas (783 filas producto × tamaño). El tamaño sale de la variante o del nombre, y si no del texto de la descripción cuando hay un solo tamaño. El tipo y los 15 ingredientes se leen del nombre y la descripción.

**Método (`04_analysis.py`):** precio por ml; mediana por tipo de producto; regresión de log(precio por ml) sobre tipo, log(tamaño), ingredientes (los que aparecen en 10 o más productos) y marca (marcas con 8 o más productos; referencia COSRX), con errores estándar agrupados por producto. R² 0,89.

**Resultados (summary.txt)**
- Mediana por 30 ml: limpiador $6, tónico $6, protector solar $15, mascarilla $15, exfoliante $18, crema hidratante $21, sérum $28, aceite facial $53, contorno de ojos $98.
- Prima de marca frente a COSRX (mismo tipo, tamaño e ingredientes): e.l.f. ×0,6 … Tatcha y Dermalogica ×2,9.
- Ingredientes: solo retinol/retinal (+20%) y ácidos glicólico/láctico (+21%) suben claramente el precio; centella (−14%) y ácido salicílico (−11%) lo bajan; el resto no cambia de forma clara.
- 20 sérums de vitamina C: de $17 a $118 por 30 ml. Timeless 20%: $28; Sunday Riley 15%: $86.
- Duplicar el tamaño baja el precio por ml un 35%.

**Limitaciones:** precios de lista, sin descuentos; solo marcas con catálogo público; tamaños e ingredientes leídos del texto (algunos se pierden); no sabemos la concentración real de cada ingrediente; es descriptivo, no causal.

**Archivos:** `scripts/` (sondeo y descarga), `data/skincare_products.csv` (tabla limpia), `03_parse.py`, `04_analysis.py` (→ `agg_*.csv`, `summary.txt`), `05_posts.py` (→ `posts_4x5/`, `posts_1x1/`). Los catálogos crudos (`raw/`, `data/products.csv.gz`, `data/variants.csv.gz`) se quedan fuera del repo.
