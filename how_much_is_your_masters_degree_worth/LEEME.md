# 7_masters_degree: "how much is your master's degree worth?"

¿Cuánto más gana alguien con máster que con grado, según país, edad, campo de estudio y sector?

## Archivos
- `01_fetch.py`: descarga a `raw/` (154 MB, no se sube al repo) tres dataflows de la OCDE (Education at a Glance, API SDMX: `DF_LSO_EARN_REL_UPPER`, `DF_LSO_EARN_REL_BEL`, `DF_LSO_EARN_FIELD`), su estructura XML y cuatro tablas de Eurostat SES 2022 (`earn_ses22_04`, `_16`, `_23`, `_30`). Solo librería estándar.
- `02_analysis.py`: escribe `agg_country.csv`, `agg_age.csv`, `agg_trend.csv`, `agg_field.csv`, `agg_sector.csv` y `summary.txt`. Necesita pandas.
- `agg_age_main.csv`, `agg_field_oecd_2023.csv`, `agg_sector_eu27.csv`: selecciones para los gráficos (de `summary.txt`).
- `03_posts.py`: 5 posts en `posts_4x5/` y `posts_1x1/`. Necesita matplotlib y pandas; `FONT_DIR` con Inter + JetBrains Mono.

## Definiciones
- Grado = ISCED 6. Máster = ISCED 7-8: la OCDE publica máster y doctorado juntos.
- OCDE: ingresos relativos (secundaria superior = 100), trabajadores a tiempo completo, ambos sexos. Prima del máster = máster / grado − 1. Último año con ambos datos por país (2022–2025; Grecia 2018; Brasil 2015, excluido del gráfico).
- Campo de estudio: 100 = ingresos medios de todos los titulados terciarios del país; media OCDE 2023 (años útiles: 2017, 2020, 2023; 2016 y 2022 tienen 3–4 países).
- Sector: Eurostat SES 2022 no separa máster: solo ED5-8 (toda la terciaria). Se compara con ED3_4 (secundaria superior), ingresos brutos medios por hora, EUR, UE27, empresas de 10+ empleados (no hay total para UE27).

## Resultados
- Prima del máster, 25–64: OCDE +29 %, UE25 +24 %. Suiza +22 %, España +28 %, EE. UU. +30 %, México +42 %. Mínimo Nueva Zelanda +7 %, máximo Chile +71 %.
- Crece con la edad: OCDE +16 % (25–34) frente a +30 % (55–64). España es la excepción (+31 % frente a +28 %). Es un corte transversal, no las mismas personas.
- Campo (OCDE 2023, 100 = media terciaria): máster en artes y humanidades 81, grado en TIC 122, máster en medicina y odontología 131. En 7 de los 12 campos (TIC, ingeniería, educación, enfermería, agricultura, ciencias sociales, artes) el máster sale por debajo del grado del mismo campo: cada punto promedia países distintos, así que puede ser composición.
- Sector (toda la terciaria vs secundaria superior, UE27): minería +66 %, manufactura +66 %, comercio +49 % … hostelería +24 %, finanzas +20 %.

## Avisos
- Descriptivo, no causal: quien hace un máster puede diferir en campo, motivación o contactos.
- Series temporales con saltos fuertes en México y Alemania: no se usan en los posts.
- Descarga: 14-12-2026. Fuentes oficiales abiertas (OCDE, Eurostat).
