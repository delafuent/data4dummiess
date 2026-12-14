"""Build data/sellers_seed.csv: Kaffeemacher roaster list (deduplicated) + sellers found in guides,
marketplaces and web searches. seller_id = row order (stable: only append new sellers at the end)."""
import csv, re
from urllib.parse import urlparse
import pandas as pd
from common import DATA

CANTON = {"Aargau": "AG", "Appenzell": "AR", "Basel-Stadt": "BS", "Baselland": "BL", "Bern": "BE", "Fribourg": "FR",
          "Genf": "GE", "Glarus": "GL", "Graubünden": "GR", "Jura": "JU", "Luzern": "LU", "Neuenburg": "NE",
          "Nidwalden": "NW", "Obwalden": "OW", "Schaffhausen": "SH", "Schwyz": "SZ", "Solothurn": "SO",
          "St. Gallen": "SG", "Tessin": "TI", "Thurgau": "TG", "Uri": "UR", "Waadt": "VD", "Wallis": "VS",
          "Zug": "ZG", "Zürich": "ZH", "Flurlingen": "ZH"}

# Known non-specialty / industrial / B2B-only roasters in the directory: kept for traceability, not scraped.
EXCLUDE = {"delica.com": "Migros industrial roaster (supermarket brand)",
           "ucc-coffee.ch": "industrial B2B roaster",
           "kolanda-regina.ch": "B2B gastronomy roaster", }
UNCERTAIN = {"chiccodoro.com", "lasemeuse.ch", "blasercafe.ch", "cafe-badilatti.ch", "turmkaffee.ch",
             "hr-kaffee.ch", "berger-kaffee.ch", "bertschi-cafe.ch", "sirocco.ch", "cafiosa.ch", "admir-cafes.ch",
             "cafefaro.ch", "cafemoccador.ch", "esperanza.ch", "amici.ch", "baumgartnerkaffee.ch", "cretti.ch",
             "graf-kaffee.ch", "cafe-bernina.ch", "hochstrasser.ch", "rast.ch", "carlito.ch", "caffeferrini.ch",
             "schwarzenbach.ch", "dueleoni.ch", "hemmi.ch", "ricklis.ch", "linthof-kaffee.ch", "kaffeecasablanca.ch",
             "caffe-barone.ch", "buser-kaffee.ch", "lacolumbiana.ch", "moccaraba.ch", "munzurcaferoesterei.ch"}

rows = []
km = pd.read_csv(DATA / "candidates_raw.csv", dtype=str).fillna("")
km = km[km.source.str.contains("schweizer_roestereien")]
for _, r in km.iterrows():
    if not r["name"]:
        continue
    host = urlparse(r.url).netloc.replace("www.", "").lower()
    rows.append(dict(name=r["name"].strip(" ,"), type="tostador", city=r.city.strip(" ."),
                     canton=CANTON.get(r.canton_hint, ""), url=r.url or "NA", roasts_own="yes",
                     found_via="kaffeemacher.ch 'Alle Schweizer Kaffeeröstereien' list", host=host))

# (name, type, city, canton, url or NA, roasts_own, found_via)
EXTRA = [
    ("MAME Coffee", "cafetería-tostador", "Zürich", "ZH", "https://mame.coffee", "yes", "coffeefoundation.ch / trackoffee / barist.app guides"),
    ("miró manufactura de café", "cafetería-tostador", "Zürich", "ZH", "https://mirocoffee.co", "yes", "thewaytocoffee.com guide; zurichguru.com"),
    ("ViCAFE", "cafetería-tostador", "Zürich", "ZH", "https://vicafe.ch", "yes", "coffeefoundation.ch guide; zurichguru.com"),
    ("Stoll Kaffee", "tostador", "Zürich", "ZH", "https://stoll-kaffee.ch", "yes", "stilpunkte.de; thewaytocoffee.com; nume.ch"),
    ("Henauer Kaffee", "tostador", "Zürich", "ZH", "https://henauer.ch", "yes", "thewaytocoffee.com; zurichguru.com"),
    ("H. Schwarzenbach Kolonialwaren", "tienda", "Zürich", "ZH", "https://www.schwarzenbach.ch", "yes", "stilpunkte.de; zurichguru.com"),
    ("Café Noir", "tostador", "Zürich", "ZH", "https://www.cafe-noir.ch", "yes", "stilpunkte.de; zurichguru.com"),
    ("Desta's Coffee", "tostador", "Opfikon", "ZH", "https://destascoffee.ch", "yes", "stilpunkte.de"),
    ("Caffè Due Leoni", "tostador", "Adliswil", "ZH", "http://www.dueleoni.ch", "yes", "stilpunkte.de"),
    ("Hosoe Caffè", "tostador", "Zürich", "ZH", "http://hosoecaffe.ch", "yes", "stilpunkte.de"),
    ("Rose Coffee Roasters", "tostador", "Glattbrugg", "ZH", "https://rose-coffee.com", "yes", "trackoffee; thewaytocoffee.com roaster page"),
    ("Coffee Architects", "tostador", "Zürich", "ZH", "https://www.coffee-architects.com", "yes", "Swiss Roasting Championship results; thewaytocoffee.com"),
    ("Birchbach Coffee", "tostador", "Zürich", "ZH", "https://www.birchbach.coffee", "yes", "thewaytocoffee.com guide"),
    ("Dritta", "tostador", "Zürich", "ZH", "https://dritta.ch", "yes", "zurichguru.com"),
    ("Kaffeepur", "tostador", "Zürich", "ZH", "https://kaffeepur.ch", "yes", "zurichguru.com"),
    ("Bean Bank", "tienda", "Zürich", "ZH", "https://beanbank.ch", "unknown", "zurichguru.com"),
    ("Coffee Addict", "tienda", "Zürich", "ZH", "https://coffee-addict.ch", "unknown", "zurichguru.com"),
    ("Nappi Kaffi", "tostador", "NA", "ZH", "NA", "yes", "roestpost.ch marketplace (no own site found)"),
    ("BONDADE Coffee", "tostador", "Zürich", "ZH", "NA", "yes", "roestpost.ch marketplace (no own site found)"),
    ("PINKY Coffee", "tostador", "Herrliberg", "ZH", "NA", "yes", "roestpost.ch marketplace (no own site found)"),
    ("Four Hundred (MG)", "tostador", "Hitzkirch", "LU", "https://fourhundredcoffee.com", "yes", "trackoffee; thewaytocoffee.com roaster page"),
    ("El Imposible Roasters", "tostador", "Horw", "LU", "https://www.roasters.ch", "yes", "thewaytocoffee.com guide"),
    ("Der Kaffee-Sommelier (Willy Zemp)", "tostador", "Doppleschwand", "LU", "http://www.willyzemp.ch", "yes", "stilpunkte.de; roestpost.ch"),
    ("Rast Kaffee", "tostador", "Ebikon", "LU", "https://www.rast.ch", "yes", "web search (Luzern roasters)"),
    ("Hochstrasser Kaffeerösterei", "tostador", "Luzern", "LU", "https://www.hochstrasser.ch", "yes", "luzern.com POI search"),
    ("Utopia Coffee", "tostador", "Gland", "VD", "https://utopiacoffee.ch", "yes", "barist.app guide; letemps.ch"),
    ("The Goodlife Coffee Company", "cafetería-tostador", "Lausanne", "VD", "https://thegoodlifecoffee.com", "yes", "coffeefoundation.ch / trackoffee guides"),
    ("Vaga Bon Café", "cafetería-tostador", "Lausanne", "VD", "https://www.vagaboncafe.ch", "yes", "bauernbetrieb.de guide; thewaytocoffee.com"),
    ("CaféOli", "tostador", "Villette (Lavaux)", "VD", "https://cafeoli.ch", "yes", "web search FR 'torréfaction café de spécialité Suisse'"),
    ("Zahno Cafés de Spécialité", "tostador", "Lausanne", "VD", "NA", "yes", "letemps.ch article (no website found)"),
    ("Kooka Coffee", "tostador", "Denges", "VD", "NA", "yes", "bauernbetrieb.de guide (no website found)"),
    ("Chronic.", "tostador", "Chêne-Bourg", "GE", "https://chronic.ch", "yes", "bauernbetrieb.de; nume.ch guides"),
    ("Boréal Coffee", "cafetería-tostador", "Carouge", "GE", "https://borealcoffee.ch", "yes", "coffeefoundation.ch guide; immobilier.ch"),
    ("TORPEDO Coffee", "tostador", "La Verrerie", "FR", "https://www.torpedocoffee.org", "yes", "web search FR"),
    ("MUYU Coffee Roasters", "cafetería-tostador", "Locarno", "TI", "https://muyu.coffee", "yes", "barist.app; trackoffee; tio.ch"),
    ("Caffè Suiso", "tostador", "Curio", "TI", "https://www.caffesuiso.ch", "yes", "web search IT 'torrefazione caffè specialty Svizzera'"),
    ("Torrefazione Caffè Ferrini", "tostador", "Cadro", "TI", "https://caffeferrini.ch", "yes", "web search IT"),
    ("Caffè Carlito", "tostador", "Losone", "TI", "https://www.carlito.ch", "yes", "ascona-locarno.com; nume.ch"),
    ("Black & Blaze", "tostador", "Fürstenau", "GR", "https://blackandblaze.com", "yes", "galaxus.ch article; thewaytocoffee.com"),
    ("Quintacoira Kaffeerösterei", "tostador", "NA", "GR", "NA", "yes", "roestpost.ch marketplace (no own site found)"),
    ("PATAP Kaffee", "tostador", "Riehen", "BS", "https://patap.ch", "yes", "roestpost.ch; thewaytocoffee.com"),
    ("somos café", "tostador", "Basel", "BS", "NA", "yes", "roestpost.ch marketplace (no own site found)"),
    ("bullet&beans | kaffeerösterei riehen", "tostador", "Riehen", "BS", "NA", "yes", "roestpost.ch marketplace (no own site found)"),
    ("Roasticious", "tostador", "NA", "NA", "https://roasticious.com", "yes", "barist.app guide"),
    ("Berghaus & Rösterei Schwefelberg", "tostador", "Schwefelbergbad", "BE", "NA", "yes", "roestpost.ch marketplace (no own site found)"),
    ("Code Brew Beans", "tostador", "NA", "NA", "NA", "yes", "roestpost.ch marketplace (no own site found)"),
    ("Kupferbohne", "tostador", "NA", "NA", "NA", "yes", "roestpost.ch marketplace (no own site found)"),
    ("ISULE Coffee", "tostador", "NA", "NA", "NA", "yes", "roestpost.ch marketplace (no own site found)"),
    ("LE PEDALEUR", "tostador", "NA", "NA", "NA", "yes", "roestpost.ch marketplace (no own site found)"),
    ("Torracafé", "tostador", "NA", "NA", "NA", "yes", "roestpost.ch marketplace (no own site found)"),
    ("Glarner Kaffeebar & Rösterei", "cafetería-tostador", "NA", "GL", "NA", "yes", "roestpost.ch marketplace (no own site found)"),
    ("Café Tacuba", "tostador", "NA", "NA", "NA", "yes", "roestpost.ch marketplace (no own site found)"),
    ("Caffè Uno Espressobars & Rösterei", "cafetería-tostador", "NA", "NA", "NA", "yes", "roestpost.ch marketplace (no own site found)"),
    ("Suave Kaffee", "tostador", "NA", "NA", "NA", "yes", "roestpost.ch marketplace (no own site found)"),
    ("Röstpost", "tienda", "NA", "NA", "https://roestpost.ch", "no", "web search; marketplace of Swiss micro-roasters"),
    ("Stadtrösterei", "tostador", "NA", "NA", "https://stadtroesterei.ch", "yes", "web search DE 'Spezialitätenkaffee Rösterei Schweiz'"),
    ("Masaba Coffee", "tostador", "Savosa", "TI", "NA", "yes", "kaffeemacher list via web search (no website found)"),
    ("Caffè Créor", "tostador", "Lugano-Barbengo", "TI", "NA", "yes", "tio.ch (no website found)"),
    ("Ex Machina", "cafetería-tostador", "Nyon", "VD", "NA", "yes", "web search FR (no website found)"),
    ("Horace Café", "cafetería-tostador", "Genève", "GE", "https://horacecafe.ch", "yes", "letemps.ch; geneve.com"),
]
have = {r["host"] for r in rows if r["host"]}
for n, t, c, k, u, ro, src in EXTRA:
    h = urlparse(u).netloc.replace("www.", "").lower() if u != "NA" else ""
    if h and h in have:
        continue
    rows.append(dict(name=n, type=t, city=c, canton=k, url=u, roasts_own=ro, found_via=src, host=h))
    if h:
        have.add(h)

# dedupe by host keeping first (Kaffeemacher list has a few duplicated hosts)
seen, out = set(), []
for r in rows:
    key = r["host"] or r["name"].lower()
    if key in seen:
        continue
    seen.add(key)
    flag = "yes"
    if r["host"] in EXCLUDE:
        flag = "no"
    elif r["host"] in UNCERTAIN:
        flag = "uncertain"
    r["specialty_flag"] = flag
    r["exclusion_reason"] = EXCLUDE.get(r["host"], "")
    out.append(r)

for i, r in enumerate(out, 1):
    r["seller_id"] = i
cols = ["seller_id", "name", "type", "city", "canton", "url", "roasts_own", "specialty_flag", "exclusion_reason", "found_via"]
with open(DATA / "sellers_seed.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
    w.writeheader(); w.writerows(out)
print(len(out), "sellers;", sum(1 for r in out if r["url"] != "NA"), "with URL")
