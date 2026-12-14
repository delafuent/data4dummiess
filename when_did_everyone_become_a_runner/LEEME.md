# ¿cuándo se volvió todo el mundo runner?

**Pregunta:** ¿de verdad hay más gente corriendo que antes, o solo lo parece en redes?

**Datos**
- Google Trends (trends.google.com), mundo, búsquedas web, mensual enero 2004 – diciembre 2026 (diciembre parcial). Copiado el 14 dic 2026 de la tabla de datos del gráfico (hl=en). Tres comparaciones en `data/`:
  - `running, padel, yoga, pilates, crossfit`
  - `run club, running club, parkrun`
  - `run club, half marathon, marathon training, strava, running shoes` (contexto, no se grafica)
- Solicitudes al sorteo (ballot) del London Marathon por año de carrera: notas de prensa de London Marathon Events (2018–2027, cifras exactas) y gráfico de marathonballot.com (2011–2017, redondeadas a miles). 2021–2023 sin cifra comparable (pandemia).

**Método:** Google Trends no da búsquedas absolutas: es un índice 0–100 donde 100 es el mes con más búsquedas de cualquier término dentro de esa misma comparación. Promediamos los meses por año (`02_analysis.py`).

**Resultados (summary.txt)**
- "running": 34 (2004) → pico 54 (2017) → 40 (2021, pandemia) → 58 (2025) → 77 (2026).
- 2026 incluye un pico raro en abril–mayo (100 y 99) que también aparece en "running shoes": puede ser un cambio de medición de Google; por eso se dice en la nota del post.
- "run club": 19 (2023) → 64 (2026), ×3,3. parkrun se hundió en 2020 (eventos suspendidos) y ya volvió a su nivel.
- London Marathon: ~164k solicitudes (2011) → 457.861 (2020) → 1.338.544 (2027), récord mundial. Terminan unas 60.000 personas (59.830 en 2026).

**Limitaciones:** búsquedas ≠ personas corriendo; los términos en inglés sesgan hacia países anglófonos; Google ha cambiado su recolección de datos varias veces (2011, 2016, 2022); London es una sola carrera.

**Posts:** `posts_4x5/` (1080×1350) y `posts_1x1/` (1080×1080): 1 búsquedas de running, 2 run clubs, 3 sorteo de London, 4 cómo lo hicimos.

**Cómo correrlo:** `python 02_analysis.py` y luego `python 03_posts.py` (con `FONT_DIR` apuntando a `SCRAPING_CAFE\_fonts`).
