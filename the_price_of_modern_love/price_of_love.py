"""
the price of falling in love
cost of the same date in 16 cities + hours of minimum-wage work needed.
writes: price_of_love.csv, posts_4x5/*.png (1080x1350), posts_1x1/*.png (1080x1080)
run: python price_of_love.py   (needs matplotlib; uses Inter + JetBrains Mono if found)
"""
import csv, os, textwrap
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

OUT = Path(os.environ.get("PRICE_OF_LOVE_OUT", Path(__file__).parent))
FONT_DIRS = [os.environ.get("FONT_DIR", "/tmp/fonts"), r"C:\Windows\Fonts"]

# ---------------------------------------------------------------- fonts
SANS, MONO = "DejaVu Sans", "DejaVu Sans Mono"
for d in FONT_DIRS:
    for p in Path(d).rglob("*.ttf") if Path(d).exists() else []:
        if p.name in ("Inter-Regular.ttf", "Inter-Bold.ttf", "JetBrainsMono-Regular.ttf", "JetBrainsMono-Bold.ttf"):
            fm.fontManager.addfont(str(p))
names = {f.name for f in fm.fontManager.ttflist}
if "Inter" in names: SANS = "Inter"
if "JetBrains Mono" in names: MONO = "JetBrains Mono"

# ---------------------------------------------------------------- palette (same as 3_instagram)
NEON, ORANGE, VIOLET, BG, INK = "#DAFF04", "#FE572B", "#6A5AC7", "#F3EFEC", "#211F20"
INK2, BOX, GRID = "#5a5657", "#FAF8F6", "#DDD7D2"
REGION_COL = {"latin america": ORANGE, "europe": VIOLET, "us": INK}

# ---------------------------------------------------------------- data
# prices: numbeo.com city pages, local currency, "last update: 14 december 2026" (read 2026-12-14)
# columns: city, country, region, currency, meal_for_two, soft_drink, taxi_start, taxi_km, ticket
NUMBEO = [
 ("mexico city","mexico","latin america","MXN",930.00,34.37,35.00,8.50,96.00),
 ("bogotá","colombia","latin america","COP",145000.00,4288.24,5600.00,7900.00,24600.00),
 ("lima","peru","latin america","PEN",120.00,4.32,8.00,7.00,25.00),
 ("santiago","chile","latin america","CLP",50000.00,1660.00,450.00,900.00,7500.00),
 ("buenos aires","argentina","latin america","ARS",100000.00,3548.31,1920.00,1080.56,16324.97),
 ("são paulo","brazil","latin america","BRL",250.00,6.96,6.78,4.80,50.00),
 ("montevideo","uruguay","latin america","UYU",2700.00,105.84,75.00,41.30,490.00),
 ("madrid","spain","europe","EUR",65.00,3.07,2.55,1.40,10.00),
 ("paris","france","europe","EUR",70.00,4.16,3.00,1.30,14.90),
 ("berlin","germany","europe","EUR",68.20,3.11,4.30,2.80,13.90),
 ("rome","italy","europe","EUR",70.00,2.53,4.00,1.33,10.00),
 ("lisbon","portugal","europe","EUR",55.00,2.10,3.62,0.60,8.50),
 ("london","uk","europe","GBP",76.00,2.33,4.40,2.57,13.99),
 ("geneva","switzerland","europe","CHF",120.00,3.96,6.25,3.20,20.00),
 ("new york","usa","us","USD",119.88,3.91,3.00,2.17,20.99),
]
NUMBEO_URL = "https://www.numbeo.com/cost-of-living/in/{}"
SLUG = {"mexico city":"Mexico-City","bogotá":"Bogota","lima":"Lima","santiago":"Santiago",
        "buenos aires":"Buenos-Aires","são paulo":"Sao-Paulo","montevideo":"Montevideo","madrid":"Madrid",
        "paris":"Paris","berlin":"Berlin","rome":"Rome","lisbon":"Lisbon","london":"London",
        "geneva":"Geneva","new york":"New-York"}

# local currency units per 1 USD
# ECB reference rates 2026-12-11 (EUR per USD = 1/1.0820; other = rate / 1.0820); others = central bank / official
EURUSD = 1.0820
FX = {
 "USD": (1.0, "-", "-"),
 "EUR": (1/EURUSD, "2026-12-11", "ECB euro reference rate (1 EUR = 1.0820 USD)"),
 "GBP": (0.83505/EURUSD, "2026-12-11", "ECB reference rates, cross via USD"),
 "CHF": (0.9297/EURUSD, "2026-12-11", "ECB reference rates, cross via USD"),
 "MXN": (21.5423/EURUSD, "2026-12-11", "ECB reference rates, cross via USD"),
 "BRL": (6.2078/EURUSD, "2026-12-11", "ECB reference rates, cross via USD"),
 "COP": (3507.07, "2026-12-14", "TRM, Superintendencia Financiera (via dolar-colombia.com)"),
 "PEN": (3.472, "2026-12-10", "SUNAT selling rate (via expreso.com.pe)"),
 "CLP": (1025.5, "2026-12-11", "market close (emol.com)"),
 "ARS": (1628.0, "2026-12-11", "official wholesale rate close (forbesargentina.com)"),
 "UYU": (41.513, "2026-12-11", "BCU interbank rate (via cotizacion.uy)"),
}

# minimum wage in force in december 2026.
# hourly: official hourly rate where the law sets one; otherwise
#   (monthly or daily minimum x payments per year fixed by that law) / (legal weekly hours x 52)
MW = {
 "mexico":   dict(rate="315.04 MXN/day", hourly=315.04*7/48, method="daily x 7 / 48 h week",
                  source="CONASAMI, general minimum wage from 2026-01-01 (bloomberglinea.com)"),
 "colombia": dict(rate="1,750,905 COP/month", hourly=1750905*12/(42*52), method="monthly x 12 / (42 h x 52); 42 h week since 2026-07-15 (ley 2101 de 2021)",
                  source="Decreto 0159 de 2026, 2026-02-19 (procuraduria.gov.co)"),
 "peru":     dict(rate="1,230 PEN/month", hourly=1230*12/(48*52), method="monthly x 12 / (48 h x 52)",
                  source="D.S. 015-2026-TR, RMV from 2026-10-01 (elperuano.pe)"),
 "chile":    dict(rate="553,553 CLP/month", hourly=553553*12/(42*52), method="monthly x 12 / (42 h x 52); 42 h week since 2026-04-26 (ley 21.561)",
                  source="Ley 21.830, IMM 18-65 years from 2026-05-01 (KPMG alerta laboral 22-06-2026)"),
 "argentina":dict(rate="406,400 ARS/month; 2,032 ARS/hour", hourly=2032.0, method="official hourly rate",
                  source="Resolución 4/2026 CNEPSMVM, from 2026-12-01 (canal26.com)"),
 "brazil":   dict(rate="1,621 BRL/month; 7.37 BRL/hour", hourly=7.37, method="official hourly rate (monthly / 220 h)",
                  source="Decreto 12.797 de 2025-12-23, from 2026-01-01 (agenciagov.ebc.com.br)"),
 "uruguay":  dict(rate="25,383 UYU/month", hourly=25383*12/(48*52), method="monthly x 12 / (48 h x 52); commerce works 44 h",
                  source="salario mínimo nacional from 2026-07-01 (wageindicator.org, datosuruguay.com)"),
 "spain":    dict(rate="1,221 EUR/month x 14 = 17,094 EUR/year", hourly=17094/(40*52), method="annual / (40 h x 52)",
                  source="Real Decreto 126/2026, from 2026-01-01 (fieldfisher.com)"),
 "france":   dict(rate="12.51 EUR/hour", hourly=12.51, method="official hourly rate (SMIC brut)",
                  source="Décret 2026-1082 du 25-11-2026, from 2026-12-01 (code.travail.gouv.fr)"),
 "germany":  dict(rate="13.90 EUR/hour", hourly=13.90, method="official hourly rate",
                  source="Fünfte Mindestlohnanpassungsverordnung, from 2026-01-01 (bundesregierung.de)"),
 "italy":    dict(rate="1,422.27 EUR/month x 14 (no legal minimum)", hourly=1422.27*14/(40*52), method="annual / (40 h x 52); proxy = lowest grade (VII) of the CCNL terziario confcommercio",
                  source="CCNL terziario confcommercio, table from 2026-11-01 (pmi.it, 2026-11-03)"),
 "portugal": dict(rate="920 EUR/month x 14", hourly=920*14/(40*52), method="annual / (40 h x 52)",
                  source="RMMG 2026 (portugal.gov.pt, 2025-12-17)"),
 "uk":       dict(rate="12.71 GBP/hour", hourly=12.71, method="official hourly rate (national living wage, 21+)",
                  source="national living wage from 2026-04-01 (gov.uk)"),
 "switzerland": dict(rate="24.59 CHF/hour (canton of geneva; no national minimum)", hourly=24.59, method="official hourly rate",
                  source="salaire minimum genevois 2026, from 2026-01-01 (ge.ch)"),
 "usa":      dict(rate="17.00 USD/hour (new york city)", hourly=17.00, method="official hourly rate",
                  source="new york state minimum wage, nyc, from 2026-01-01 (governor.ny.gov)"),
}

TAXI_KM, TRIPS = 5, 2

# taxi overrides where numbeo's user-reported fare is clearly off the official meter tariff.
# bogotá: numbeo says 7,900 COP/km; decreto distrital 042 de 2026 sets 159 COP per 100 m (= 1,590 COP/km)
# and a banderazo of 4,500 COP (taxímetro, nivel básico, without waiting time).
TAXI_OVERRIDE = {
 "bogotá": (4500.0, 1590.0, "official meter tariff 2026, decreto distrital 042 de 2026 (alcaldiabogota.gov.co, norma i=192138); "
                            "numbeo said start 5,600 + 7,900/km"),
}

rows = []
for city, country, region, cur, meal, soft, t0, tkm, ticket in NUMBEO:
    tickets, drinks = 2*ticket, 2*soft
    taxi_src = "numbeo (standard tariff)"
    if city in TAXI_OVERRIDE:
        t0, tkm, taxi_src = TAXI_OVERRIDE[city]
    ride = TRIPS*(t0 + TAXI_KM*tkm)
    total = tickets + meal + drinks + ride
    fx, fx_date, fx_src = FX[cur]
    w = MW[country]
    rows.append(dict(
        city=city, country=country, region=region, currency=cur,
        cinema_ticket_x2=round(tickets, 2), dinner_for_two=round(meal, 2), soft_drinks_x2=round(drinks, 2),
        taxi_2x5km=round(ride, 2), taxi_source=taxi_src, total_local=round(total, 2),
        fx_local_per_usd=round(fx, 4), fx_date=fx_date, fx_source=fx_src,
        total_usd=round(total/fx, 2),
        tickets_usd=round(tickets/fx, 2), dinner_usd=round(meal/fx, 2), drinks_usd=round(drinks/fx, 2), taxi_usd=round(ride/fx, 2),
        min_wage_legal=w["rate"], min_wage_hourly_local=round(w["hourly"], 2), hourly_method=w["method"],
        min_wage_hourly_usd=round(w["hourly"]/fx, 2), hours_of_work=round(total/w["hourly"], 1),
        min_wage_source=w["source"],
        prices_source=NUMBEO_URL.format(SLUG[city]) + " (last update 2026-12-14)",
    ))

with open(OUT/"price_of_love.csv", "w", newline="", encoding="utf-8") as f:
    wr = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    wr.writeheader(); wr.writerows(rows)

# ---------------------------------------------------------------- post layout
FORMATS = {"4x5": (1080, 1350), "1x1": (1080, 1080)}
DPI = 100
def px(v):  # pixels -> points
    return v*72/DPI

SOURCE = ("data: numbeo city prices (last update 14 dec 2026); official minimum wages in force in dec 2026; "
          "ecb and central-bank exchange rates (10-14 dec 2026).")

def wrap(t, width): return "\n".join(textwrap.wrap(t, width))

def post(name, num, title, subtitle, draw, note, legend=True):
    title, subtitle, note = title.lower(), subtitle.lower(), note.lower()
    for f, (W, H) in FORMATS.items():
        s = 0.86 if f == "1x1" else 1
        fig = plt.figure(figsize=(W/DPI, H/DPI), dpi=DPI, facecolor=BG)
        M = 66/W
        y = 1 - 62/H
        t = wrap(title, int(36/s))
        fig.text(M, y, t, ha="left", va="top", fontfamily=SANS, fontweight="bold", fontsize=px(48*s), color=INK, linespacing=1.12)
        y -= (48*s*1.25*(t.count("\n")+1) + 14)/H
        st = wrap(subtitle, int(64/s))
        fig.text(M, y, st, ha="left", va="top", fontfamily=SANS, fontsize=px(27*s), color=INK2, linespacing=1.3)
        y -= (27*s*1.42*(st.count("\n")+1) + 34)/H
        if legend:
            x = M
            for lab, col in (("latin america", ORANGE), ("europe", VIOLET), ("new york", INK)):
                fig.text(x, y, "●", ha="left", va="center", fontsize=px(24*s), color=col, fontfamily="DejaVu Sans")
                fig.text(x + 28/W, y, lab, ha="left", va="center", fontfamily=MONO, fontsize=px(19*s), color=INK)
                x += (28 + 11.6*s*len(lab) + 40)/W
            y -= 44/H
        nt = wrap(note, int(84/s))
        nlines = nt.count("\n") + 2
        box_h = (21*s*1.38*nlines + 56)/H
        src = wrap(SOURCE, int(92/s))
        src_h = (15*s*1.4*(src.count("\n")+1) + 40)/H
        bottom = src_h + box_h + 30/H
        draw(fig, [M, bottom, 1 - 2*M, y - bottom - 10/H], s)
        # how to read it
        fig.patches.append(plt.Rectangle((M, src_h), 1 - 2*M, box_h, transform=fig.transFigure, color=BOX, zorder=0))
        fig.text(M + 28/W, src_h + box_h - 26/H, "how to read it", ha="left", va="top", fontfamily=SANS,
                 fontweight="bold", fontsize=px(21*s), color=INK)
        fig.text(M + 28/W, src_h + box_h - 26/H - 21*s*1.45/H, nt, ha="left", va="top", fontfamily=SANS,
                 fontsize=px(21*s), color=INK, linespacing=1.38)
        fig.text(M, src_h - 22/H, src, ha="left", va="top", fontfamily=MONO, fontsize=px(15*s), color=INK2, linespacing=1.4)
        d = OUT/f"posts_{f}"; d.mkdir(parents=True, exist_ok=True)
        fig.savefig(d/f"{num:02d}_{name}_{f}.png", dpi=DPI, facecolor=BG)
        plt.close(fig)
    print("post", num, name)

def bars(key, fmt, xmax_pad=1.22, ticks=None, tickfmt=str):
    def draw(fig, rect, s):
        d = sorted(rows, key=lambda r: r[key])
        L = 150*s/(fig.get_size_inches()[0]*DPI)
        ax = fig.add_axes([rect[0] + L, rect[1], rect[2] - L, rect[3]], facecolor=BG)
        ys = range(len(d))
        cols = [REGION_COL[r["region"]] for r in d]
        ax.barh(list(ys), [r[key] for r in d], color=cols, height=0.62, zorder=2)
        m = max(r[key] for r in d)
        for i, r in enumerate(d):
            ax.text(r[key] + m*0.015, i, fmt(r[key]), va="center", ha="left", fontfamily=SANS,
                    fontweight="bold", fontsize=px(20*s), color=INK)
        ax.set_yticks(list(ys)); ax.set_yticklabels([r["city"] for r in d], fontfamily=SANS, fontsize=px(20*s), color=INK)
        ax.set_xlim(0, m*xmax_pad); ax.set_ylim(-0.6, len(d) - 0.4)
        if ticks is not None:
            ax.set_xticks(ticks); ax.set_xticklabels([tickfmt(t) for t in ticks])
        for lab in ax.get_xticklabels(): lab.set_fontfamily(MONO); lab.set_fontsize(px(16*s)); lab.set_color(INK2)
        ax.grid(axis="x", color=GRID, linewidth=0.6, zorder=0)
        for sp in ax.spines.values(): sp.set_visible(False)
        ax.tick_params(length=0, pad=8)
    return draw

by_usd = sorted(rows, key=lambda r: r["total_usd"])
by_h = sorted(rows, key=lambda r: r["hours_of_work"])
lo_u, hi_u, lo_h, hi_h = by_usd[0], by_usd[-1], by_h[0], by_h[-1]

post("price_of_a_date", 1, "the price of falling in love",
     f"the same date (cinema, dinner, drinks and a taxi) costs ${lo_u['total_usd']:.0f} in {lo_u['city']} "
     f"and ${hi_u['total_usd']:.0f} in {hi_u['city']}.",
     bars("total_usd", lambda v: f"${v:.0f}", ticks=[0, 50, 100, 150, 200, 250], tickfmt=lambda t: f"${t}"),
     "each bar is the same basket in every city: 2 cinema tickets, dinner for two at a mid-range restaurant "
     "(three courses), 2 soft drinks and a taxi there and back (5 km each way). prices are what locals report "
     "to numbeo, converted to us dollars at the official exchange rate.")

post("hours_of_minimum_wage", 2, "how many hours of work is a date?",
     f"on the minimum wage, the same date takes {lo_h['hours_of_work']:.0f} hours of work in {lo_h['city']} "
     f"and {hi_h['hours_of_work']:.0f} in {hi_h['city']}.",
     bars("hours_of_work", lambda v: f"{v:.0f} h", xmax_pad=1.18, ticks=[0, 10, 20, 30, 40, 50, 60, 70], tickfmt=lambda t: f"{t} h"),
     "the bar is the cost of the date divided by the gross hourly minimum wage in force in december 2026. "
     "no exchange rate needed: prices and wages are in the same currency. 40 hours = a full work week. "
     "switzerland: geneva's minimum (no national one). italy: no legal minimum, we use the lowest grade of the "
     "retail collective agreement. new york: the city's minimum.")

def method(fig, rect, s):
    W, H = fig.get_size_inches()*DPI
    x0, y0, w, h = rect
    steps = [
        "the basket is identical everywhere: 2 cinema tickets, dinner for two at a mid-range restaurant (three courses, no drinks), 2 soft drinks and a taxi of 5 km each way.",
        "prices are numbeo's city averages (what residents report), read on 14 december 2026. the taxi is the standard tariff: start + 5 km, twice (bogotá: the official 2026 meter tariff, numbeo's looked wrong).",
        "we convert to us dollars with the official rate of each currency (ecb or the central bank, 10-14 december 2026).",
        "the minimum wage is the gross legal one in force in december 2026. when the law sets a monthly figure, hour = year's pay / (legal weekly hours x 52).",
        "popcorn and uber are not in the basket: there is no source with comparable prices for every city, and we did not want to guess.",
    ]
    cols = [ORANGE, VIOLET, INK, ORANGE, VIOLET]
    y = y0 + h - 6/H
    for i, t in enumerate(steps):
        tw = wrap(t.lower(), int(64/s))
        n = tw.count("\n") + 1
        r = 22*s
        fig.patches.append(plt.Circle(((x0*W + r)/W, (y*H - r)/H), r/W, transform=fig.transFigure, color=cols[i],
                                      zorder=3))
        # circle in figure coords distorts on non-square figs -> draw as text marker instead
        fig.patches[-1].set_visible(False)
        fig.text(x0 + r/W, y - r/H, "●", ha="center", va="center", fontsize=px(62*s), color=cols[i], fontfamily="DejaVu Sans")
        fig.text(x0 + r/W, y - r/H, str(i+1), ha="center", va="center", fontsize=px(22*s), color=BG,
                 fontfamily=MONO, fontweight="bold")
        fig.text(x0 + 64*s/W, y - 2/H, tw, ha="left", va="top", fontfamily=SANS, fontsize=px(24*s), color=INK, linespacing=1.3)
        y -= (max(n*24*s*1.45, 46*s) + 24*s)/H

post("how_we_did_it", 3, "how we did it", "five steps, zero formulas.", method, legend=False,
     note="the result is a comparison of the same night out, not of what a typical couple spends. "
          "numbeo prices come from user reports, so treat small gaps between cities with caution.")
