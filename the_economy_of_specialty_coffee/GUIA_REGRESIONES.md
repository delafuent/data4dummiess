# Guía sencilla de las regresiones y los gráficos

Esta guía explica los dos scripts de R del proyecto, basándose en su código real:

| Script | Mercado | Precio | Muestra |
|---|---|---|---|
| `limpieza_y_dummies.R` (análisis suizo) | Solo Suiza | CHF por kg | Las 3 709 filas con precio por kg (todas, en stock o no, cualquier tamaño) |
| `regresiones_hedonicas.R` (análisis internacional) | Suiza, México, EE. UU. | USD por kg (tipo de cambio oficial Fed H.10) | Solo en stock y paquetes de 100–1000 g |

Por eso los números no coinciden exactamente entre los dos (por ejemplo, la prima de la Gesha en Suiza es ≈ +90 % en el primero y +56 % en el segundo): la muestra y los controles son distintos.

---

## 1. Qué es una regresión aquí

Todas las regresiones del proyecto son del mismo tipo: **regresión lineal por mínimos cuadrados ordinarios (MCO, `lm()` en R)**, con esta forma:

```
log(precio por kg) = constante + b1·X1 + b2·X2 + ... + error
```

Es lo que en economía se llama una **regresión hedónica**: el precio de un producto se descompone en el "valor" de cada una de sus características (variedad, proceso, origen, altitud, tamaño del paquete…).

Cada fila es **un café en un formato concreto** (por ejemplo, "Gesha de Panamá, 250 g").

---

## 2. "Regresión con dummies" frente a "regresión normal"

No son dos métodos distintos. Es **la misma regresión lineal**; lo que cambia es **el tipo de variable explicativa** que pones a la derecha.

**Variable continua** (la regresión "normal" que uno se imagina): por ejemplo la altitud o el log del peso del paquete. El coeficiente es una **pendiente**: cuánto cambia el precio por cada unidad más.
- `altitud_c_km`: +1 000 m de altitud → el precio sube ≈ +14 % (gráfico suizo).
- `log_peso`: es una elasticidad. En el modelo internacional de Suiza vale −0,20: doblar el tamaño del paquete baja el precio por kilo un 2^(−0,20) − 1 ≈ −13 %.

**Variable dummy (dicotómica, 0/1)**: vale 1 si el café tiene la característica y 0 si no. Por ejemplo `varfam_geisha = 1` si el café es Gesha. El coeficiente **no es una pendiente**, es **una diferencia de nivel frente a una categoría base**.
- La base, en todos los grupos, es "**no declara**" (`*_sin_info`): el café que no dice su variedad / proceso / origen. Esa dummy se deja fuera de la regresión a propósito (si se metieran todas, R no podría separar sus efectos de la constante).
- Ejemplo: "Gesha +90 %" significa: un café Gesha cuesta ≈ 90 % más por kilo que un café **que no declara variedad**, con el mismo proceso, origen, tamaño, tueste, etc.

**Particularidad de este proyecto: dummies multietiqueta.** Un café puede tener varias variedades ("Caturra; Bourbon") o varios países (blends "Brasil; India"). Entonces vale 1 en todas las que aparecen. La función `crear_dummies()` lo hace así, y agrupa en `..._otra` las categorías con menos de 5 productos (`MIN_PRODUCTOS`).

**Factores**: `uso`, `tueste`, `tipo_vendedor` son variables con un solo valor por fila. R crea solo sus dummies (con `relevel` se fija la base). Es exactamente lo mismo que una dummy hecha a mano.

**Efectos fijos**: en el análisis internacional, M2 lleva dummies de mercado (`mercado_MX`, `mercado_US`) y M4 una dummy **por cada vendedor**. Siguen siendo dummies: M4 compara cafés **dentro de la misma tienda**, quitando el efecto "esta tienda es cara".

---

## 3. ¿Por qué log(precio) y no el precio tal cual?

1. **El precio por kilo es muy asimétrico.** La mayoría está entre 20 y 100 CHF/kg, pero hay lotes de 300–700 CHF/kg. Con el precio en nivel, esos pocos cafés carísimos dominarían la regresión. Con el logaritmo la distribución se vuelve casi simétrica (es el histograma de la sección 3 del script).
2. **Las primas son proporcionales, no fijas.** Que un café sea Gesha no le suma "15 CHF" siempre; le suma un porcentaje: más francos en una tienda cara, menos en una barata. El log recoge justamente eso.
3. **Se puede comparar entre países y monedas.** Un +56 % en Suiza y un +75 % en EE. UU. se comparan directamente; 15 CHF frente a 20 USD, no. Además, como el tipo de cambio es una constante dentro de cada país, no cambia ningún coeficiente de M1: solo mueve la constante.
4. **El ajuste es mejor** y los errores son más homogéneos.

**Cómo se lee:** si el coeficiente es *b*, la diferencia de precio es **(exp(b) − 1) × 100 %**. El script lo calcula así (`round((exp(coef(m5)[-1]) - 1) * 100, 1)`) y es lo que dibujan los gráficos.
- b = 0,64 → exp(0,64) − 1 = +90 %.
- Para *b* pequeños (menos de ±0,1), *b × 100* ya es casi el porcentaje.

Se podría estimar con el precio en nivel (el coeficiente sería "CHF más por kilo"), pero por los puntos 1–3 el log es la especificación estándar en precios hedónicos.

---

## 4. ¿Por qué lineal y no logística?

- La **regresión logística** sirve cuando la **variable dependiente** (la de la izquierda) es **binaria**: sí/no, 0/1. Por ejemplo: "¿está el café agotado?" o "¿el café es Gesha?". Estima una **probabilidad**.
- Aquí la variable dependiente es el **precio**, que es **continuo**. Por eso se usa una regresión **lineal** (MCO).
- Que las variables de la **derecha** sean dummies no convierte la regresión en logística. Lo que decide el tipo de modelo es la variable de la izquierda.
- Ojo con los nombres: "**log**-lineal" (log del precio, lo que hacemos) ≠ "**logística**" (logit).

Si un día quieres un modelo logístico en esta base, un buen ejemplo sería: probabilidad de que un café esté agotado según su precio y características (`glm(..., family = binomial)`).

---

## 5. Errores estándar agrupados por vendedor

Un mismo café aparece varias veces (250 g, 500 g, 1 kg) y cada vendedor tiene muchos cafés, así que las filas no son independientes. Los errores estándar "agrupados por vendedor" (`sandwich::vcovCL`) tienen esto en cuenta: los intervalos de confianza salen más anchos y más honestos. Los coeficientes no cambian; solo cambia cuánta confianza les damos.

---

## 6. Modelos del análisis suizo (`limpieza_y_dummies.R`, sección 10)

Variable dependiente: `log_price_kg` = log(CHF por kg). Controles comunes (`controles`): log del peso, uso (espresso/filtro/omni), tueste, decaf, orgánico, robusta, blend.

| Modelo | Qué añade a los controles | Pregunta |
|---|---|---|
| `m1` | Familias de variedad (`varfam_`) | ¿Cuánto vale cada variedad? |
| `m2` | Grupos de proceso (`procgr_`) | ¿Cuánto vale lavado / natural / honey / fermentación especial? |
| `m3` | Países de origen (`pais_`) | ¿Cuánto vale cada país? |
| `m4` | Puntuación de cata centrada en 85 + dummy `tiene_score` | ¿Cuánto vale 1 punto de cata? |
| `m4b` | Puntuación, solo en los ~170 productos que la publican | Lo mismo, en la submuestra |
| `m5` | **Modelo conjunto**: variedad + proceso + región + score + altitud + lote especial + premio + direct trade + fairtrade + tipo de vendedor + controles | El modelo principal; de él salen los dos gráficos |

### Gráfico `grafico_coeficientes.png` (modelo m5)

- Cada punto es el **efecto en % sobre el precio por kilo** frente a la base ("no declara"), manteniendo todo lo demás igual.
- La raya horizontal es el **intervalo de confianza del 95 %**. Si la raya **cruza la línea discontinua del 0**, el efecto **no es estadísticamente distinto de cero**.
- Colores: verde = variedad, marrón = proceso, azul = región, morado = calidad.

Lo que dice (valores aproximados leídos del gráfico):
- **Variedad:** Gesha ≈ +90 %, "exóticas" (Sidra, Chiroso) ≈ +60 %, SL28/SL34 de Kenia ≈ +33 %. Caturra, Bourbon, Typica, Pacamara, heirloom etíope: ≈ 0 (no significativos).
- **Proceso:** fermentación especial (anaeróbico, maceración carbónica) ≈ +30 %, natural ≈ +15 %, honey ≈ +12 %, lavado ≈ +7 % (al límite).
- **Región:** "islas premium" (Jamaica Blue Mountain, Hawái Kona) ≈ +240 %, el efecto más grande de todos. "Latam sin especificar" sale ≈ +43 % pero con muy pocos productos y un intervalo muy ancho: no darle mucho peso. África, Asia, Sudamérica, Centroamérica: entre 0 y +10 %.
- **Calidad:** +1 000 m de altitud ≈ +14 % (justo significativo). Puntuación de cata, lote especial y premio: positivos, pero sus intervalos cruzan el 0 (pocos cafés los publican).

### Gráfico `grafico_ajuste.png` (modelo m5)

- Cada punto es una fila (café × formato). Eje X: precio que **predice** el modelo; eje Y: precio **observado**. Ambos en escala logarítmica.
- La **diagonal roja** es la predicción perfecta. Cuanto más pegados a ella, mejor.
- **R² ajustado = 0,61**: las características del café explican ≈ 61 % de las diferencias (en log) de precio entre cafés.
- Los puntos muy por encima de la línea (500–700 CHF/kg observados con ≈ 50 predichos) son cafés que el modelo no sabe explicar: lotes de competición, latas pequeñas, etc.
- Las "filas" horizontales de puntos son muchos cafés con exactamente el mismo precio (vendedores con precio único para su gama).

---

## 7. Modelos del análisis internacional (`regresiones_hedonicas.R`)

Variable dependiente: log(USD por kg). Muestra principal: en stock, 100–1000 g. Errores agrupados por vendedor.

| Modelo | Qué es | Para qué |
|---|---|---|
| **M1** (CH, MX, US) | Una regresión por país | Primas de cada atributo dentro de cada mercado |
| M1 `_todos` | Igual, incluyendo agotados | Robustez |
| M1 `_formato` | Dummies de formato en lugar de log(peso) | Robustez |
| **M2** internacional | Los tres países juntos + dummies de mercado (`mercado_MX`, `mercado_US`) | ¿Cuánto más caro / barato es cada país **con los mismos atributos**? MX ≈ −32 %, EE. UU. ≈ +28 % frente a Suiza |
| M2 `tc_robustez` / `todos` / `region` | Otro tipo de cambio (Banxico/BCE), con agotados, origen por regiones | Robustez |
| **M3** interacciones | M2 + (mercado × atributo) | ¿La prima es igual en los tres países? (contraste de Wald). Gesha: igual en los tres; natural: sin prima en EE. UU. |
| **M4** efectos fijos de vendedor | M2 + una dummy por vendedor | Compara cafés de la misma tienda. R² sube a 0,75. Gesha +69 %, fermentación +20 %, blend −12 % siguen siendo robustos |

Los resultados completos y las advertencias están en `informe_regresiones.md` y `tablas_regresion.html` (carpeta de regresiones de México/EE. UU.). Los gráficos de esa carpeta se leen igual que los suizos: `coef_*` = gráficos de coeficientes; `ajuste_*` = observado frente a predicho; `comparativo_*` = comparación entre países.
