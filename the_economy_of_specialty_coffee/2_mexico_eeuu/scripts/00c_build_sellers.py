"""Build data/sellers_seed_mx.txt and data/sellers_seed_us.txt (CSV format, header row).
seller_id = M001.../U001... STABLE: existing ids are never reordered; new sellers are only appended at the end.
Sources: lotandorigin.com /api/roasters (US), coffee.artfood.tv/mx (MX brands with official channel),
queromaiscafe.com.br/mx (MX stores monitored), almanegra.cafe, and a researcher candidate list (to be verified
by 01_detect_platforms.py: a candidate whose site does not answer or sells no roasted coffee is kept in the
seed with its failure in scraping_log.csv, never silently dropped)."""
import json, csv
from urllib.parse import urlparse
import pandas as pd
from common import DATA, RAW

COLS = ["seller_id", "name", "type", "city", "canton", "url", "roasts_own", "specialty_flag", "exclusion_reason",
        "found_via", "market_country"]
SRC = RAW / "_sources"

def host(u):
    return urlparse(u if "://" in u else "https://" + u).netloc.lower().replace("www.", "")

# ------------------------------------------------------------------------------------------- United States
us = []
lo = json.loads((SRC / "lotandorigin_api_roasters.json").read_text(encoding="utf-8"))
for r in lo:
    loc = r.get("location") or {}
    if loc.get("country") != "US":
        continue
    us.append(dict(name=r["name"], type="tostador", city=loc.get("city", "NA"), canton=loc.get("region_code", "NA"),
                   url=r["url"], roasts_own="yes", specialty_flag="yes", exclusion_reason="",
                   found_via="lotandorigin.com/api/roasters (roaster directory)"))
# brief candidate list + researcher knowledge (city/state given only when known; NA otherwise)
US_EXTRA = [
    ("Coava Coffee Roasters", "Portland", "OR", "https://coavacoffee.com"),
    ("Blue Bottle Coffee", "Oakland", "CA", "https://bluebottlecoffee.com"),
    ("Ritual Coffee Roasters", "San Francisco", "CA", "https://ritualcoffee.com"),
    ("Madcap Coffee", "Grand Rapids", "MI", "https://madcapcoffee.com"),
    ("Olympia Coffee Roasting", "Olympia", "WA", "https://olympiacoffee.com"),
    ("Parlor Coffee", "Brooklyn", "NY", "https://parlorcoffee.com"),
    ("Saint Frank Coffee", "San Francisco", "CA", "https://saintfrankcoffee.com"),
    ("Corvus Coffee Roasters", "Denver", "CO", "https://corvuscoffee.com"),
    ("Camber Coffee", "Bellingham", "WA", "https://cambercoffee.com"),
    ("Messenger Coffee", "Kansas City", "MO", "https://messengercoffee.co"),
    ("Tinker Coffee", "Indianapolis", "IN", "https://tinkercoffee.com"),
    ("Vibrant Coffee Roasters", "NA", "NA", "https://vibrantcoffeeroasters.com"),
    ("Dayglow Coffee", "Chicago", "IL", "https://dayglow.coffee"),
    ("Ceremony Coffee Roasters", "Annapolis", "MD", "https://ceremonycoffee.com"),
    ("Augie's Coffee", "Redlands", "CA", "https://augiescoffee.com"),
    ("Joe Coffee Company", "New York", "NY", "https://joecoffeecompany.com"),
    ("Water Avenue Coffee", "Portland", "OR", "https://wateravenuecoffee.com"),
    ("Elm Coffee Roasters", "Seattle", "WA", "https://elmcoffeeroasters.com"),
    ("Herkimer Coffee", "Seattle", "WA", "https://herkimercoffee.com"),
    ("Kickapoo Coffee", "Viroqua", "WI", "https://kickapoocoffee.com"),
    ("Novo Coffee", "Denver", "CO", "https://novocoffee.com"),
    ("Panther Coffee", "Miami", "FL", "https://panthercoffee.com"),
    ("Steady State Roasting", "Carlsbad", "CA", "https://steadystateroasting.com"),
    ("Mostra Coffee", "San Diego", "CA", "https://mostracoffee.com"),
    ("Archetype Coffee", "Omaha", "NE", "https://archetypecoffee.com"),
    ("Rose Coffee", "NA", "NA", "https://rosecoffee.co"),
]
for n, c, st, u in US_EXTRA:
    us.append(dict(name=n, type="tostador", city=c, canton=st, url=u, roasts_own="yes", specialty_flag="yes",
                   exclusion_reason="", found_via="candidate list (project brief / researcher), verified by 01_detect"))

# ------------------------------------------------------------------------------------------- Mexico
# (name, type, city, state, url, specialty_flag, exclusion_reason, found_via)
AF = "coffee.artfood.tv/mx (47 marcas con canal oficial)"
QM = "queromaiscafe.com.br/mx (tiendas monitoreadas)"
CL = "candidate list (project brief / researcher; press guides Time Out / Chilango / Food&Pleasure)"
MX = [
    ("Almanegra Café", "tostador", "Ciudad de México", "CDMX", "https://almanegra.cafe", "yes", "", AF + "; " + QM),
    ("Buna Café Rico", "tostador", "Ciudad de México", "CDMX", "https://buna.mx", "yes", "", AF),
    ("Cucurucho Café", "tostador", "Ciudad de México", "CDMX", "https://cucuruchocafe.com", "yes", "", AF),
    ("Dharma Café", "tostador", "Ciudad de México", "CDMX", "https://dharmacafe.com.mx", "yes", "", AF),
    ("Blend Station", "cafetería-tostador", "Ciudad de México", "CDMX", "https://blendstation.com.mx", "yes", "", AF),
    ("Café Negro Coyoacán", "cafetería-tostador", "Ciudad de México", "CDMX", "https://cafenegrocoyoacan.com", "yes", "", QM),
    ("Exploradores de Café", "tostador", "NA", "NA", "https://exploradores.cafe", "yes", "", QM),
    ("Gramo Café", "tostador", "NA", "NA", "https://gramocafe.com", "yes", "", QM),
    ("Café Tal", "cafetería-tostador", "Guanajuato", "GTO", "https://www.cafe-tal.com.mx", "yes", "", AF),
    ("Café Brújula", "tostador", "Oaxaca", "OAX", "https://cafebrujula.com", "yes", "", AF),
    ("Cafeología", "tostador", "NA", "NA", "https://tienda.cafeologia.cafe", "yes", "", AF),
    ("Volador Café", "tostador", "NA", "NA", "https://volador.mx", "yes", "", AF),
    ("Porte Alto", "finca-tostador", "NA", "VER", "https://portealto.com", "yes", "", AF),
    ("Finca Hamburgo", "finca-tostador", "Tapachula", "CHIS", "https://fincahamburgo.com", "yes", "", AF),
    ("Finca Nuevo México", "finca-tostador", "NA", "CHIS", "https://fincanuevomexico.com", "yes", "", AF),
    ("Capeltic", "cooperativa-tostador", "NA", "CHIS", "https://cafecapeltic.agrojusto.com", "yes", "", AF),
    ("Café Chazaro", "tostador", "NA", "VER", "https://cafechazaro.com", "yes", "", AF),
    ("Café Gila", "tostador", "NA", "NA", "https://cafegila.com", "yes", "", AF),
    ("Café Tacaná", "tostador", "NA", "CHIS", "https://cafetacana.mx", "yes", "", AF),
    ("Café Wadi", "tostador", "NA", "NA", "https://cafewadi.mx", "yes", "", AF),
    ("Pólvora Café", "tostador", "NA", "NA", "https://www.polvoracafe.com", "yes", "", AF),
    ("Tetecoloh", "tostador", "NA", "NA", "https://www.tetecoloh.com", "yes", "", AF),
    ("Cardommo", "tostador", "NA", "NA", "https://www.cardommo.com", "yes", "", AF),
    ("Café de Chiapas", "tostador", "NA", "CHIS", "https://cafedechiapas.mx", "yes", "", AF),
    ("Café Aromas del Paraíso", "tostador", "NA", "NA", "https://cafearomasdelparaiso.com.mx", "yes", "", AF),
    ("Café Flor de mi Corazón", "tostador", "NA", "NA", "https://cafeflordemicorazon.com.mx", "yes", "", AF),
    ("Café Solo Dios", "tostador", "NA", "NA", "https://cafesolodios.com.mx", "yes", "", AF),
    ("Café Don Justo", "tostador", "NA", "VER", "https://cafedonjusto.com.mx", "yes", "", AF),
    ("Aroma HG", "tostador", "NA", "NA", "https://www.aromahg.com", "yes", "", AF),
    ("Café Cumbre", "tostador", "NA", "NA", "https://www.cafecumbre.com", "yes", "", AF),
    ("Café Andrade", "tostador", "NA", "VER", "https://cafeandrade.com", "partial", "", AF),
    ("Cafés Basa de Córdoba", "tostador", "Córdoba", "VER", "https://www.cafecordoba.com.mx", "partial", "", AF + "; " + QM),
    ("Café La Flor de Córdoba", "tostador", "Córdoba", "VER", "https://www.cafelaflordecordoba.com", "partial", "", AF),
    ("Gran Café de la Parroquia", "cadena-tostador", "Veracruz", "VER", "https://grancafedelaparroquia.com", "partial", "", QM),
    ("La Parroquia de Veracruz", "cadena-tostador", "Veracruz", "VER", "https://laparroquiadeveracruz.com", "partial", "", AF),
    ("Cafiver", "tostador", "NA", "VER", "https://tienda.cafiver.com", "partial", "", AF),
    ("La Selva Café", "cadena-tostador", "NA", "NA", "https://laselvacafe.com", "partial", "", AF),
    ("Café Boato", "tostador", "NA", "NA", "https://www.cafeboato.com", "partial", "", AF),
    ("Café Blasón", "tostador", "NA", "NA", "https://www.cafeblason.com", "no", "commercial / supermarket brand", AF),
    ("Café San Felipe", "tostador", "NA", "NA", "https://www.cafesanfelipe.com", "no", "commercial / foodservice brand", AF),
    ("Café Combate", "tostador", "NA", "NA", "https://www.cafecombate.com", "no", "commercial / supermarket brand", AF),
    ("Caffenio", "cadena-tostador", "Hermosillo", "SON", "https://tienda.caffenio.com", "no", "commercial chain (not specialty)", AF),
    ("Café Punta del Cielo", "cadena-tostador", "NA", "NA", "https://puntadelcielo.com.mx", "no", "commercial chain (not specialty)", AF),
    ("Café Bola de Oro", "tostador", "Coatepec", "VER", "https://boladeoro.com.mx", "partial", "", AF),
    ("Café El Grande", "tostador", "NA", "NA", "https://cafeelgrande.com", "no", "commercial brand", AF),
    ("Café Marino", "tostador", "NA", "NA", "https://www.cafemarino.com.mx", "no", "commercial brand", AF),
    ("Café Royal", "tostador", "NA", "NA", "https://www.caferoyal.mx", "no", "commercial brand", AF),
    ("Café Capuchino Tampico", "cafetería", "Tampico", "TAMPS", "https://www.cafecapuchinotampico.com.mx", "no", "commercial brand", AF),
    ("Sabormex", "industrial", "NA", "NA", "https://www.sabormex.com.mx", "no", "industrial food company (not specialty)", AF),
    # candidates not in the directories (verified by 01_detect; wrong guesses end as failed with reason)
    ("Huupa Coffee", "tostador", "NA", "NA", "https://huupa.coffee", "yes", "", "web search (Finca Chelín retailer)"),
    ("Camino a Comala", "cafetería-tostador", "Ciudad de México", "CDMX", "https://caminoacomala.com", "yes", "", CL),
    ("Café Curado", "tostador", "Ciudad de México", "CDMX", "https://cafecurado.com", "yes", "", CL),
    ("Chiquitito Café", "cafetería-tostador", "Ciudad de México", "CDMX", "https://chiquititocafe.com", "yes", "", CL),
    ("Quentin Café", "cafetería", "Ciudad de México", "CDMX", "https://quentin.mx", "yes", "", CL),
    ("Café Avellaneda", "cafetería-tostador", "Ciudad de México", "CDMX", "https://cafeavellaneda.com", "yes", "", CL),
    ("Tierra Garat", "cadena-tostador", "Ciudad de México", "CDMX", "https://tierragarat.com", "partial", "chain", CL),
    ("Ensueño Mixteco", "tostador", "NA", "OAX", "https://ensuenomixteco.com", "yes", "", CL),
    ("Cafe Estelar", "tostador", "Ciudad de México", "CDMX", "https://cafeestelar.com", "yes", "", "dailycoffeenews.com (Quentin's suppliers)"),
    ("Mandrake Café", "cafetería-tostador", "Ciudad de México", "CDMX", "https://mandrakecafe.com", "yes", "", CL),
    # second discovery round (web searches for Mexican roasters with online shops, 2026-12-13)
    ("Jaguar Coffee", "tostador", "NA", "NA", "https://www.jaguarcoffee.com.mx", "yes", "", "web search (MX specialty roasters online)"),
    ("Momoto Café", "tostador", "Mérida", "YUC", "https://www.momotocafe.com", "yes", "", "web search (MX specialty roasters online)"),
    ("Terra Mano", "tostador", "Querétaro", "QRO", "https://terra-mano.com", "yes", "", "web search (MX specialty roasters online)"),
    ("Café Balam", "cafetería-tostador", "Aguascalientes", "AGS", "https://cafebalam.com", "yes", "", "web search (MX specialty roasters online)"),
    ("Ámbar Café Especial", "tostador", "NA", "NA", "https://ambarcafeespecial.com", "yes", "", "web search (MX specialty roasters online)"),
    ("Don Rogelio Café", "tostador", "Guadalajara", "JAL", "https://donrogeliocafe.com", "yes", "", "web search (MX specialty roasters online)"),
    ("Trino Coffee Roasters", "tostador", "NA", "NA", "https://www.trinocoffeeroasters.com", "yes", "", "web search (MX specialty roasters online)"),
    ("Rutas de Café", "tostador", "NA", "NA", "https://www.rutasdecafe.mx", "yes", "", "web search (MX specialty roasters online)"),
    ("Manifesto", "tostador", "Mérida", "YUC", "https://manifesto.mx", "yes", "", "web search (MX specialty roasters online)"),
]

def build(rows, prefix, path, country):
    old = pd.read_csv(path, dtype=str).fillna("") if path.exists() else pd.DataFrame(columns=COLS)
    have = {host(u) for u in old.url}
    n = len(old)
    new = []
    for r in rows:
        if host(r["url"]) in have:
            continue
        have.add(host(r["url"]))
        n += 1
        new.append(dict(seller_id=f"{prefix}{n:03d}", market_country=country, **r))
    df = pd.concat([old, pd.DataFrame(new, columns=COLS)], ignore_index=True)[COLS]
    df.to_csv(path, index=False, encoding="utf-8")
    print(path.name, len(df), "sellers (", len(new), "new )")

build(us, "U", DATA / "sellers_seed_us.txt", "US")
build([dict(name=a, type=b, city=c, canton=d, url=e, roasts_own="yes", specialty_flag=f, exclusion_reason=g, found_via=h)
       for a, b, c, d, e, f, g, h in MX], "M", DATA / "sellers_seed_mx.txt", "MX")
