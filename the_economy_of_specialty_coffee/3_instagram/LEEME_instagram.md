# 3_instagram: posts para "Data for Dummies"

- `graficos_instagram.R`: vuelve a estimar las regresiones con una **categoría real de referencia** y dibuja los 12 posts. Se ejecuta en RStudio (por bloques o entero) y lee `2_mexico_eeuu/output/coffees_international.csv`.
- Estilo (desde el 14-12): textos en inglés y en minúsculas, paleta de la página (Sun Glare #DAFF04, Exuberant Orange #FE572B, Blue Violet #6A5AC7, Cloud Dancer #F3EFEC, Darkest Hour #211F20), fuentes Inter + JetBrains Mono. Diseño sobrio: sin elementos inclinados, sin número de página y sin la etiqueta de la página. Si no las tienes instaladas, R usa sans/mono.
- `posts_4x5/`: 12 imágenes de 1080×1350. Es el formato vertical del feed de Instagram, el recomendado.
- `posts_1x1/`: las mismas 12 imágenes en 1080×1080 (cuadrado).
- `coeficientes_referencia_real.csv`: todos los coeficientes de los modelos nuevos.
  - Columnas: `pct` = efecto en %; `pct_inf` y `pct_sup` = intervalo del 95 %; `p` = p-valor; `n_con` = cafés que tienen esa característica.

## Qué cambia frente a las regresiones anteriores

**Antes**, la base de cada grupo era "no declara". Por eso "Gesha +X %" mezclaba dos efectos:
- ser Gesha;
- que el vendedor informe la variedad.

**Ahora** cada grupo tiene dos piezas:

1. **Una dummy "declara"**, que mide cuánto más caros son los cafés que informan ese dato. Por ejemplo, los que dicen la variedad son +13 %.
2. **Una categoría real de referencia**, que se omite. Se cambian en el bloque `REF` del script:

| Grupo | Referencia |
|---|---|
| Variedad | Caturra/Catuaí |
| Proceso | lavado |
| País | Brasil |
| Tueste | medio |
| Uso | omni |

**Excepción:** en el modelo de México no hay suficientes cafés de Brasil, así que allí la referencia de país es México. El script lo avisa con un mensaje.

**Consecuencias:**
- Con esta referencia, la **prima del natural casi desaparece**: frente a un lavado sale +2 %, no significativa. Antes, frente a "no declara", salía +15 % en Suiza.
- La **fermentación especial (+18 %)** y la **Gesha (+63 %)** siguen siendo claras.
- El ajuste del modelo es prácticamente el mismo (R² ajustado 0,57): solo cambia la forma de leer los coeficientes.

Muestra y método: los mismos que en `regresiones_hedonicas.R`:
- productos en stock, de 100 a 1000 g;
- precio en USD/kg con el tipo de cambio oficial de la Fed;
- log(precio) estimado por MCO;
- errores estándar agrupados por vendedor.
