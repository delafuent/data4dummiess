"""Phase 1 helper: download directory/guide pages used to build the seller inventory.
Saves HTML in raw/sources/ and a list of outbound links per source in raw/sources/links_<name>.json."""
import json, sys
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from common import get, RAW, slug

SOURCES = [
    "https://kaffeemacher.ch/fr/pages/torrefacteurs-suisses",
    "https://kaffeemacher.ch/pages/schweizer-roestereien",
    "https://europeancoffeetrip.com/switzerland/",
    "https://roestpost.ch/en",
    "https://trackoffee.com/roaster/country/Switzerland",
    "https://www.thewaytocoffee.com/the-best-specialty-coffee-roasters-in-switzerland/",
    "https://www.nume.ch/specialty-coffee-in-der-schweiz/",
    "https://www.coffeefoundation.ch/community%E2%80%91stories/best-coffee-beans-switzerland/",
    "https://barist.app/my-top-10-specialty-roasters-in-switzerland/",
    "https://zurichguru.com/places/best-specialty-coffee-in-zurich/",
    "https://bauernbetrieb.de/schweizer-kaffeeroester-vergleich-die-10-besten-specialty-coffee-roestereien/",
    "https://www.stilpunkte.de/zuerich/toplists/besten-roestereien-manufakturen-zuerich/",
] + sys.argv[1:]

d = RAW / "sources"
d.mkdir(parents=True, exist_ok=True)
for url in SOURCES:
    r, err = get(url)
    name = slug(urlparse(url).netloc + urlparse(url).path)
    if r is None or r.status_code != 200:
        print(url, "->", err or r.status_code)
        continue
    (d / f"{name}.html").write_text(r.text, encoding="utf-8")
    soup = BeautifulSoup(r.text, "lxml")
    links = []
    for a in soup.find_all("a", href=True):
        h = urljoin(url, a["href"])
        links.append({"text": a.get_text(" ", strip=True)[:120], "href": h})
    (d / f"links_{name}.json").write_text(json.dumps(links, ensure_ascii=False, indent=1), encoding="utf-8")
    print(url, "-> ok", len(links), "links")
