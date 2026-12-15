# trabajos "entry level" que piden experiencia

**Pregunta:** ¿es verdad que hasta los trabajos de principiante piden años de experiencia?

**Datos**
- Hacker News, hilos mensuales "Ask HN: Who is hiring?" (abril 2011 a diciembre 2026), vía la API de HN Algolia. 185 hilos (falta 2015-04 y 2015-05; se excluye el hilo roto de 2011-12) y 93.719 ofertas. Cada comentario de primer nivel es una oferta (normalmente una empresa).
- En cada oferta se buscaron palabras: senior (senior, sr., staff/principal engineer), junior (junior, jr., entry level, new grad, recent grad, early career), remote, y "N years ... experience" (se usa el mínimo que pide la oferta).
- France Travail, ofertas abiertas en París (75) publicadas en France Travail, el 15 dic 2026: conteos por experiencia pedida, en total, por cadre/no cadre y por dominio profesional, leídos de los filtros de su buscador público (sus CGU permiten reutilizar las ofertas). Es una foto, no una tendencia.
- Contexto citado (no calculado por nosotros): Indeed Hiring Lab, 23 jul 2026 y 30 jul 2025 (`data/indeed_hiring_lab_context.csv`).

**Resultados (summary.txt)**
- Ofertas que mencionan senior: 8,3% (2011) → 33,4% (2019) → 41,8% (2026). Junior/entry level: 3,2% → 3,6%, siempre ~4%.
- Menciones senior por cada junior: 2,6 (2011) → 11,6 (2026).
- Solo el 5,4% de las ofertas dice cuántos años pide. De ellas, el mínimo es 5+ años en el 29% (2012–2022) y en el 60% (2023–2026).
- Ofertas por año: pico 10.283 (2021), 3.344 en 2026 (−67%).
- Indeed: 69,3% de las ofertas de software en EE.UU. eran senior y 4,5% entry level (T1 2026); ofertas tech que piden 5+ años: 37% (T2 2022) → 42% (T2 2025).
- París: de 2.228 ofertas que dicen la experiencia pedida, 9% piden menos de 1 año, 62% de 1 a 3 años y 29% más de 3. Cadres: 3% / 43% / 54%. Informática y telecom: 72% piden más de 3 años; secretariado: 24% aceptan menos de 1 año.

**Limitaciones:** es un conteo de palabras, no una lectura ("senior" puede describir al equipo; empresas grandes listan muchos puestos en una oferta); Hacker News está sesgado hacia startups tech de EE.UU.; la muestra con años es chica (100–640 ofertas por año). En Indeed la proporción que pide 0–1 años no bajó (17% → 18%): lo que creció fue el grupo de 5+ años.

**Archivos:** `data/` (conteos mensuales + contexto Indeed), `02_analysis.py` (→ `agg_year.csv`, `summary.txt`), `03_posts.py` (→ `posts_4x5/`, `posts_1x1/`).
