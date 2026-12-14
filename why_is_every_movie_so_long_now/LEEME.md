# 5_movies_so_long: "why is every movie so long now?"

¿Las películas duran más que antes? Depende de qué películas: la típica sigue en 90 minutos; las que la gente ve y, sobre todo, los éxitos, son más largas.

## Archivos
- `01_fetch_imdb.py`: descarga `title.basics` y `title.ratings` de IMDb a `raw/` (~240 MB, no se sube al repo) y escribe `movies_imdb.csv` (484.808 películas con año y duración; 29 MB, no se sube al repo). Solo librería estándar.
- `02_analysis.py`: filtra, agrega y escribe `agg_year.csv`, `agg_genre.csv` y `summary.txt` (incluye la regresión). Necesita pandas y numpy.
- `agg_genre_main.csv`: géneros con 1990s y 2020-25 (sacado de `agg_genre.csv`; se excluyen géneros con menos de ~80 películas en algún periodo: musical, western, film-noir, news, talk-show).
- `03_posts.py`: dibuja los posts en `posts_4x5/` (1080×1350) y `posts_1x1/` (1080×1080). Necesita matplotlib y pandas.

Orden: `python 01_fetch_imdb.py` → `python 02_analysis.py` → `python 03_posts.py`.

## Muestra
- Largometrajes (`titleType = movie`), no adultos, 40–300 min, estrenados 1930–2025 (2026 está incompleto): 451.755.
- "Films people watch": al menos 1.000 valoraciones en IMDb: 48.405.
- "The hits": las 25 películas más valoradas de cada año: 2.400. En el gráfico 1 se usa la media móvil de 5 años de la mediana anual.

## Resultados
- Mediana de todas las películas: ~90 min desde los años 50, sin cambio.
- Películas con ≥1.000 valoraciones: ~100 min de 1960 a 2019; 112 min en 2025.
- Éxitos: 106,5 min (mediana de medianas anuales, años 80) frente a 127,5 (2020-25). Más de 2 horas: 25 % en los 80, 59 % en 2020-25.
- Regresión 1980–2025 (≥1.000 valoraciones): +1,48 min por década sin controles; +1,69 con dummies de 20 géneros.

## Avisos
- Sesgo de recencia: una película nueva tarda en llegar a 1.000 valoraciones y las grandes llegan antes, así que 2023–2025 pueden parecer algo más largas. La línea de todas las películas, sin ese filtro, no sube.
- Licencia IMDb: uso personal y no comercial (la página no tiene fines comerciales). Descarga: 14-12-2026.
