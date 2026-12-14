# 4_price_of_love: "the price of falling in love"

Cuánto cuesta la misma cita en 15 ciudades y cuántas horas de salario mínimo hacen falta.

- `price_of_love.py`: calcula todo y dibuja los posts (`python price_of_love.py`; necesita matplotlib; usa Inter y JetBrains Mono si están instaladas).
- `price_of_love.csv`: una fila por ciudad con precios locales, tipo de cambio (fecha y fuente), total en USD, salario mínimo (norma, fuente, método horario) y horas de trabajo.
- `posts_4x5/` (1080×1350) y `posts_1x1/` (1080×1080): 01 coste en USD, 02 horas de trabajo, 03 metodología.
- `palomitas_encontradas.csv`: precios de palomitas que sí encontramos (solo 4 ciudades y no comparables); no entran en el total.

## Cesta (igual en todas las ciudades)
2 entradas de cine (estreno internacional) + cena para dos en restaurante de gama media (tres platos, sin bebidas) + 2 refrescos 0,33 l en restaurante + taxi ida y vuelta de 5 km (bajada de bandera + 5 × precio/km, dos veces). Fuente: Numbeo, "last update 14 December 2026", leído el 14-12-2026.

**Fuera de la cesta:** palomitas (no hay fuente comparable para todas las ciudades; las webs de cines bloquean el acceso o no publican precios) y Uber (no publica tarifas públicas comparables; se usa la tarifa estándar de taxi como aproximación).

## Salario mínimo por hora (vigente en diciembre de 2026, bruto)
- Si la norma fija una cifra por hora, se usa esa (Francia, Alemania, Reino Unido, Ginebra, Nueva York, Argentina, Brasil).
- Si no: salario del año (mensual × pagas que fija la norma: 14 en España y Portugal, 12 en el resto) / (jornada legal semanal × 52). México: diario × 7 / 48 h.
- Suiza: salario mínimo de Ginebra (no hay nacional), por eso la ciudad suiza es Ginebra.
- Italia: no hay salario mínimo legal; se usa el nivel más bajo (VII) del convenio de comercio (CCNL terziario Confcommercio).
- Jornadas: 48 h México, Perú, Uruguay; 42 h Colombia (desde 15-07-2026) y Chile (desde 26-04-2026); 40 h España, Italia, Portugal.

## Avisos
- Numbeo son datos declarados por usuarios. En Bogotá Numbeo daba 7.900 COP/km de taxi, unas 5 veces la tarifa oficial: se sustituye por la tarifa del Decreto Distrital 042 de 2026 (banderazo 4.500 COP + 159 COP cada 100 m). En Lima no hay taxímetro oficial y el dato de Numbeo (7 PEN/km) también parece alto: se deja tal cual.
- Tipos de cambio: BCE 11-12-2026 (EUR, GBP, CHF, MXN, BRL); TRM 14-12 (COP); SUNAT 10-12 (PEN); cierre 11-12 (CLP); mayorista oficial 11-12 (ARS); BCU 11-12 (UYU). Las horas de trabajo no dependen del tipo de cambio.
