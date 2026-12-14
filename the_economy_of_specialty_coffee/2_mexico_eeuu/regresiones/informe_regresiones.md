# Regresiones hedónicas del precio del café de especialidad: Suiza, México y EE. UU.

Script: `regresiones_hedonicas.R`. Se ejecuta completo con `Rscript regresiones_hedonicas.R` en unos 30 s, sin errores. También se puede correr por bloques en RStudio. No modifica nada de `../output/`.

## 1. Precio en USD con el tipo de cambio oficial

| Mercado | Fuente principal | Fecha del tipo | Unidades por USD | Robustez |
|---|---|---|---|---|
| CH | Fed H.10, *noon buying rate* (= FRED DEXSZUS) | 04-12-2026 (captura 06-12, domingo) | 0,8510 CHF | BCE cruzado vía EUR, 04-12: 0,8539 |
| MX | Fed H.10 (= FRED DEXMXUS) | 04-12-2026 (captura 13-12) | 19,7440 MXN | **Banxico FIX 11-12: 19,9222** |
| US | — | — | 1 | — |

- FRED no respondió (*timeout*). Por eso leí directamente la publicación semanal H.10 de federalreserve.gov, que es la fuente de esas dos series de FRED.
- La H.10 que cubre la semana del 7 al 11 de diciembre sale el lunes 14-12. Por eso, para MX el tipo principal tiene un desfase de 9 días. El FIX de Banxico del 11-12 (robustez) es el dato del último día hábil.
- El portal del SNB solo ofrece por API medias mensuales y anuales, no el tipo diario. Para el CHF, la robustez usa el BCE.
- Todo queda en `fx_oficial.csv`. Las páginas originales están en `fx_raw/`. Con `DESCARGAR_FX <- TRUE` el script vuelve a bajarlas.
- Dentro de cada país el tipo de cambio es una constante. Por eso **no altera ningún coeficiente de M1**; en los modelos internacionales solo cambia el efecto fijo de mercado.
  - Con Banxico/BCE el efecto de MX pasa de −32,4 % a −32,8 %.

## 2. Muestra

- **Una observación** es un producto en un formato concreto.
- **Muestra principal:** productos en stock, formatos de 100 a 1000 g, con precio y peso.
- **Exclusiones:** quité 23 filas (16 de MX y 7 de US), documentadas en `excluidos_regresion.csv`:
  - el precio de relleno de U026 "Eugenioides" (94.218,95 USD por 4 oz);
  - 5 filas de Onyx con precio mayorista o de marca blanca;
  - granos para "curar" molinos;
  - productos mexicanos que no son café en grano: bebida en litros, concentrado, dulces, café con azúcar y un cuaderno.
- Los descafeinados se mantienen, con una dummy propia.
- **Errores estándar:** agrupados por vendedor (sandwich::vcovCL, HC1).
- **Especificación:**
  - log(USD/kg) ~ log(peso)
    - + origen (país, con ≥5 productos)
    - + familia de variedad + grupo de proceso (multietiqueta, misma lógica que `limpieza_y_dummies.R`)
    - + altitud y puntaje (centrados, con dummy de faltante; no se imputan)
    - + n.º de notas + blend + decaf + robusta
    - + orgánico, fairtrade, direct trade
    - + microlote, lote de competición, premio
    - + uso + tueste + oferta + tipo de vendedor.
- La categoría base de cada grupo de dummies es "no declarado".

## 3. Tamaño y ajuste

| Modelo | N | Productos | Vendedores | R² ajustado |
|---|---|---|---|---|
| M1 CH | 3.243 | 1.096 | 79 | 0,605 |
| M1 MX | 780 | 342 | 38 | 0,589 |
| M1 US | 4.540 | 1.670 | 78 | 0,424 |
| M2 internacional (efectos fijos de mercado) | 8.563 | 3.108 | 195 | 0,568 |
| M3 con interacciones | 8.563 | 3.108 | 195 | 0,569 |
| M4 con efectos fijos de vendedor | 8.563 | 3.108 | 195 | 0,750 |
| M2 incluyendo agotados | 16.527 | 6.664 | 198 | 0,669 |

Las columnas de robustez por país (con agotados y con dummies de formato en vez de log(peso)) están en `tablas_regresion.html`.

## 4. Primas principales (exp(b)−1, en stock; significativas al 5 %)

**Suiza**
- Origen Jamaica (Blue Mountain): +258 %
- Panamá: +168 %
- Variedades "exóticas" (Sidra, Chiroso…): +64 %
- Gesha: +56 %
- Ecuador: +31 %
- Fermentación especial: +27 %
- Altitud: +22 % por cada 1000 m más
- Proceso honey: +18 %
- Natural: +15 %
- Blend: −19 %
- Tuestes medium y medium-light frente a "no declarado": entre −21 % y −28 %
- Doblar el tamaño del paquete: −13 % por kg (log peso −0,20)

**México**
- Origen Colombia (café importado): +90 %
- Gesha: +88 %
- Otros orígenes importados raros: +79 %
- Cafetería frente a tostador: +60 %
- Fermentación especial: +42 %
- Honey: +40 %
- Natural: +16 %
- Tueste oscuro: −26 %
- Cooperativa: −39 %
- Cadena: −28 %
- Elasticidad al tamaño más fuerte que en los otros países: −0,28

**EE. UU.**
- Origen Hawái (Kona/Ka'u): +393 %
- Ecuador: +88 %
- Gesha: +75 %
- Panamá: +34 %
- Kenia: +20 %
- Fermentación especial: +16 %
- Honey: +11 %
- Blend: −16 %
- Tuestes declarados: entre −11 % y −12 %
- Híbridos de Timor: −8 %
- Caturra/Catuaí: −7 %
- Papúa Nueva Guinea: −9 %
- El natural no tiene prima (+1,5 %, no significativo)

**Internacional (M2, efectos fijos de mercado)**
- Hawái: +338 %
- Jamaica: +233 %
- Gesha: +73 %
- Cafetería: +69 %
- Ecuador: +52 %
- Panamá: +50 %
- Fermentación especial: +21 %
- Blend: −15 %
- Cooperativa: −45 %
- Finca: −37 %
- Cadena: −32 %
- Log peso: −0,245

Con efectos fijos de vendedor (M4), es decir, comparando cafés de la misma tienda, siguen siendo robustas:
- Gesha: +69 %
- Panamá: +61 %
- Fermentación especial: +20 %
- Kenia: +15 %
- Blend: −12 %

## 5. Nivel de precios por mercado (base Suiza)

| | Diferencia bruta de la media de log(USD/kg) | M2, mismos atributos | M2 con tipo de Banxico/BCE | M2 incluyendo agotados |
|---|---|---|---|---|
| México | −29,5 % | **−32,4 %** (EE 0,091) | −32,8 % | −28,7 % |
| EE. UU. | +36,7 % | **+28,0 %** (EE 0,049) | +28,4 % | +34,4 % |

- Precio mediano en la muestra principal: CH 52,8 USD/kg, MX 32,9 USD/kg y US 67,6 USD/kg.
- Con los mismos atributos, el café de especialidad cuesta en EE. UU. alrededor de un 28 % más que en Suiza, y en México alrededor de un 32 % menos.
- Una parte de la prima bruta de EE. UU. se explica por su composición: más Gesha, más lotes de Panamá y Hawái, y paquetes más pequeños.

## 6. ¿Son iguales las primas entre países? (M3, base Suiza; p de un Wald conjunto)

| Atributo | CH | MX | US | p de igualdad |
|---|---|---|---|---|
| Gesha | +74 % | +85 % | +80 % | 0,93: **misma prima en los tres** |
| Natural | +15 % | +17 % | +1 % | 0,004: **sin prima en EE. UU.** |
| Fermentación especial | +28 % | +41 % | +13 % | 0,040: menor en EE. UU. |
| Origen África | +5 % | +58 % | +3 % | 0,003: prima solo en MX |
| Origen Sudamérica | −3 % | +112 % | +4 % | 0,001: prima solo en MX |
| Origen Centroamérica | +7 % | +15 % | +1 % | 0,28 |
| Altitud (+1000 m) | +18 % | +19 % | +7 % | 0,54 |
| Lote de competición | +40 % | +33 % | 0 % | 0,10 |
| Decaf | −3 % | −10 % | −4 % | 0,60 |

**Cómo leerlo:**
- La prima de la Gesha es universal.
- La prima por proceso natural o fermentado es menor en EE. UU., donde ya es la norma: el 63 % de su oferta declara proceso.
- En México, el café de origen importado (Colombia, Etiopía, Kenia, Ruanda…) es una gama de lujo, con primas del 60–110 % frente al café nacional o sin origen declarado.

## 7. Advertencias

1. **Selección por stock.** En EE. UU. solo el 41 % de las filas está en stock, porque muchas tiendas Shopify siguen mostrando lotes ya vendidos.
   - Si se incluyen los agotados, el R² de EE. UU. sube de 0,42 a 0,60 y aparecen primas como Panamá +84 %: son subastas caras que se agotan.
   - La muestra en stock refleja mejor la oferta actual, pero infravalora los lotes de lujo.
2. **Faltantes.** No he imputado nada.
   - Variedad, altitud, puntaje y tueste faltan con frecuencia: los publican, por ejemplo, el 23 % de las filas en CH y el 31 % en US para la altitud.
   - Las dummies "declara X" recogen en parte la calidad de la información del vendedor, no solo el atributo.
   - El puntaje casi nunca se publica, así que su coeficiente es poco informativo.
3. **Colinealidad.**
   - Gesha está muy ligada a Panamá, y los lotes de competición a Gesha y premios. Las primas individuales de estas variables deben leerse juntas.
   - En EE. UU. todos los vendedores son tostadores, así que el tipo de vendedor no se identifica allí.
   - En M4 los efectos fijos absorben el mercado y el tipo de vendedor.
4. **México.** La muestra es pequeña (780 observaciones, 38 vendedores) y los intervalos son amplios. Las primas de origen importado se apoyan en pocos tostadores.
5. **Varias filas por producto.** Cada formato de un producto es una fila. El agrupamiento por vendedor lo tiene en cuenta en los errores estándar, pero los productos con más formatos pesan más.
6. **Tipo de cambio.** Con el H.10 hay 9 días de desfase para MX. Solo afecta al nivel de México (Banxico FIX: −32,8 % frente a −32,4 %).
7. **Notas de cata.** El n.º de notas se calcula partiendo el texto libre por comas, puntos y conjunciones: es una aproximación.

## 8. Archivos (`2_mexico_eeuu/regresiones/`)

- `regresiones_hedonicas.R`: script comentado en español.
- `fx_oficial.csv` y `fx_raw/`: tipos de cambio y páginas de origen (H.10, Banxico, SNB).
- `tablas_regresion.html`: tablas M1–M4 y de robustez, con prima %, b y EE agrupados.
- `tablas_regresion.csv`: todos los coeficientes, en formato largo.
- `resumen_modelos.csv`: N, productos, vendedores y R² de cada modelo.
- `primas_m3_por_mercado.csv`: primas implícitas de M3 con IC y contraste de igualdad.
- `nivel_precios_mercado.csv`: diferencias de nivel de precios por mercado.
- `grafico_primas_por_pais.png`: comparación de primas de M1 entre países.
- `grafico_primas_m3.png`: primas implícitas de M3 por mercado.
- `excluidos_regresion.csv`: filas excluidas, con su motivo.
- `run_log.txt`: salida de la última ejecución.
