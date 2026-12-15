# ¿vuelve lo analógico?

**Pregunta:** ¿hay una vuelta a los objetos no digitales (cámaras de película, vinilos, cassettes, flip phones, despertadores...)? ¿Qué volvió y qué no?

**Datos:** Google Trends (trends.google.com), mundo, búsquedas web, mensual enero 2004 – diciembre 2026 (diciembre parcial). Copiado el 15 dic 2026 de la tabla del gráfico (hl=en). Cinco comparaciones en `data/`:
- g1: film camera, disposable camera, polaroid, instax, digicam
- g2: polaroid, vinyl, cassette, cd player, record player
- g3: polaroid, vinyl record, turntable, cassette tape, walkman
- g4: polaroid, dumbphone, flip phone, alarm clock, typewriter
- g5: polaroid, dvd, mp3 player, ipod, camcorder

**Método:** índice 0–100 (100 = mes con más búsquedas de cualquier término de esa comparación). "polaroid" está en todas: en g1, g3 y g4 es el máximo (oct 2022 = 100), así que están en la misma escala; g2 se reescala con polaroid (factor 4,27). g5 queda en su propia escala (dvd domina) y solo se usa como % de su nivel de 2004. Promedios anuales (`02_analysis.py`). Para cada objeto: nivel 2004, año más bajo (2004–2024) y 2025.

**Resultados (summary.txt, 2025 como % de 2004):** flip phone 324%, record player 193%, disposable camera 148%, film camera 137%, vinyl record 126%, polaroid 91%, alarm clock 82%, typewriter 67%, turntable 54%, cassette tape 49%, walkman 30%, cd player 17%, ipod 5%, dvd 3%, mp3 player 0%. "film camera" pasó de 8 (2013) a 19 (2025) y 27 (2026); instax de 0 a casi igualar a polaroid.

**Limitaciones:** búsquedas ≠ compras; términos en inglés; "flip phone" incluye plegables nuevos (Galaxy Z Flip, Razr); "vinyl" a secas incluye suelos y vinilos de coche (por eso usamos "vinyl record"); "calculator" se excluyó (la gente busca la calculadora online); "dumbphone" es demasiado pequeño. En primavera 2026 hay un salto raro en muchos términos no relacionados (también se vio en el post de runner), por eso la comparación principal usa 2025.

**Posts:** `posts_4x5/` y `posts_1x1/`: 1 cámaras de película, 2 vinilo vs cassette, 3 qué volvió y qué no, 4 cómo lo hicimos.

**Cómo correrlo:** `python 01_parse.py` → `python 02_analysis.py` → `python 03_posts.py` (con `FONT_DIR` apuntando a `SCRAPING_CAFE\_fonts`).
