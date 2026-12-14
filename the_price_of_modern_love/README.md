# The price of modern love

How much does the same date cost in 15 cities, and how many hours of minimum wage does it take to pay for it?

**The basket (identical everywhere):** 2 cinema tickets + dinner for two at a mid-range restaurant (three
courses, no drinks) + 2 soft drinks (0.33 l) + a 5 km taxi ride there and back.

**Cities:** Mexico City, Bogotá, Lima, Santiago, Buenos Aires, São Paulo, Montevideo, Madrid, Paris, Berlin,
Rome, Lisbon, London, Geneva and New York.

## Files

| File | What it is |
|---|---|
| `price_of_love.csv` | One row per city: local prices, exchange rate (date and source), total in USD, hourly minimum wage (rule, source, method) and hours of work needed. |
| `price_of_love.py` | Computes everything and draws the posts (`python price_of_love.py`, needs matplotlib). |
| `fuentes/numbeo_2026-12-14.csv` | Numbeo prices as read on 14 December 2026. |
| `palomitas_encontradas.csv` | Popcorn prices we did find (only 4 cities, not comparable, so not in the total). |
| `posts_4x5/`, `posts_1x1/` | The published images. |
| `LEEME.md` | Full methodology in Spanish: minimum-wage rules by country, working hours, exchange-rate sources and caveats. |

## Caveats

Numbeo prices are reported by users. In Bogotá the Numbeo taxi fare was about 5 times the official rate, so the
official fare (Decreto Distrital 042 de 2026) is used instead. Popcorn and ride-hailing apps are left out because
there is no comparable public source for every city. Hours of work do not depend on exchange rates.

Licences: see the [main README](../README.md).
