# la obsesión de internet con las red flags

**Pregunta:** ¿desde cuándo todo es una "red flag"?

**Datos**
- Google Trends (mundo, búsquedas web, mensual 2004-01 a 2026-12, diciembre parcial): `red flag, green flag, gaslighting, toxic relationship, love bombing`, en una sola comparación (índice 0–100). Copiado el 14 dic 2026 de la tabla del gráfico.
- Google Books Ngram Viewer (corpus inglés 2022, 1900–2022, sin suavizado): mismas cinco frases, en apariciones por cada mil millones de palabras.
- Reddit vía Arctic Shift (archivo público, uso no comercial): posts por año con "red flag" en el título en r/datingoverthirty, y total de posts del foro (desde 2018). Los foros grandes (r/dating_advice, r/relationship_advice, r/dating, r/relationships, r/AskWomen) daban timeout en la API, así que no se pudieron contar.

**Resultados (summary.txt)**
- "red flag" en Google: 14 (2004) → 33 (2019) → 62 (2022) → 79 (2026). "green flag": 14 → 33.
- "gaslighting": pico 48 en 2022 (palabra del año de Merriam-Webster), 24 en 2026. "love bombing": 1 (2019) → 10.
- Libros: "red flag" 697 por mil millones de palabras en 2022, récord (antes 677 en 1919, año de revoluciones); mínimo 175 en 1983. "gaslighting": 5 (2010) → 216 (2022).
- Reddit: 0 posts antes de 2016, 275 en 2022; ~1% de todos los posts desde 2021.

**Limitaciones:** ninguna fuente sabe el significado ("red flag" también es alerta de incendios, ley de armas o bandera política); Trends es relativo; Ngram llega solo a 2022; Reddit es un solo foro.

**Posts:** 1 búsquedas de red flag, 2 vocabulario (gaslighting, love bombing), 3 libros, 4 Reddit, 5 cómo lo hicimos. `posts_4x5/` y `posts_1x1/`.

**Cómo correrlo:** `python 02_analysis.py` y luego `python 03_posts.py` (con `FONT_DIR` apuntando a `SCRAPING_CAFE\_fonts`).
