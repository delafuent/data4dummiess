# 6_critics_vs_audience: "are movie critics out of touch?"

¿Cuánto se separan críticos y público? Público = nota de IMDb; críticos = metascore de Metacritic.

## Archivos
- `01_fetch_wikidata.py`: consulta la API SPARQL pública de Wikidata (CC0) en 100 bloques por prefijo de ID de IMDb (tt00–tt99) y guarda las notas de Metacritic y Rotten Tomatoes en `critic_scores.csv` (62.900 filas). No se scrapea Metacritic ni Rotten Tomatoes (no tienen API pública). Solo librería estándar.
- `02_analysis.py`: cruza con `../5_movies_so_long/movies_imdb.csv` y escribe `summary.txt`, `films_matched.csv` y `agg_*.csv`. Necesita pandas y numpy.
- `top_disagreements.csv`: las mayores diferencias entre películas con ≥100.000 valoraciones (de `summary.txt`).
- `03_posts.py`: dibuja 5 posts en `posts_4x5/` y `posts_1x1/`. Necesita matplotlib y pandas; `FONT_DIR` apuntando a Inter + JetBrains Mono.

## Muestra
Largometrajes 1930–2025, 40–300 min, no adultos, ≥1.000 valoraciones en IMDb y con metascore en Wikidata: 10.236 películas (10.020 también con Tomatometer).

## Resultados
- Correlación IMDb–metascore: 0,71. Tomatometer–metascore: 0,89.
- Película típica: IMDb 6,6, metascore 60; brecha mediana (IMDb×10 − metascore) = +6.
- El público da 10+ puntos más en el 40 % de las películas; los críticos, en el 11 %.
- El público usa menos escala (desviación típica 9,2 frente a 18,0 de los críticos).
- Por género: acción +11, deporte +10, fantasía y familia +9 … documental −1.
- Por década: críticos más altos en películas anteriores a 1960 (−11,5 en los 30), público más alto de 1980 a 2010 (+6 a +9), casi igual en los 2020 (+1).
- Regresión (brecha ~ log votos + géneros + décadas): acción +6,8 y deporte +5,3 frente a documental −4,0, controlando por década y popularidad.

## Avisos
- Las películas antiguas con metascore son sobre todo clásicos (reseñas de reestrenos): la barra de los años 30–50 habla de clásicos, no de películas típicas.
- Cobertura de Wikidata incompleta: no todas las películas tienen metascore registrado.
- Snow White (2025) se excluye de la lista de desacuerdos: su 2,2 en IMDb vino con una ola de valoraciones de protesta.
- Licencias: IMDb uso no comercial; Wikidata CC0. Descarga: 14-12-2026.

El post 04 muestra los pósters de las películas, que pertenecen a sus estudios y distribuidoras; los archivos de pósters no están en el repo. Para renderizarlo, ponlos en posters/ (ver 03_posts.py).
