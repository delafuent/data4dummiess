"""Phase 3 (MX/US): turn raw/<seller_id>/ files into output/coffees_extract.csv (one row per product x sale format,
the 84 Swiss columns + market-country helper columns), output/excluded_products.csv and output/extract_counts.csv.
Same rules as the Swiss extractor, extended for Spanish and US English (oz / lb, msnm / masl / ft, MXN / USD).
Local prices are kept in price_original/currency_original; *_chf columns are conversions with ECB reference rates
(data/fx_rates.csv, cross via EUR, rate of the scraping date or the last ECB business day before it)."""
import json, re, html as htmlmod, datetime
from pathlib import Path
import pandas as pd
from bs4 import BeautifulSoup
from common import RAW, OUT, DATA
from vocab import (COUNTRY_RE, VARIETY_RE, PROCESS_RE, NOTES, NOTE_KEYS, ROAST_RE, EXCLUDE_RE, COFFEE_SIGNAL, HARD_EXCLUDE,
                   HONEY_FREE_RE, CONTINENT_RE, NONCOFFEE_CATEGORY, CATEGORY_COFFEE_WORD)

sellers = pd.read_csv(OUT / "sellers_detect.csv", dtype=str).fillna("NA")
SELL = {r.seller_id: r for r in sellers.itertuples()}
LOCAL_CUR = {"MX": "MXN", "US": "USD", "CH": "CHF"}
# Seller-level currency corrections (documented in codebook_mx_us.md): the WooCommerce Store API of M027 reports
# currency_code USD, but the shop is Mexican, displays prices as "$" without "USD" and its price level (296 per kg)
# is the MXN level of comparable Mexican roasters (USD would mean ~290 USD/kg for supermarket-grade coffee).
CURRENCY_OVERRIDE = {"M027": "MXN"}

FX = pd.read_csv(DATA / "fx_rates.csv", dtype={"date": str}).sort_values("date")


def fx(cur, date):
    """(CHF per 1 unit of cur, USD per 1 unit of cur, ECB date used). Last ECB business day <= date."""
    if cur not in ("CHF", "USD", "MXN", "EUR"):
        return None, None, None
    sub = FX[FX.date <= date]
    row = sub.iloc[-1] if len(sub) else FX.iloc[0]
    per_eur = {"EUR": 1.0, "CHF": row.CHF, "USD": row.USD, "MXN": row.MXN}
    return per_eur["CHF"] / per_eur[cur], per_eur["USD"] / per_eur[cur], row.date


def num_price(x):
    """Price strings: '1,250.00' (MX/US thousands comma), '1.250,00', '25.00', '25,50'."""
    if x is None:
        return None
    t = str(x).strip().replace("'", "").replace(" ", "")
    if "," in t and "." in t:
        t = t.replace(",", "") if t.rfind(".") > t.rfind(",") else t.replace(".", "").replace(",", ".")
    elif "," in t:
        t = t.replace(",", "") if re.search(r",\d{3}$", t) else t.replace(",", ".")
    try:
        return float(t)
    except Exception:
        return None

# ----------------------------------------------------------------------------------------- text helpers
def unmojibake(t):
    """Shop data stored with a MacRoman/UTF-8 mix-up ("Caf√©" for "Café", seen at buna.mx): repair, else unchanged."""
    if not t or "√" not in t:
        return t
    try:
        return t.encode("mac_roman").decode("utf-8")
    except Exception:
        return t

def html_to_text(h):
    if not h:
        return ""
    s = BeautifulSoup(h, "lxml")
    for t in s(["script", "style", "noscript", "svg", "iframe"]):
        t.decompose()
    for tr in s.find_all("tr"):
        cells = [c.get_text(" ", strip=True) for c in tr.find_all(["th", "td"])]
        if len(cells) == 2:
            tr.replace_with(s.new_string(f"\n{cells[0]}: {cells[1]}\n"))
    for dt in s.find_all("dt"):
        dd = dt.find_next_sibling("dd")
        if dd:
            dt.replace_with(s.new_string(f"\n{dt.get_text(' ', strip=True)}: "))
    for br in s.find_all("br"):
        br.replace_with("\n")
    txt = s.get_text("\n")
    txt = htmlmod.unescape(txt).replace("\xa0", " ")
    lines = [re.sub(r"[ \t]+", " ", l).strip() for l in txt.split("\n")]
    out = []
    for l in lines:
        if l and (not out or out[-1] != l):
            out.append(l)
    return "\n".join(out)


def main_text(page_html):
    """Product-page text without header/nav/footer."""
    s = BeautifulSoup(page_html, "lxml")
    for t in s(["script", "style", "noscript", "svg", "header", "footer", "nav", "form", "iframe"]):
        t.decompose()
    for sel in ["[class*=cookie]", "[id*=cookie]", "[class*=newsletter]", "[class*=related]", "[class*=recommend]",
                "[class*=upsell]", "[class*=cart-drawer]", "[class*=menu]"]:
        for t in s.select(sel):
            t.decompose()
    m = s.find("main") or s.find(attrs={"class": re.compile(r"product", re.I)}) or s.body or s
    return html_to_text(str(m))


KEYS = {
    "origin": r"origen|procedencia|pa[ií]s\s?de\s?origen|country\s?of\s?origin|herkunft|herkunftsland|ursprung|ursprungsland|land|origin|country|origine|provenance|pays|paese|provenienza|pa[ií]s",
    "region": r"region|région|regione|anbaugebiet|anbauregion|area|zone|provinz|province|departement|département|state|estado|municipio|comunidad|localidad|subregi[oó]n|location|zona",
    "farm": r"rancho|predio|farm\s?name|finca\s?/\s?productor|farm|finca|fazenda|hacienda|plantage|plantation|estate|ferme|washing\s?station|waschstation|station\s?de\s?lavage|"
            r"stazione\s?di\s?lavaggio|mill|beneficio|aufbereitungsstation|station|domaine|tenuta",
    "producer": r"produzent(?:in|en)?|producer|producers|producteur|productrice|produttore|farmer|kaffeebauer|bauer|grower|"
                r"farmer\s?name|productor(?:a|es)?|caficultor(?:a|es)?|producido\s?por|propriétaire|owner|produced\s?by|grown\s?by",
    "cooperative": r"kooperative|cooperative|coopérative|cooperativa|co-?op|genossenschaft",
    "variety": r"varietät(?:en)?|sorte(?:n)?|kaffeesorte|variet(?:y|ies|al|als)|variété(?:s)?|varietà|cultivar|botanische\s?sorte|bohnensorte|varietes|variedad(?:es)?|varietal(?:es)?|cultivars?",
    "process": r"aufbereitung|aufbereitungsart|verarbeitung|process(?:ing)?|procédé|traitement|processo|lavorazione|méthode|"
               r"processus|procesado|proceso|m[eé]todo\s?de\s?proceso|beneficiado|process\s?method",
    "altitude": r"(?:anbau)?höhe\s?\(?m\.?\s?ü\.?\s?m\.?\)?|(?:altitude|elevation)\s?\((?:m|masl|m\.?a\.?s\.?l\.?)\)|höhe|anbauhöhe|höhenlage|altitude|altitudine|elevation|meereshöhe|anbau\s?höhe|altura|altitud|elevaci[oó]n|msnm|masl|growing\s?altitude",
    "harvest": r"ernte|erntejahr|erntezeit|harvest|crop|récolte|raccolto|cosecha|a[ñn]o\s?de\s?cosecha|harvest\s?(?:year|season|date)",
    "notes": r"noten|geschmack|geschmacksnoten|geschmacksprofil|aromen|aroma|tasting\s?notes?|notes?|flavou?r\s?notes?|flavou?rs?|cup\s?profile|"
             r"notes\s?de\s?dégustation|notes\s?aromatiques|note\s?aromatiche|note|profil|profilo|degustation|dégustation|"
             r"in\s?der\s?tasse|tasting|cupping\s?notes|saveurs?|gusto|sapore|sensorik|taste|gaumen|aromanoten|aromen\s?noten|"
             r"notas(?:\s?de\s?(?:cata|taza|sabor))?|notas\s?en\s?taza|perfil(?:\s?de\s?taza|\s?sensorial|\s?de\s?sabor)?|sabor(?:es)?|"
             r"en\s?taza|taza|cup\s?notes|we\s?taste|tastes\s?like|flavor\s?profile|descriptores",
    "roast": r"röstgrad|röstung|röstprofil|roast(?:ing)?(?:\s?level|\s?profile|\s?degree)?|torréfaction|degré\s?de\s?torréfaction|"
             r"tostatura|grado\s?di\s?tostatura|röststufe|degree\s?of\s?roast|tueste|nivel\s?de\s?tueste|grado\s?de\s?tueste|tostado|tosti[oó]n|roast\s?level",
    "use": r"zubereitung|empfohlene\s?zubereitung|zubereitungsart|brew(?:ing)?(?:\s?method)?|recommended\s?(?:for|brew)|ideal\s?für|"
           r"préparation|preparazione|geeignet\s?für|use|empfehlung|méthode\s?d'extraction|extraction|eignung|"
           r"ideale\s?zubereitung(?:\s?(?:&|und)\s?geeignet\s?für)?|suitable\s?for|idéal\s?pour|ideale\s?per|perfect\s?for|"
           r"geröstet\s?(?:für|als)|roasted\s?(?:for|as)|torréfié\s?pour|genussempfehlung|m[eé]todos?\s?(?:de\s?preparaci[oó]n|recomendados?)|"
           r"preparaci[oó]n|ideal\s?para|recomendado\s?para|brew\s?methods?|best\s?for",
    "score": r"sca[\s-]?score|sca[\s-]?punkte|score|punkte|cupping\s?score|sca|q[\s-]?score|punteggio|note\s?sca|bewertung|points|puntaje(?:\s?sca)?|puntuaci[oó]n|calificaci[oó]n|puntos(?:\s?sca)?",
    "acidity": r"säure|acidity|acidité|acidità|säuregehalt|acidez",
    "body": r"körper|body|corps|corpo|mundgefühl|mouthfeel|cuerpo",
    "sweetness": r"süsse|süße|sweetness|douceur|dolcezza|dulzor|dulzura",
    "importer": r"importeur|importer|importateur|importatore|import|importador|green\s?(?:coffee\s?)?(?:partner|importer)",
    "certification": r"zertifizierung(?:en)?|certification(?:s)?|zertifikat|label(?:s)?|certificazion[ei]|certificaci[oó]n(?:es)?",
}
KEY_RE = {k: re.compile(r"^\s*(?:" + v + r")\s*[:：\-–]\s*(.{1,220})$", re.I) for k, v in KEYS.items()}
KEY_ALONE = {k: re.compile(r"^\s*(?:" + v + r")\s*[:|]?\s*$", re.I) for k, v in KEYS.items()}


def kv_parse(text):
    """Return {key: value} from 'Key: value' lines or 'Key' line followed by a value line."""
    out = {}
    lines = text.split("\n")
    for i, l in enumerate(lines[:600]):
        if len(l) > 260:
            continue
        for k in KEYS:
            if k in out:
                continue
            m = KEY_RE[k].match(l)
            if m and m.group(1).strip():
                out[k] = m.group(1).strip()
                break
            if KEY_ALONE[k].match(l) and i + 1 < len(lines) and 0 < len(lines[i + 1]) <= 220 and \
                    (":" not in lines[i + 1][:25] or lines[i + 1].lstrip().startswith(":")):
                val = lines[i + 1].strip().lstrip(":|").strip()
                if not val and i + 2 < len(lines):
                    val = lines[i + 2].strip()
                if val:
                    out[k] = val
                break
    return out


ADDRESS_RX = re.compile(r"ciudad\s?de\s?m[eé]xico|estado\s?de\s?m[eé]xico|edo\.?\s?(?:de\s)?m[eé]x|cdmx|hecho\s?en\s?m[eé]xico|"
                        r"made\s?in\s?mexico|todo\s?(?:el\s?)?m[eé]xico|toda\s?la\s?rep[uú]blica|env[ií]os?[^.\n]{0,40}m[eé]xico|"
                        r"tostad[oa]\s?en\s?m[eé]xico|roasted\s?in\s?mexico|new\s?mexico|golfo\s?de\s?m[eé]xico|gulf\s?of\s?mexico", re.I)


def countries(s):
    s = ADDRESS_RX.sub(" ", s or "")
    found = []
    for rx, en, iso in COUNTRY_RE:
        m = rx.search(s or "")
        if m and en not in [f[0] for f in found]:
            found.append((en, iso, m.start()))
    found.sort(key=lambda x: x[2])
    return [(a, b) for a, b, _ in found]


def varieties(s):
    out = []
    for rx, n in VARIETY_RE:
        if rx.search(s or "") and n not in out:
            if n == "Bourbon" and any(x.endswith("Bourbon") or x.startswith("Bourbon") for x in out):
                continue
            out.append(n)
    return out


def processes(s):
    out = []
    for rx, n in PROCESS_RE:
        if rx.search(s or "") and n not in out:
            out.append(n)
    return out


def processes_free(s):
    """Processes from running text: 'honey'/'Honig' only counts with process context (else it is a tasting note)."""
    out = [p for p in processes(s) if p != "honey"]
    if HONEY_FREE_RE.search(s or ""):
        out.append("honey")
    return out


def continents(s):
    return list(dict.fromkeys(n for rx, n in CONTINENT_RE if rx.search(s or "")))


# varieties that are unambiguous enough to be taken from running text (no "Java", "Kent", "Mokka", "Tabi"...)
FREE_TEXT_VARIETY_EXCL = {"Mokka", "Java", "Kent", "Tabi", "Arara", "Acaia", "Lempira", "Robusta (C. canephora)", "Liberica",
                          "Excelsa", "Centroamericano (H1)", "Jackson", "Bourbon", "Heirloom (Ethiopian landraces)",
                          "Pluma Hidalgo", "Mejorado", "Bourbon Aji", "Papayo", "Marago", "Mundo Maya", "Oro Azteca"}


def varieties_free(s):
    s = s or ""
    out = [v for v in varieties(s) if v not in FREE_TEXT_VARIETY_EXCL]
    if re.search(r"(?<![a-z])bourbon(?![\s-]?(?:vanill|whisk|barrel|fass|island|insel))", s, re.I) and not any("Bourbon" in v for v in out):
        out.append("Bourbon")
    if re.search(r"heirloom|landrace|74110|74112|74158|kurume|wolisho", s, re.I):
        out.append("Heirloom (Ethiopian landraces)")
    return out


def num(x):
    try:
        return float(str(x).replace("'", "").replace(",", "."))
    except Exception:
        return None


WEIGHT_RE = re.compile(r"(?:(\d+)\s?[x×]\s?)?(\d+(?:[.,]\d+)?)\s?-?\s?(kg|kilo(?:gramm|gramo)?s?|g|gms?|gr\.?|grs\.?|gramm|gramos?|grammes?|grams?|grammi|"
                       r"lbs?\.?|libras?|pounds?|oz\.?|onzas?|ounces?)(?![a-z])", re.I)
WEIGHT_FRAC = re.compile(r"(1/2|½|1/4|¼|medio|cuarto\s?de|half|quarter)\s?-?\s?(kg|kilo|lb|libra|pound)", re.I)


MULTIPACK_RE = re.compile(r"(\d+)\s?(?:bolsas|piezas|pzas\.?|frascos|paquetes|sobres|bags|units|pack)\s?(?:de\s)?(\d+(?:[.,]\d+)?)\s?(kg|g|gr|grs|gramos|oz|lbs?)(?![a-z])|"
                          r"(\d+(?:[.,]\d+)?)\s?(kg|g|gr|grs|gramos|oz|lbs?)\.?\)?\s?(?:\(|x|×)?\s?(\d+)\s?(?:bolsas|piezas|pzas|frascos|paquetes|bags|units|pack)", re.I)


def weight_g(s):
    """Return (grams, raw) for the first plausible package weight in s (multipacks: total net weight)."""
    if not s:
        return None, None
    mf = re.search(r"(\d+)\s?(?:bolsas|piezas|pzas\.?|paquetes|bags|units)\s?(?:de\s)?(\d)\s?/\s?(\d)\s?(kg|kilo|lbs?)", str(s), re.I)
    if mf:   # "18 Bolsas 1/2 kg"
        g = int(mf.group(1)) * int(mf.group(2)) / int(mf.group(3)) * (1000 if mf.group(4).lower().startswith("k") else 453.592)
        if 40 <= g <= 60000:
            return round(g), mf.group(0)
    mp = MULTIPACK_RE.search(str(s))
    if mp:
        n, v, u = (mp.group(1), mp.group(2), mp.group(3)) if mp.group(1) else (mp.group(6), mp.group(4), mp.group(5))
        v = num(v); u = u.lower()
        if v:
            g = int(n) * v * (1000 if u == "kg" else 453.592 if u.startswith("lb") else 28.3495 if u == "oz" else 1)
            return (round(g), mp.group(0)) if 40 <= g <= 60000 else (None, None)
    # WooCommerce slugs write decimals with hyphens: "0-5-kg" = 0.5 kg, "0-25-kg" = 0.25 kg
    s = re.sub(r"(?<![\d.,])(\d+)-(\d+)(?=-?\s?(?:kg|kilo)\b)", r"\1.\2", str(s), flags=re.I)
    m = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s?#\s*", s)   # US trade notation: "5#" = 5 lb
    if m:
        g = float(m.group(1)) * 453.592
        if 40 <= g <= 10000:
            return round(g), m.group(0).strip()
    m = re.search(r"(?<![\d/])(\d{1,2})\s?/\s?(\d{1,2})\s?(kg|kilo|lbs?|libra|pound)", s, re.I)   # "5/16 kg", "5/4 kg", "1/3 lb"
    if m and int(m.group(2)) > 0:
        f = int(m.group(1)) / int(m.group(2))
        g = f * (1000 if m.group(3).lower().startswith("k") else 453.592)
        if 40 <= g <= 10000:
            return round(g), m.group(0)
    m = WEIGHT_FRAC.search(s)
    if m:
        k = m.group(1).lower()
        f = .5 if k in ("1/2", "½", "medio", "half") else .25
        return round(f * (1000 if m.group(2).lower().startswith("k") else 453.592)), m.group(0)
    for m in WEIGHT_RE.finditer(s):
        if m.start() > 0 and s[m.start() - 1] == "/":
            continue   # denominator of a fraction ("5/32 kg")
        n, v, u = m.group(1), num(m.group(2)), m.group(3).lower()
        if v is None:
            continue
        g = v * 1000 if u.startswith("k") else v * 453.592 if u.startswith(("lb", "libra", "pound")) else \
            v * 28.3495 if u.startswith(("oz", "onza", "ounce")) else v
        if n:
            g *= int(n)
        if 40 <= g <= 60000:
            return round(g), m.group(0)
    return None, None


ALT_RE = re.compile(r"(\d[   ]\d{3}(?!\d)|\d[\d'’.,]{2,5})\s?(?:(?:-|–|—|bis|to|à|a|and|und|et|e|y|/)\s?(\d[   ]\d{3}(?!\d)|\d[\d'’.,]{2,5}))?\s?"
                    r"(m(?:\.|eters?|etres?|ètres|etri|metros?|asl|snm|\.?\s?s\.?\s?n\.?\s?m\.?|\.?\s?ü\.?\s?m\.?|\.?\s?s\.?\s?l\.?\s?m\.?|\.?\s?a\.?\s?s\.?\s?l\.?)?|ft\.?|feet|fuss|pieds|pies)(?![a-z])", re.I)


def altitude(s):
    if not s:
        return None
    for m in ALT_RE.finditer(s):
        if re.search(r"geröstet|roasted|röst|torréfi|tostat|tostad|ships|env[ií]o|minutes|minutos|seconds", s[m.end():m.end() + 25], re.I):
            continue   # altitude of the roastery ("auf 1'769 m geröstet"), not of the farm
        a = num(re.sub(r"['’.,   ]", "", m.group(1)))
        b = num(re.sub(r"['’.,   ]", "", m.group(2))) if m.group(2) else None
        unit = m.group(3).lower()
        if unit.startswith(("ft", "fee", "fus", "pie")):   # feet (incl. Spanish 'pies')
            a = a * 0.3048 if a else a
            b = b * 0.3048 if b else b
        lo, hi = (a, b) if b else (a, a)
        if lo and hi and lo > hi:
            lo, hi = hi, lo
        if lo and 300 <= lo <= 3000 and 300 <= hi <= 3000:
            return round(lo), round(hi), round((lo + hi) / 2), m.group(0)
    return None


SCORE_RE = re.compile(r"(?:sca|score|punkte|points|pts|cupping|q[\s-]?grade|q[\s-]?score|punteggio|puntaje|puntuaci[oó]n|calificaci[oó]n)\D{0,25}?(8\d|9\d)(?:[.,](\d{1,2}))?"
                      r"(?:\s?(?:-|–|bis|to)\s?(8\d|9\d)(?:[.,](\d{1,2}))?)?|"
                      r"(8\d|9\d)(?:[.,](\d{1,2}))?(?:\s?(?:-|–|bis|to|a)\s?(8\d|9\d)(?:[.,](\d{1,2}))?)?\s?(?:\+\s?)?(?:sca[\s-]?)?(?:punkte|points|pts|pkt|puntos)", re.I)


def score(s):
    m = SCORE_RE.search(s or "")
    if not m:
        return None
    g = m.groups()
    if g[0]:
        a = float(g[0] + "." + (g[1] or "0")); b = float(g[2] + "." + (g[3] or "0")) if g[2] else None
    else:
        a = float(g[4] + "." + (g[5] or "0")); b = float(g[6] + "." + (g[7] or "0")) if g[6] else None
    if not (80 <= a <= 96):
        return None
    v = (a + b) / 2 if b and 80 <= b <= 96 else a
    return round(v, 2), m.group(0)


def score_source(s):
    for rx, n in [(r"cup\s?of\s?excellence|\bcoe\b", "Cup of Excellence"), (r"q[\s-]?grader", "Q-grader"),
                  (r"best\s?of\s?panama", "Best of Panama"), (r"importeur|importer|importateur", "importer"),
                  (r"\bsca\b", "SCA protocol (source unspecified)")]:
        if re.search(rx, s or "", re.I):
            return n
    return "NA"


def tasting(raw):
    if not raw:
        return []
    raw = re.sub(r"\(.*?\)", "", raw)
    parts = re.split(r"\s*(?:,|;|/|&|\+|•|·|\||\n|\s-\s|\bund\b|\band\b|\bet\b|\be\b|\by\b|\bsowie\b)\s*", raw, flags=re.I)
    out = []
    for p in parts:
        p = p.strip(" .:!-–").lower()
        p = re.sub(r"^(?:noten von|notes? (?:de|of|di)|hints? of|a touch of|leichte?|feine?|some|un peu de|notes?|de|des|du|di|von|"
                   r"notas? (?:de|a)|toques? de|con notas de|recuerdos? (?:de|a)|matices de|sabor a|tonos de|un toque de|toque de|"
                   r"notas?|con|el|la|los|las|un|una|destaca(?:n)?(?:\s(?:sabores?|notas?|aromas?))?|sabores?|aromas?(?:\s(?:a|de))?)\s+", "", p)
        p = re.sub(r"^d['’]\s?", "", p)
        if not p or len(p) > 40 or re.search(r"\d", p):
            continue
        en = NOTES.get(p)
        if not en:
            for k in NOTE_KEYS:
                if re.search(r"(?<![a-zäöüéè])" + re.escape(k) + r"(?![a-zäöüéè])", p):
                    en = NOTES[k]
                    break
        if not en and len(p.split()) > 3:
            continue  # a phrase, not a descriptor ("une belle longueur en bouche")
        if re.search(r"säure|acidity|acidité|acidità|körper|(?<![a-z])body|corps|corpo|abgang|finish|mouthfeel|röstung|roast|"
                     r"acidez|cuerpo|(?<![a-z])final|retrogusto|postgusto|tueste|balance|balanceado|"
                     r"^(?:medio|fuerte|suave|intens[oa]|equilibrado|fresco|these\s\w+)$|"
                     r"amerika|america|afrika|africa|asien|asia", p) or countries(p):
            continue  # acidity / body / origin words are not flavour descriptors
        out.append(en or p)
    return list(dict.fromkeys(out))[:15]


def roast_level(s):
    for rx, n in ROAST_RE:
        if rx.search(s or ""):
            return n
    return None


def intended_use(s):
    s = s or ""
    e = re.search(r"espresso|expreso|siebträger|portafiltre|moka|bialetti|vollautomat|automat|cafetera\s?italiana", s, re.I)
    f = re.search(r"filter|pour[\s-]?over|v60|chemex|aeropress|french\s?press|handfilter|cafetière|filtre|filtro|filtrado|goteo|"
                  r"prensa\s?francesa|batch\s?brew|kalita|drip", s, re.I)
    o = re.search(r"omni(?:roast)?|beides|both|les deux|entrambi|universal|allrounder|ambos|todos\s?los\s?m[eé]todos|any\s?brew", s, re.I)
    if o or (e and f):
        return "omni"
    return "espresso" if e else "filter" if f else None


def lang_of(text):
    t = " " + (text or "").lower() + " "
    sc = {"de": sum(t.count(w) for w in [" und ", " der ", " die ", " mit ", " ist ", " von ", " für "]),
          "fr": sum(t.count(w) for w in [" et ", " le ", " la ", " les ", " avec ", " des ", " pour "]),
          "it": sum(t.count(w) for w in [" e ", " il ", " della ", " con ", " per ", " di ", " che "]),
          "en": sum(t.count(w) for w in [" and ", " the ", " with ", " of ", " for ", " this "]),
          "es": sum(t.count(w) for w in [" y ", " el ", " los ", " las ", " con ", " para ", " del ", " una "])}
    best = max(sc, key=sc.get)
    return best if sc[best] >= 2 else "NA"


def flag(rx, s):
    return bool(re.search(rx, s or "", re.I))


# ----------------------------------------------------------------------------------------- classification
ACCESSORY_TYPES = re.compile(r"zubehör|accessor|equipment|ausrüstung|merch|hardware|geräte|maschinen|mühlen|grinder|"
                             r"brewing\s?gear|barista\s?tools|accessoires|accessori|tee(?![a-z])|tea(?![a-z])|kurse|courses|"
                             r"gutschein|voucher|gift\s?card|kapseln|capsules|pads", re.I)


COFFEE_PTYPE = re.compile(r"^\W*(?:(?:whole[\s-]?bean|roasted|single[\s-]?origins?|our|current|seasonal|limited|reserve|retail|specialty|featured)\s?)*"
                         r"(?:coffees?|coffee\s?offerings|single[\s-]?origins?|blends?|espresso|caf[eé]s?(?:\s?(?:en\s?grano|de\s?especialidad|tostado|de\s?origen))?|"
                         r"micro[\s-]?lotes?|microlots?|origen(?:es)?)\W*$", re.I)


def classify(name, ptype, tags, text, opt_text=""):
    """Return (is_coffee, exclusion_reason). Exclusion rules look at the name (and product type) only."""
    nm = name or ""
    for reason, rx in HARD_EXCLUDE:
        if rx.search(nm):
            return False, reason
    if ptype and ACCESSORY_TYPES.search(ptype) and not countries(nm):
        return False, "accessories / non-coffee"
    # shop category clearly outside coffee (spices, chocolate, tea, cleaning products...) and no coffee word in it
    if ptype and NONCOFFEE_CATEGORY.search(ptype) and not CATEGORY_COFFEE_WORD.search(ptype):
        return False, "not coffee (other product)"
    w_named = weight_g(nm + " " + (opt_text or ""))[0]
    for reason, rx in EXCLUDE_RE:
        if rx.search(nm):
            if reason == "subscription without identified coffee" and not re.search(
                    r"überraschung|surprise|sorpresa|roaster'?s\s?choice", nm, re.I):
                continue  # 'Abo' named products are decided in build_rows (needs the seller's other products)
            if reason == "cold brew / RTD" and not re.search(r"cold|rtd|ready|eis|iced|flasche|bottle|canette|\d+\s?[mc]l", nm, re.I):
                continue
            if reason == "accessories / non-coffee" and (countries(nm) or (w_named and COFFEE_SIGNAL.search(nm))):
                continue
            return False, reason
    head = " ".join([nm, ptype or "", tags or ""])
    evidence = countries(nm) or re.search(
        r"röst|roast|torréf|tostat|arabica|robusta|bohne|beans|grains|chicchi|blend|mischung|mélange|miscela|"
        r"single\s?origin|aufbereitung|anbau|finca|farm|kooperative|cooperative|variet|sorte|espresso|kaffee(?!filter|maschine|mühle)|"
        r"coffee|café|caffè|caffe|kafi|kaffi|grano|tostado|tueste|ar[aá]bica|variedad|proceso|productor|altura|msnm|masl|"
        r"notas|whole\s?bean|elevation|producer|process|tasting", nm + "\n" + (text or "")[:3000], re.I)
    if (COFFEE_SIGNAL.search(head) or countries(nm) or varieties(nm) or processes(nm)) and evidence:
        if not countries(nm) and not re.search(r"röst|roast|torréf|tostat|arabica|robusta|bohne|beans|grains|chicchi|"
                                                r"blend|mischung|mélange|miscela|origin|aufbereitung|geschmack|tasting|notes|aroma|"
                                                r"tostad|tueste|grano|ar[aá]bica|origen|notas|proceso",
                                                nm + "\n" + (text or "")[:3000], re.I) and not w_named:
            return False, "not coffee (other product)"
        return True, ""
    # MX/US shops: a product typed in a coffee category ("Coffee", "Single Origin", "Coffee Offerings", "Café en grano")
    # that passed all exclusion rules is coffee even when its description is empty (US shops often keep the
    # description in metafields not exported by products.json, e.g. Counter Culture "Incahuasi")
    if ptype and COFFEE_PTYPE.search(ptype) and not NONCOFFEE_CATEGORY.search(ptype) and not ACCESSORY_TYPES.search(ptype):
        return True, ""
    # fancy-named coffees ("Vollmond", "Islisberg Loop"): weight in options + text clearly about roasted coffee
    t = (text or "")[:2500]
    if (w_named or weight_g(t[:400])[0]) and COFFEE_SIGNAL.search(t) and \
            (countries(t) or re.search(r"röst|roast|torréf|tostat|aufbereitung|process|geschmack|tasting|notes|tostad|tueste|proceso|notas", t, re.I)):
        return True, ""
    return False, "not coffee (other product)"


# ----------------------------------------------------------------------------------------- per-source readers
def shopify_items(sid, d, man):
    base = man.get("shop_domain") or man["base"]
    # products.json prices are in the shop's base currency. /cart.js reports the visitor's *presentment* currency,
    # which Shopify Markets localises by IP (the crawler ran from Europe -> 'EUR' for several US shops), so it is NOT
    # used: the base currency is the home-market currency (USD for US shops, MXN for MX shops).
    cur = CURRENCY_OVERRIDE.get(sid) or LOCAL_CUR.get(man.get("market_country"), "NA")
    for f in sorted(d.glob("shopify_p*.json")):
        for p in json.loads(f.read_text(encoding="utf-8")).get("products", []):
            opts = [o.get("name", "") for o in p.get("options", [])]
            vars_ = []
            for v in p.get("variants", []):
                ov = [v.get(f"option{i}") for i in (1, 2, 3)]
                vars_.append({"variant_id": v.get("id"), "title": v.get("title", ""),
                              "options": {opts[i] if i < len(opts) else f"option{i+1}": ov[i] for i in range(3) if ov[i]},
                              "price": num_price(v.get("price")), "compare_at": num_price(v.get("compare_at_price")),
                              "available": v.get("available"), "grams": v.get("grams"), "currency": cur})
            yield {"product_id": p.get("id"), "name": unmojibake(p.get("title", "")), "url": f"{base}/products/{p.get('handle')}",
                   "ptype": p.get("product_type", ""), "tags": ", ".join(p.get("tags", [])) if isinstance(p.get("tags"), list) else p.get("tags", ""),
                   "vendor": p.get("vendor", ""), "body_html": unmojibake(p.get("body_html", "") or ""), "variants": vars_,
                   "source": "Shopify products.json", "file": f.name}


def woo_price(pr):
    if not pr:
        return None, None, None
    mu = int(pr.get("currency_minor_unit", 2) or 0)
    f = lambda x: (int(x) / 10 ** mu) if x not in (None, "") else None
    return f(pr.get("price")), f(pr.get("regular_price")), pr.get("currency_code")


def woo_items(sid, d, man):
    base = man.get("shop_domain") or man["base"]
    vf = d / "woo_variations.json"
    vmap = json.loads(vf.read_text(encoding="utf-8")) if vf.exists() else {}
    for f in sorted(d.glob("woo_p*.json")):
        for p in json.loads(f.read_text(encoding="utf-8")):
            vars_ = []
            if p.get("type") == "variable" and p.get("variations"):
                for v in p["variations"]:
                    vd = vmap.get(str(v["id"]))
                    attrs = {a.get("name"): a.get("value") for a in v.get("attributes", [])}
                    if vd:
                        pr, reg, cur = woo_price(vd.get("prices"))
                        vars_.append({"variant_id": v["id"], "title": " / ".join(str(x) for x in attrs.values()),
                                      "options": attrs, "price": pr, "compare_at": reg if reg and pr and reg > pr else None,
                                      "available": vd.get("is_in_stock"), "currency": cur})
                    elif not (p.get("prices") or {}).get("price_range"):
                        # all variations share the product price (Store API gives no price range)
                        pr, reg, cur = woo_price(p.get("prices"))
                        vars_.append({"variant_id": v["id"], "title": " / ".join(str(x) for x in attrs.values()),
                                      "options": attrs, "price": pr, "compare_at": reg if reg and pr and reg > pr else None,
                                      "available": p.get("is_in_stock"), "currency": cur})
                    else:
                        vars_.append({"variant_id": v["id"], "title": " / ".join(str(x) for x in attrs.values()),
                                      "options": attrs, "price": None, "compare_at": None, "available": None,
                                      "currency": None, "missing_price": True})
            else:
                pr, reg, cur = woo_price(p.get("prices"))
                vars_.append({"variant_id": p.get("id"), "title": "", "options": {}, "price": pr,
                              "compare_at": reg if reg and pr and reg > pr else None,
                              "available": p.get("is_in_stock"), "currency": cur})
            attrs_txt = "\n".join(f"{a.get('name')}: {', '.join(t.get('name', '') for t in a.get('terms', []))}"
                                  for a in p.get("attributes", []))
            yield {"product_id": p.get("id"), "name": htmlmod.unescape(p.get("name", "")), "url": p.get("permalink"),
                   "ptype": ", ".join(c.get("name", "") for c in p.get("categories", [])),
                   "tags": ", ".join(t.get("name", "") for t in p.get("tags", [])), "vendor": "",
                   "body_html": (p.get("short_description") or "") + "\n" + (p.get("description") or "") +
                                ("<p>" + attrs_txt.replace("\n", "</p><p>") + "</p>" if attrs_txt else ""),
                   "variants": vars_, "source": "WooCommerce Store API", "file": f.name,
                   "price_range_only": p.get("type") == "variable" and not vmap}


def offer_price(o):
    p = o.get("price") or o.get("lowPrice")
    if p in (None, "") and o.get("priceSpecification"):
        ps = o["priceSpecification"]
        ps = ps if isinstance(ps, list) else [ps]
        p = next((x.get("price") for x in ps if isinstance(x, dict) and x.get("price") not in (None, "")), None)
    return num_price(p)


def offers_of(prod):
    o = prod.get("offers")
    if isinstance(o, dict) and o.get("@type") == "AggregateOffer" and o.get("offers"):
        o = o["offers"]
    if isinstance(o, dict):
        o = [o]
    out = list(o or [])
    for hv in prod.get("hasVariant", []) or []:
        for x in (hv.get("offers") if isinstance(hv.get("offers"), list) else [hv.get("offers") or {}]):
            x = dict(x); x["name"] = hv.get("name", ""); x["sku"] = hv.get("sku", x.get("sku"))
            out.append(x)
    return out


def next_variants(page_html):
    """First embedded `"variants":[{... "weight_grams": ...}]` array of a Next.js page (escaped inside a JS string)."""
    k = page_html.find('\\"variants\\":[{')
    if k < 0 or "weight_grams" not in page_html[k:k + 400]:
        return []
    start = page_html.index("[", k)
    depth, j = 0, start
    while j < len(page_html):
        c = page_html[j]
        depth += (c == "[") - (c == "]")
        if depth == 0:
            break
        j += 1
    try:
        arr = json.loads(page_html[start:j + 1].replace('\\\\', '\\').replace('\\"', '"'))
    except Exception:
        return []
    out = []
    for v in arr:
        if not isinstance(v, dict) or not v.get("weight_grams"):
            continue
        sub = v.get("subscription_price") if v.get("subscription_price_type") not in (None, "same") else None
        title = f"{v['weight_grams']} g / {v.get('grind_type', '')}"
        out.append({"variant_id": v.get("id"), "title": title, "options": {"Gewicht": f"{v['weight_grams']} g", "grind": v.get("grind_type", "")},
                    "price": num(v.get("price")), "compare_at": None, "available": v.get("is_available"), "currency": None,
                    "subscription_price": num(sub) if sub else None})
    return out


def html_items(sid, d, man):
    pj = d / "html_pages.json"
    if pj.exists():
        for i, pg in enumerate(json.loads(pj.read_text(encoding="utf-8"))):
            page_html = (d / pg["file"]).read_text(encoding="utf-8")
            text = main_text(page_html)
            lang = re.search(r'<html[^>]*\blang="([a-z]{2})', page_html, re.I)
            sqf = d / pg["file"].replace(".html", "_sqs.json")
            if sqf.exists():
                it = json.loads(sqf.read_text(encoding="utf-8"))
                vars_ = []
                for v in (it.get("structuredContent") or {}).get("variants", []) or it.get("variants", []) or []:
                    pm = v.get("priceMoney") or {}
                    sp = v.get("salePriceMoney") or {}
                    price = num(pm.get("value")) if pm else (v.get("price", 0) / 100 if v.get("price") else None)
                    sale = num(sp.get("value")) if sp and v.get("onSale") else None
                    vars_.append({"variant_id": v.get("id") or v.get("sku"), "title": " / ".join(str(x) for x in (v.get("attributes") or {}).values()),
                                  "options": v.get("attributes") or {}, "price": sale if sale else price,
                                  "compare_at": price if sale else None,
                                  "available": (v.get("unlimited") or (v.get("qtyInStock") or 0) > 0),
                                  "currency": pm.get("currency") or None})
                yield {"product_id": it.get("id"), "name": it.get("title", ""), "url": pg["url"], "ptype": "",
                       "tags": ", ".join(it.get("tags", []) + it.get("categories", [])), "vendor": "",
                       "body_html": "", "text": text, "variants": vars_, "source": "Squarespace ?format=json",
                       "file": pg["file"], "lang": lang.group(1) if lang else None}
                continue
            prods = pg.get("jsonld") or []
            if not prods:
                continue
            p = prods[0]
            vars_ = []
            offs = offers_of(p)
            if not any(offer_price(o) for o in offs):
                # ProductGroup whose variants are separate Product nodes in the @graph
                offs = []
                for q in prods[1:]:
                    for o in offers_of(q):
                        o = dict(o); o["name"] = q.get("name", "") + " " + " ".join(
                            str(a.get("value", "")) for a in (q.get("additionalProperty") or []) if isinstance(a, dict))
                        o["sku"] = q.get("sku", o.get("sku"))
                        offs.append(o)
            for j, o in enumerate(offs):
                av = str(o.get("availability", ""))
                vars_.append({"variant_id": o.get("sku") or f"{i}-{j}", "title": o.get("name", "") or "",
                              "options": {"offer": o.get("name", "")} if o.get("name") else {},
                              "price": offer_price(o), "compare_at": None,
                              "available": ("InStock" in av) if av else None,
                              "currency": o.get("priceCurrency") or next((x.get("priceCurrency") for x in (o.get("priceSpecification") if isinstance(o.get("priceSpecification"), list) else [o.get("priceSpecification") or {}]) if isinstance(x, dict)), None)})
            nv = next_variants(page_html)
            if nv:   # Next.js marketplace pages (Röstpost) embed the real variants with weight_grams
                vars_ = nv
            desc = p.get("description", "")
            yield {"product_id": p.get("sku") or p.get("productID") or p.get("@id") or pg["url"], "name": htmlmod.unescape(p.get("name", "")),
                   "url": pg["url"], "ptype": str(p.get("category", "")), "tags": "",
                   "vendor": (p.get("brand") or {}).get("name", "") if isinstance(p.get("brand"), dict) else str(p.get("brand") or ""),
                   "body_html": "", "text": (htmlmod.unescape(desc) + "\n" + text) if desc and desc[:80] not in text else text,
                   "variants": vars_, "source": "HTML (JSON-LD)", "file": pg["file"], "lang": lang.group(1) if lang else None}
    cj = d / "catalog_pages.json"
    if cj.exists():
        for pg in json.loads(cj.read_text(encoding="utf-8")):
            yield from catalog_items(d, pg)


PRICE_RE = re.compile(r"(?:MXN|USD|US\$|\$)\s?(\d{1,3}(?:,\d{3})+(?:\.\d{1,2})?|\d+(?:\.\d{1,2})?)|(\d{1,3}(?:,\d{3})*\.\d{2})\s?(?:MXN|USD|mxn)", re.I)


def catalog_items(d, pg):
    """Heuristic parser for pages listing several coffees with prices (no product schema). Low confidence."""
    page_html = (d / pg["file"]).read_text(encoding="utf-8")
    s = BeautifulSoup(page_html, "lxml")
    for t in s(["script", "style", "header", "footer", "nav"]):
        t.decompose()
    blocks = []
    heads = s.find_all(["h2", "h3", "h4", "h5"])
    for h in heads:
        chunk = [h.get_text(" ", strip=True)]
        for sib in h.find_all_next():
            if sib.name in ("h2", "h3", "h4", "h5"):
                break
            if sib.name in ("p", "li", "span", "div", "td", "strong") and not sib.find(["p", "div", "li"]):
                chunk.append(sib.get_text(" ", strip=True))
            if len(chunk) > 40:
                break
        blocks.append([c for c in chunk if c])
    for k, b in enumerate(blocks):
        if not b:
            continue
        name, body = b[0], "\n".join(b[1:])
        prices = [(m.group(1) or m.group(2)) for m in PRICE_RE.finditer(body)]
        if not prices or len(name) > 90:
            continue
        vars_ = []
        for line in body.split("\n"):
            pm = PRICE_RE.search(line)
            w, _ = weight_g(line)
            if pm:
                vars_.append({"variant_id": f"cat{k}-{len(vars_)}", "title": line[:80], "options": {"line": line[:80]},
                              "price": num_price(pm.group(1) or pm.group(2)), "compare_at": None, "available": None, "currency": None})
        yield {"product_id": f"{pg['file']}#{k}", "name": name, "url": pg["url"], "ptype": "", "tags": "", "vendor": "",
               "body_html": "", "text": body, "variants": vars_[:8], "source": "HTML catalogue page (heuristic)",
               "file": pg["file"], "lang": None, "low_conf": True}


# ----------------------------------------------------------------------------------------- main
GRIND_RX = (r"gemahlen|moulu|macinato|ground|mahlgrad|french\s?press|filter(?:mahlung)?|espresso(?:mahlung)?|v60|mokka|aeropress|"
            r"molido|molienda\s?(?:fina|media|gruesa)|prensa|goteo|drip|cafetera|chemex|pour\s?over|coarse|fine|medium\s?grind",
            r"bohne|bohnen|ganze\s?bohne|grains?|en\s?grain|whole\s?beans?|chicchi|in\s?grani|beans?|ungemahlen|en\s?grano|grano(?:\s?entero)?|sin\s?moler|entero")
SUB_NAME_RX = re.compile(r"(?<![a-zäöü])(?:abo(?:nnement)?|subscription|abbonamento|suscripci[oó]n|subscribe)(?![a-z])", re.I)


def sub_norm(name):
    s = SUB_NAME_RX.sub(" ", name or "").lower()
    return " ".join(re.findall(r"[a-zà-ÿ0-9]+", s))


SUB_RX = re.compile(r"abo(?:nnement)?(?![a-z])|subscri|abonnement|abbonamento|every\s?\d|alle\s?\d|toutes\s?les|suscrip|cada\s?\d|mensual|monthly|weekly", re.I)


GENERIC_TOKENS = {"kaffee", "coffee", "café", "cafe", "caffè", "caffe", "espresso", "filter", "filtre", "bohnen", "beans",
                  "grains", "bio", "organic", "package", "packung", "paquet", "the", "der", "die", "das", "und", "and", "with",
                  "mit", "avec", "aus", "from", "single", "origin", "blend", "mischung", "decaf", "ganze", "whole", "moulu",
                  "gemahlen", "ground", "roast", "röstung", "torréfaction", "grano", "molido", "tostado", "cafe", "del", "los", "las"}


def build_rows():
    rows, excluded, counts = [], [], []
    today = datetime.date.today().isoformat()
    for sid in SELL:
        sd = RAW / sid
        if not (sd / "manifest.json").exists():
            continue
        man = json.loads((sd / "manifest.json").read_text(encoding="utf-8"))
        S = SELL.get(sid)
        if S is None:
            continue
        m = man.get("method", "")
        if "Shopify" in m:
            items = shopify_items(sid, sd, man)
        elif "WooCommerce" in m:
            items = woo_items(sid, sd, man)
        elif "HTML" in m:
            items = html_items(sid, sd, man)
        else:
            items = []
        date_scraped = (man.get("finished") or today)[:10]
        n_found = n_coffee = 0
        excl_count = {}
        seen_names = set()
        items = list(items)
        base_names = {sub_norm(it["name"]) for it in items if not SUB_NAME_RX.search(it["name"])}
        # general food stores (coffee is a small share of their categorised catalogue): an item whose category has no
        # coffee word and whose name does not say coffee is not coffee (dried beans, nuts, fruit "Peru natural"...)
        n_cat = sum(1 for it in items if it.get("ptype"))
        n_cof = sum(1 for it in items if it.get("ptype") and CATEGORY_COFFEE_WORD.search(it["ptype"]))
        general_store = n_cat >= 20 and n_cof >= 5 and n_cof / n_cat < 0.4
        page_names = {sub_norm(it["name"]) for it in items if not it.get("low_conf")}
        seller_rows = []
        for it in items:
            n_found += 1
            if it.get("low_conf") and sub_norm(it["name"]) in page_names:
                why = "duplicate listing (catalogue tile of a product page)"
                excluded.append({"seller_id": sid, "product_id": it["product_id"], "product_name": it["name"],
                                 "url": it["url"], "reason": why, "product_type": it.get("ptype")})
                excl_count[why] = excl_count.get(why, 0) + 1
                continue
            if general_store and it.get("ptype") and not CATEGORY_COFFEE_WORD.search(it["ptype"]) and \
                    not re.search(r"kaffee|coffee|caf[eé](?![a-z])|caff[eè]|espresso|kafi|kaffi", it["name"], re.I) and \
                    not (man.get("market_country") in ("MX", "US") and countries(it["name"]) and re.search(
                        r"asia|africa|americas?|pacific|origin|single|lot|reserve|coffee|caf", it["ptype"], re.I)):
                why = "not coffee (other product)"
                excluded.append({"seller_id": sid, "product_id": it["product_id"], "product_name": it["name"],
                                 "url": it["url"], "reason": why, "product_type": it.get("ptype")})
                excl_count[why] = excl_count.get(why, 0) + 1
                continue
            text = (it.get("text") or html_to_text(it.get("body_html", ""))).replace("\xad", "")   # soft hyphens: "Indi­en"
            it["name"] = it["name"].replace("\xad", "")
            opt_text = " ".join(" ".join(str(x) for x in (v.get("options") or {}).values()) + " " + str(v.get("title") or "") for v in it["variants"])
            # description says it is a capsule product / lists non-coffee ingredients (popcorn, sweets...)
            why = None
            if re.search(r"capsul|kapsel|c[aá]psula|caffitaly|nespresso|cialde|(?<![a-z])pods?(?![a-z])|k-?cups?", text[:400], re.I) and \
                    not re.search(r"bohnen|grains|in\s?grani|chicchi|whole\s?bean|gemahlen|moulu|macinato|en\s?grano|molido", it["name"] + " " + text[:400], re.I) and \
                    not re.search(r"(?:auch|also|aussi|anche|ebenfalls|oder)\W+(?:\w+\W+){0,3}(?:capsul|kapsel)", text[:400], re.I) and \
                    not (weight_g(opt_text)[0] or 0) >= 200:
                why = "capsules"
            ing = re.search(r"(?:zutaten|ingredients|ingrédients|ingredienti|ingredientes)\s?:+\s?([^\n]{0,80})", text[:3000], re.I)
            if ing and not re.match(r"\s*(?:\d+\s?%\s?)?(?:bio[\s-]?)?(?:röst)?(?:organic\s?)?(?:kaffee|coffee|café|cafe|caffè|arabica|ar[aá]bica|robusta|100)", ing.group(1), re.I):
                why = "not coffee (other product)"
            if why:
                excluded.append({"seller_id": sid, "product_id": it["product_id"], "product_name": it["name"],
                                 "url": it["url"], "reason": why, "product_type": it.get("ptype")})
                excl_count[why] = excl_count.get(why, 0) + 1
                continue
            wn = weight_g(it["name"])[0]
            if wn and wn > 10000:
                why = "wholesale / bulk pack (> 10 kg)"
                excluded.append({"seller_id": sid, "product_id": it["product_id"], "product_name": it["name"],
                                 "url": it["url"], "reason": why, "product_type": it.get("ptype")})
                excl_count[why] = excl_count.get(why, 0) + 1
                continue
            cls_name = it["name"]
            if SUB_NAME_RX.search(it["name"]):
                key = sub_norm(it["name"])
                if key in base_names:
                    it["_sub_of"] = key           # subscription version of a coffee also sold one-off
                elif countries(it["name"]):
                    it["_sub_only"] = True        # identified coffee sold only by subscription
                else:
                    why = "subscription without identified coffee"
                    excluded.append({"seller_id": sid, "product_id": it["product_id"], "product_name": it["name"],
                                     "url": it["url"], "reason": why, "product_type": it.get("ptype")})
                    excl_count[why] = excl_count.get(why, 0) + 1
                    continue
                cls_name = SUB_NAME_RX.sub(" ", it["name"])
            ok, why = classify(cls_name, it.get("ptype"), it.get("tags"), text, opt_text)
            if not ok:
                excluded.append({"seller_id": sid, "product_id": it["product_id"], "product_name": it["name"],
                                 "url": it["url"], "reason": why, "product_type": it.get("ptype")})
                excl_count[why] = excl_count.get(why, 0) + 1
                continue
            if it.get("low_conf") and re.fullmatch(r"(?i)\s*(beschreibung|description|preis(?:e|liste)?|prix|price[s]?|kontakt|"
                                                     r"contact|bestellen|bestellung|commande|warenkorb|panier|cart|versand|"
                                                     r"shipping|lieferung|livraison|unsere?\s\w+|nos\s\w+|our\s\w+|home|shop)\s*", it["name"]):
                continue
            # same product listed twice (e.g. DE + EN versions of a WPML shop): same proper-noun tokens and same prices
            toks = frozenset(t for t in re.findall(r"[a-zà-ÿ]{3,}", it["name"].lower())
                             if t not in GENERIC_TOKENS and not any(rx.fullmatch(t) for rx, _, _ in COUNTRY_RE))
            isos = frozenset(c[1] for c in countries(it["name"]))
            prices = tuple(sorted(v.get("price") or 0 for v in it["variants"]))
            key = (toks, isos, prices) if (toks or isos) else (it["name"].strip().lower(), it["url"])
            if key in seen_names:
                excl_count["duplicate listing (translation)"] = excl_count.get("duplicate listing (translation)", 0) + 1
                excluded.append({"seller_id": sid, "product_id": it["product_id"], "product_name": it["name"],
                                 "url": it["url"], "reason": "duplicate listing (translation)", "product_type": it.get("ptype")})
                continue
            seen_names.add(key)
            prow = product_rows(S, sid, it, text, date_scraped, man)
            # implausible price per kg for an item without any origin/variety in its name -> equipment, not coffee
            ppks = [r["price_per_kg_chf"] for r in prow if r["price_per_kg_chf"]]   # CHF-converted, same threshold as CH
            if ppks and min(ppks) > 1500 and not countries(it["name"]) and not varieties(it["name"]):
                why = "accessories / non-coffee (implausible price per kg)"
                excluded.append({"seller_id": sid, "product_id": it["product_id"], "product_name": it["name"],
                                 "url": it["url"], "reason": why, "product_type": it.get("ptype")})
                excl_count[why] = excl_count.get(why, 0) + 1
                continue
            for r in prow:
                r["sale_type"] = "subscription only" if it.get("_sub_only") else "one-off"
                if it.get("_sub_only"):
                    r["subscription_price_chf"] = r["price_chf"]
                    r["_subscription_price_local"] = r["price_original"]
                r["_sub_of"] = it.get("_sub_of")
            n_coffee += 1
            seller_rows += prow
        # subscription versions of a one-off coffee -> subscription_price_chf of the matching format, not a product of their own
        for pid in dict.fromkeys(r["product_id"] for r in seller_rows if r["_sub_of"]):
            subs = [r for r in seller_rows if r["product_id"] == pid]
            base = [r for r in seller_rows if not r["_sub_of"] and sub_norm(r["product_name"]) == subs[0]["_sub_of"]]
            matched = False
            for s in subs:
                for b in base:
                    if s["price_chf"] is not None and b["weight_g"] == s["weight_g"] and b["weight_g"]:
                        b["subscription_price_chf"] = min(x for x in [b["subscription_price_chf"], s["price_chf"]] if x is not None)
                        b["_subscription_price_local"] = min(x for x in [b.get("_subscription_price_local"), s["price_original"]] if x is not None)
                        matched = True
            if matched:
                why = "subscription version (price merged into subscription_price_chf)"
                excluded.append({"seller_id": sid, "product_id": pid, "product_name": subs[0]["product_name"],
                                 "url": subs[0]["url"], "reason": why, "product_type": ""})
                excl_count[why] = excl_count.get(why, 0) + 1
                n_coffee -= 1
                seller_rows = [r for r in seller_rows if r["product_id"] != pid]
            else:
                for s in subs:
                    s["sale_type"], s["subscription_price_chf"] = "subscription only", s["price_chf"]
                    s["_subscription_price_local"] = s["price_original"]
        for r in seller_rows:
            r.pop("_sub_of", None)
        # same product published in two languages (WPML /en/ vs default; miró /de/): same prices, same origin,
        # a shared name stem, different language segment in the URL -> keep the first one
        kept, drop = [], set()
        for pid in dict.fromkeys(r["product_id"] for r in seller_rows):
            pr = [r for r in seller_rows if r["product_id"] == pid]
            seg = (re.search(r"https?://[^/]+/(en|de|fr|it|es|en-us|es-mx)/", pr[0]["url"] or "") or [None, ""])[1]
            prices = tuple(sorted((r["price_chf"] or 0, r["weight_g"] or 0) for r in pr))
            stems = {t[:5] for t in re.findall(r"[a-zà-ÿ]{4,}", pr[0]["product_name"].lower()) if t not in GENERIC_TOKENS}
            sig = (prices, pr[0]["origin_country"])
            if any(p for p, _ in prices) and any(k_sig == sig and k_seg != seg and (k_st & stems) for k_sig, k_seg, k_st in kept):
                drop.add(pid)
                why = "duplicate listing (translation)"
                excluded.append({"seller_id": sid, "product_id": pid, "product_name": pr[0]["product_name"],
                                 "url": pr[0]["url"], "reason": why, "product_type": ""})
                excl_count[why] = excl_count.get(why, 0) + 1
                n_coffee -= 1
            else:
                kept.append((sig, seg, stems))
        rows += [r for r in seller_rows if r["product_id"] not in drop]
        counts.append({"seller_id": sid, "n_products_found": n_found, "n_coffee_products": n_coffee,
                       "n_excluded": sum(excl_count.values()),
                       "excluded_by_reason": "; ".join(f"{k}: {v}" for k, v in sorted(excl_count.items()))})
    return rows, excluded, counts


def product_rows(S, sid, it, text, date_scraped, man):
    name = it["name"]
    kv = kv_parse(text)
    full = name + "\n" + text
    lowc = it.get("low_conf", False)
    conf = {}

    # ---------- origin
    if kv.get("origin") and countries(kv["origin"]):
        cs, oraw, conf["origin"] = countries(kv["origin"]), kv["origin"], "alta"
    elif countries(name):
        cs, oraw, conf["origin"] = countries(name), name, "alta"
    else:
        tc = countries(text[:2500])
        t4 = countries(text[:400])
        if len(tc) == 1:
            cs, oraw, conf["origin"] = tc, "(text)", "baja"
        elif len(t4) >= 2:   # e.g. "Bio-Kaffeebohnen aus Honduras, Mexico und Peru" at the top of the description
            cs, oraw, conf["origin"] = t4, "(text, first lines)", "baja"
        else:
            cs, oraw, conf["origin"] = [], None, None
    blend_rx = r"blend|mischung|mélange|melange|miscela|assemblage|mix(?![a-z])|house|haus|signature|hausmischung|mezcla|ensamble|de\s?la\s?casa"
    blend_word = flag(blend_rx, name + " " + kv.get("origin", "")) or flag(r"(?:espresso|kaffee|haus|bio)?(?:mischung|blend)|mélange|miscela|assemblage|mezcla|ensamble", text[:600])
    if blend_word and not cs:
        tc = countries(text[:2500])
        if tc:
            cs, oraw, conf["origin"] = tc, "(text)", "baja"
    # macro-regions named next to (or instead of) countries: "Brésil – Amérique Centrale – Afrique", "Herkunft: Mittel- und Südamerika"
    if kv.get("origin"):
        csrc = kv["origin"]
    elif cs and oraw and oraw.startswith("(text"):
        first = cs[0][0]
        csrc = next((l for l in text[:2500].split("\n") if any(rx.search(l) for rx, en, _ in COUNTRY_RE if en == first)), "")
    else:
        csrc = name
    conts = continents(csrc)
    if conts and not cs:
        oraw, conf["origin"] = csrc[:200], "media" if kv.get("origin") else "baja"
    pct_blend = flag(r"\d+\s?%\s?arabica\W{1,8}\d+\s?%\s?robusta|\d+\s?%\s?robusta\W{1,8}\d+\s?%\s?arabica", text[:3000])
    blendish = blend_word or pct_blend or (flag(r"arabica", text[:3000]) and flag(r"(?<!ohne\s)(?<!sans\s)(?<!no\s)robusta", text[:3000]))
    if blendish and len(cs) <= 1 and not kv.get("origin"):
        # blend components named in the sentences that describe the blend ("Robusta aus Uganda und Arabica aus Brasilien")
        sents = " ".join(s for s in re.split(r"(?<=[.!?])\s+|\n", text[:3000])
                         if re.search(r"mischung|blend|miscela|mélange|assemblage|rohkaffee|arabica|robusta|herkunft|origin|mezcla|origen", s, re.I))
        extra = [c for c in countries(sents) if c not in cs]
        if extra:
            cs = (cs + extra)[:8]
            oraw, conf["origin"] = (oraw or "") + " + (blend description)", "baja"
        if not cs and not conts:
            conts = continents(sents)
            if conts:
                oraw, conf["origin"] = "(blend description)", "baja"
    n_or = len(cs) + len(conts)
    is_blend = "blend" if (blend_word or n_or > 1 or pct_blend) else ("single origin" if n_or == 1 and cs else None)
    # ---------- species (Arabica / Robusta)
    sp = [n for rx, n in [(r"arabica|arábica", "arabica"), (r"robusta|canephora|conilon", "robusta"), (r"liberica", "liberica"),
                          (r"excelsa", "excelsa")] if flag(rx, name + "\n" + text[:3000])]
    if "robusta" in sp and flag(r"(?:ohne|sans|senza|no|without|frei\s?von|kein(?:e|en)?)\s?(?:\w+[\s-]){0,2}robusta", name + "\n" + text[:3000]) \
            and not flag(r"\d+\s?%\s?robusta", text[:3000]):
        sp.remove("robusta")
    # ---------- varieties / process / altitude
    vsrc = kv.get("variety") or ""
    vs = varieties(vsrc) if vsrc else []
    conf["variety"] = "alta" if vs else None
    if not vs:
        # free text: only near a variety keyword (avoids "Moka-Kanne", "Java", "Kent"... false positives)
        win = " ".join(re.findall(r"(?:variet|varietà|sorte|cultivar|varietal|variedad)[^\n]{0,140}", text[:4000], re.I))
        vs = [v for v in varieties(name) if v not in ("Mokka", "Java", "Kent", "Tabi", "Pluma Hidalgo", "Mejorado")] or (varieties(win) if not blend_word else [])
        conf["variety"] = "media" if vs else None
        if not vs and is_blend == "single origin":
            vs = varieties_free(text[:3000])
            conf["variety"] = "baja" if vs else None
    # species are recorded in `species`, not as a variety
    vs = [v for v in vs if v not in ("Robusta (C. canephora)", "Liberica", "Excelsa")]
    if not vs:
        conf["variety"] = None
    psrc = kv.get("process") or ""
    ps = list(dict.fromkeys(processes(name) + (processes(psrc) if psrc else [])))
    conf["process"] = "alta" if ps else None
    if not ps:
        ps = processes(name) or processes_free(text[:3000])
        conf["process"] = "media" if ps else None
    kalt = kv.get("altitude", "")
    kalt_v = altitude(kalt) or (altitude(kalt + " m") if kalt and not re.search(r"[a-z]{3,}", kalt, re.I) else None)
    alt = kalt_v or altitude(text[:4000])
    conf["altitude"] = ("alta" if kalt_v else "media") if alt else None
    sc = score(kv.get("score", "") and ("score " + kv["score"])) or score(full)
    notes_raw = kv.get("notes")
    conf["notes"] = "alta" if notes_raw else None
    if not notes_raw:
        m = re.search(r"(?:noten von|notes? of|notes? de|notes? d['’]|note di|aromen von|schmeckt nach|tastes? (?:like|of)|"
                      r"notas (?:de|a)|recuerdos? (?:de|a)|sabor(?:es)? (?:a|de)|matices de|we taste|flavors? of|"
                      r"(?:geschmäcker|geschmack|aromen|aromas?|töne[n]?|nuancen)\s+(?:nach|von|of))\s*([^.\n]{3,150})", text, re.I)
        notes_raw = m.group(1) if m else None
        conf["notes"] = "media" if notes_raw else None
    if not notes_raw:
        # whole description is a short descriptor list ("dark chocolate, prune jam, full body")
        body = text.strip()
        if 0 < len(body) <= 120 and body.count(",") + body.count("&") >= 1 and "\n" not in body and not re.search(r"\d", body) \
                and name[:15].lower() not in body.lower() and S.name[:8].lower() not in body.lower():
            notes_raw, conf["notes"] = body, "baja"
    tl = tasting(notes_raw)
    roast_raw = kv.get("roast")
    rl = roast_level(roast_raw) if roast_raw else None
    conf["roast"] = "alta" if rl else None
    if not rl:
        m = re.search(r"((?:sehr\s|extra\s)?(?<![a-zäöü])(?:mittel[\s-]?(?:dunk|hel)\w*|hell|helle[rn]?|mittel|mittlere[rn]?|dunkel|dunkle[rn]?|light|medium|dark|claire?|moyenne?|"
                      r"fonc[ée]e?|chiar[ao]|scur[ao]|medi[ao]|clar[oa]|oscur[oa])(?![a-zäöü])(?:\s?(?:bis|to|à|a|-|–)\s?(?:hel\w*|mittl?\w*|dunk\w*|light|medium|dark|moyen\w*|fonc\w*|medi[oa]|clar[oa]|oscur[oa]))?)"
                      r"[^.\n]{0,25}?(?:röstgrad|röstung|geröstet|roast(?:ed)?|torréfaction|torréfié|tostatura|tostato)", full, re.I)
        if m:
            roast_raw, rl, conf["roast"] = m.group(0), roast_level(m.group(1)), "media"
    if not rl:   # word after the keyword: "Torréfaction légère", "Roast: light", "Röstung mittel"
        for m in re.finditer(r"(?<![a-zäöü])(?:röstgrad|röstung|roast(?:ing)?(?:\s?level|\s?degree)?|torréfaction|tostatura|tueste|nivel\s?de\s?tueste|tosti[oó]n)\s?:?\s"
                             r"((?:sehr\s|extra\s|very\s)?[a-zäöüéèà]+(?:\s(?:bis|to|à)\s[a-zäöüéèà]+)?)(?![a-zäöüéèà])", full, re.I):
            if roast_level(m.group(1)):
                roast_raw, rl, conf["roast"] = m.group(0), roast_level(m.group(1)), "media"
                break
    use_src = name + " " + (kv.get("use") or "")
    use_prod = intended_use(name) or intended_use(kv.get("use", ""))
    if not use_prod:
        m = re.search(r"(?:ideal|perfekt|perfect|geeignet|idéal|parfait|ideale|adatto|empfohlen|recommended|great as|"
                      r"eignet sich|convient|recomendado|perfecto|excelente|great|best)\w*\s(?:for|für|pour|per|as|als|à|para|como|en)?[^.]{0,120}", text[:3000], re.I)
        if m and intended_use(m.group(0)):
            use_src, use_prod = m.group(0), intended_use(m.group(0))
    # ---------- other flags
    decaf = True if flag(r"decaf|entkoffeiniert|koffeinfrei|décaféiné|decaffeinato|déca(?![a-z])|deka(?![a-z])|dek(?![a-z])|descafeinado|sin\s?cafe[ií]na", name + "\n" + text[:1500]) else None
    decaf_method = None
    if decaf:
        for rx, n in [(r"swiss\s?water", "Swiss Water"), (r"mountain\s?water|agua\s?de\s?monta[ñn]a|descafeinado\s?mexicano|descamex", "Mountain Water"),
                      (r"zuckerrohr|sugar\s?cane|sugarcane|canne\s?à\s?sucre|ethyl\s?acetat|\bEA\b|ca[ñn]a\s?de\s?az[uú]car|acetato\s?de\s?etilo", "sugarcane / ethyl acetate"),
                      (r"\bco2\b|kohlendioxid|supercritical", "CO2"), (r"wasser|water|eau|acqua", "water process (unspecified)"),
                      (r"methylen|dichlormethan|\bmc\b", "methylene chloride")]:
            if flag(rx, full):
                decaf_method = n
                break
    org = []
    for rx, n in [(r"bio\s?suisse|knospe|bourgeon", "Bio Suisse"), (r"eu[\s-]?bio|eu[\s-]?organic|eu[\s-]?öko|bio\s?eu|ch[\s-]?bio[\s-]?\d", "EU organic / CH-BIO"),
                  (r"usda|ccof|oregon\s?tilth|\bqai\b|certified\s?organic", "USDA organic"), (r"demeter", "Demeter"), (r"naturland", "Naturland"),
                  (r"certimex|sagarpa|senasica|org[aá]nico\s?m[eé]xico|organico\s?mexico", "MX organic (Certimex / SAGARPA)"),
                  (r"(?<![a-z])(?:bio|organic|biologique|biologico|biologisch|ökologisch|org[aá]nic[oa]s?)(?![a-z])", "organic (unspecified)")]:
        if flag(rx, name + " " + text[:5000] + " " + it.get("tags", "")):
            org.append(n)
    if len(org) > 1 and "organic (unspecified)" in org:
        org.remove("organic (unspecified)")
    certs = [n for rx, n in [(r"bird\s?friendly|smithsonian", "Bird Friendly"), (r"utz", "UTZ"), (r"(?<![a-z])4c(?![a-z])", "4C"),
                             (r"b[\s-]?corp", "B Corp"), (r"c\.?a\.?f\.?e\.?\s?practices", "C.A.F.E. Practices"),
                             (r"climate[\s-]?neutral|klimaneutral|carbono\s?neutral|carbon[\s-]?neutral", "climate neutral (claim)"),
                             (r"smbc|bird[\s-]?friendly", "Bird Friendly"), (r"fair\s?for\s?life", "Fair for Life"),
                             (r"cafe\s?de\s?sombra|shade[\s-]?grown", "shade-grown (claim)"),
                             (r"(?<![a-z])women[\s-]?produced|(?<![a-z])iwca|producido\s?por\s?mujeres", "women-produced (claim)")] if flag(rx, full)]
    certs = list(dict.fromkeys(certs))
    fair = True if flag(r"fair\s?trade|fairtrade|max\s?havelaar|commerce\s?équitable|equo\s?solidale|comercio\s?justo|fair\s?trade\s?usa|spp|s[ií]mbolo\s?de\s?peque[ñn]os", full) else None
    rfa = True if flag(r"rainforest", full) else None
    direct = True if flag(r"direct[\s-]?trade|direkt(?:er)?[\s-]?handel|direktimport|direct\s?import|commerce\s?direct|"
                          r"relationship\s?coffee|direkt\s?vom\s?(?:produzent|bauer|farmer)|achat\s?direct|direkt\s?gehandelt|"
                          r"comercio\s?directo|relaci[oó]n\s?directa|directo\s?(?:del|con\s?el)\s?productor|direct\s?relationship|sourced\s?directly", full) else None
    fob = re.search(r"(?:fob|farm[\s-]?gate|preis\s?an\s?(?:den\s)?(?:produzent|bauer)|paid\s?to\s?(?:the\s)?(?:producer|farmer)|"
                    r"pagado\s?al\s?productor|precio\s?(?:pagado\s?)?al\s?productor)[^0-9$]{0,30}"
                    r"((?:usd|us\$|\$|mxn|chf|eur|€)?\s?\d+(?:[.,]\d+)?\s?(?:usd|us\$|\$|mxn|chf|eur|€)?\s?(?:/|per|pro|por)\s?(?:kg|lb|pound|libra))", full, re.I)
    importer = kv.get("importer")
    if not importer:
        m = re.search(r"(algrano|nordic\s?approach|coffee\s?quest|falcon|cafe\s?imports|mercanta|sucafina|volcafe|trabocca|"
                      r"raw\s?material|covoya|caravela|primavera|osito|royal\s?coffee|belco|wakefield|langer|touton|"
                      r"interamerican|inter\s?american|semeia|mvuno|crop\s?to\s?cup|ally\s?coffee|condesa|sustainable\s?harvest|"
                      r"bero|cafe\s?export|coffee\s?collective|azahar|nobletree|tropiq)", full, re.I)
        importer = m.group(1) if m else None
    coe = flag(r"cup\s?of\s?excellence|\bcoe\b|best\s?of\s?panama|award|auszeichnung|prämiert|médaille|medaglia|gewinner|winner|"
               r"championship|meisterschaft|taza\s?de\s?excelencia|premio|premiad[oa]|ganador|campeonato|good\s?food\s?award", full)
    coe_detail = None
    if coe:
        m = re.search(r"[^.\n]{0,60}(?:cup\s?of\s?excellence|\bcoe\b|best\s?of\s?panama|award|auszeichnung|prämiert|médaille|"
                      r"medaglia|gewinner|winner|championship|meisterschaft|taza\s?de\s?excelencia|premio|premiad[oa]|ganador|campeonato)[^.\n]{0,60}", full, re.I)
        coe_detail = m.group(0).strip() if m else None
    lot = None
    for rx, n in [(r"competition|wettbewerb|compétition|competizione|competencia", "competition lot"), (r"nano[\s-]?lot|nanolot|nano[\s-]?lote", "nanolot"),
                  (r"micro[\s-]?lot|mikro[\s-]?lot|microlot|micro[\s-]?lotto|mikrolot|micro[\s-]?lote", "microlot")]:
        if flag(rx, full):
            lot = n
            break
    pack = [n for rx, n in [(r"ventil|valve|valvola|v[aá]lvula", "one-way valve"), (r"kompostierbar|compostable|compostabile|biodegradable", "compostable"),
                            (r"rezyklierbar|recycelbar|recyclable|riciclabile|recycl|reciclable", "recyclable"),
                            (r"(?<![a-z])dose(?![a-z])|\btin\b|boîte|barattolo", "tin"), (r"glas(?![a-z])|\bjar\b|bocal|vasetto", "glass jar"),
                            (r"mehrweg|nachfüll|refill|recharge|ricarica", "refill / reusable"),
                            (r"zip|wiederverschliessbar|wiederverschließbar|resealable|refermable|richiudibile|resellable", "resealable")] if flag(rx, text)]
    roast_decl = re.search(r"(?:geröstet in|roasted in|torréfié à|torréfié en|tostato a|tostato in|tostado en|roasted fresh in)\s+([A-ZÄÖÜÁÉÍÓÚ][\wäöüéèáíóúñ\-]+(?:\s[A-ZÄÖÜÁÉÍÓÚ][\wäöüéèáíóúñ\-]+)?)", text)
    acid = kv.get("acidity"); body = kv.get("body"); sweet = kv.get("sweetness")
    region = kv.get("region"); farm = kv.get("farm"); producer = kv.get("producer"); coop = kv.get("cooperative")
    if not farm:
        m = re.search(r"\b((?:finca|fazenda|hacienda|estate|farm|ferme|domaine|station de lavage|washing station|waschstation|rancho|beneficio)\s+[A-ZÁÉÍÓÚ][\w'’\-]+(?:\s[A-ZÁÉÍÓÚ][\w'’\-]+){0,2})", name + "\n" + text[:3000])
        if m:
            farm = m.group(1); conf["farm"] = "media"
    else:
        conf["farm"] = "alta"
    harvest = kv.get("harvest")
    if harvest:
        m = re.search(r"(20[12]\d(?:\s?[/-]\s?(?:20)?[12]\d)?)", harvest)
        harvest_n = m.group(1) if m else None
    else:
        m = re.search(r"(?:ernte|harvest|crop|récolte|raccolto|cosecha)\s*(?:\w+\s){0,2}(20[12]\d(?:\s?[/-]\s?(?:20)?[12]\d)?)", full, re.I)
        harvest, harvest_n = (m.group(0), m.group(1)) if m else (None, None)
    roaster = S.name
    if S.type == "tienda" and it.get("vendor"):
        roaster = it["vendor"]
    lt = lang_of(text)
    lang = it.get("lang") or (lt if lt != "NA" else S.language_of_site)

    # ---------- formats (variants)
    groups = {}
    for v in it["variants"]:
        otext = " ".join(f"{k} {val}" for k, val in (v.get("options") or {}).items()) + " " + (v.get("title") or "")
        if re.search(r"(?<![\d.,])(?:[1-3]?\d)\s?(?:g|gr|gramm|gramos)(?![a-z])|sample|probe(?![a-z])|muster|échantillon|campione|muestra", otext, re.I):
            continue  # tasting samples (< 40 g) are not a sale format
        w, wraw = weight_g(otext)
        wconf = "alta"
        if not w:
            # bare number in a weight-type option ("Gewicht: 250", "Weight: 1")
            for k, val in (v.get("options") or {}).items():
                m = re.match(r"^\s*(\d+(?:[.,]\d+)?)\s*$", str(val or ""))
                if m and re.search(r"gewicht|weight|poids|peso|menge|size|gr[öo]sse|quantit|inhalt|packung|format|taille|presentaci|tama[ñn]o|contenido|cantidad", str(k), re.I):
                    x = num(m.group(1))
                    ku = re.search(r"\b(kg|g|gr|gramos|lbs?|oz)\b", str(k), re.I)
                    if ku:   # unit in the option name: "Weight (oz)", "Peso (g)"
                        u = ku.group(1).lower()
                        g = x * 1000 if u == "kg" else x * 453.592 if u.startswith("lb") else x * 28.3495 if u == "oz" else x
                    elif man.get("market_country") == "US" and x and x <= 5:
                        g = None   # bare "2" in a US shop may be lb or kg: not imputed
                    else:
                        g = x * 1000 if x and x <= 5 else x
                    if g and 40 <= g <= 10000:
                        w, wraw = round(g), f"{k}: {val}"
                        break
        if not w:
            w, wraw = weight_g(name)
        if not w:
            # from the description, ignoring shipping sentences ("1 kg Packungen ... versenden wir per Paket")
            src = kv.get("weight", "") or "\n".join(
                s for s in re.split(r"(?<=[.!?])\s+|\n", text[:1500])
                if not re.search(r"versand|versenden|shipping|livraison|spedizion|porto|paket|kaffeebrief|ab\s\d+\s?kg|gratis", s, re.I))
            w, wraw = weight_g(src)
            wconf = "media"
        if not w and v.get("grams") and 100 <= v["grams"] <= 5000 and (v["grams"] % 50 == 0 or v["grams"] in (113, 227, 283, 340, 454, 680, 907, 1134, 2268)):
            # Shopify 'grams' is the merchant's shipping weight: only trusted when it is a usual net pack size
            w, wraw, wconf = v["grams"], f"shopify grams field: {v['grams']}", "baja"
        if w and w > 10000:
            continue  # bulk / wholesale sack variant (> 10 kg) is not a retail format (same cap as CH)
        is_sub = bool(SUB_RX.search(otext))
        grind = ("ground" if re.search(GRIND_RX[0], otext, re.I) and not re.search(GRIND_RX[1], otext, re.I)
                 else "whole bean" if re.search(GRIND_RX[1], otext, re.I) else None)
        use_v = intended_use(otext)
        key = (w, use_v)
        g = groups.setdefault(key, {"variants": [], "grinds": set(), "sub_prices": []})
        if grind:
            g["grinds"].add(grind)
        if is_sub:
            if v.get("price") is not None:
                g["sub_prices"].append(v["price"])
            g.setdefault("sub_only", True)
        else:
            g["sub_only"] = False
            g["variants"].append((v, wraw, wconf, otext))
            if v.get("subscription_price") is not None:
                g["sub_prices"].append(v["subscription_price"])
    all_grinds = set().union(*[g["grinds"] for g in groups.values()]) if groups else set()
    grind_opts = ("whole bean; ground" if len(all_grinds) == 2 else next(iter(all_grinds)) if all_grinds else None)
    if not grind_opts:
        if flag(r"gemahlen|moulu|macinato|ground|mahlgrad", text[:3000]) and flag(r"bohne|grains?|whole\s?bean|chicchi", text[:3000]):
            grind_opts = "whole bean; ground (from text)"
    out = []
    for (w, use_v), g in groups.items():
        if not g["variants"]:
            continue
        # one row per format (grind variants of the same weight collapse): representative = variant with the
        # most frequent price (guards against single mis-entered variants); ties -> whole-bean / first listed
        from collections import Counter
        pc = Counter(x[0].get("price") for x in g["variants"] if x[0].get("price") is not None)
        modal = pc.most_common(1)[0][0] if pc else None
        cand = [x for x in g["variants"] if x[0].get("price") == modal] or g["variants"]
        cand.sort(key=lambda x: 0 if re.search(GRIND_RX[1], x[3], re.I) else 1)
        v, wraw, wconf, otext = cand[0]
        price = v.get("price")
        if price is not None and price <= 0:
            price = None   # 0.00 = placeholder of a sold-out / unpriced item, not a price
        cur = CURRENCY_OVERRIDE.get(sid) or v.get("currency") or LOCAL_CUR.get(man.get("market_country"), "NA")
        chf_rate, usd_rate, fx_date = fx(cur, date_scraped)
        conv = (lambda x: round(x * chf_rate, 4) if x is not None and chf_rate else None)
        price_chf = conv(price)
        on_sale = (v.get("compare_at") or 0) > (price or 0) if price is not None else None
        sub_local = min(g["sub_prices"]) if g["sub_prices"] else None
        stock = v.get("available")
        if any(x[0].get("available") for x in g["variants"]):
            stock = True
        out.append({
            "product_id": it["product_id"], "variant_id": v.get("variant_id"), "seller_id": sid,
            "seller_name": S.name, "seller_type": S.type, "product_name": name, "variant_title": (v.get("title") or "")[:120],
            "url": it["url"], "date_scraped": date_scraped, "source_method": it["source"],
            "price_chf": price_chf, "price_original": price, "currency_original": cur or "NA",
            "weight_g": w, "weight_raw": wraw, "weight_g_confidence": wconf if w else None,
            "price_per_kg_chf": round(price_chf / w * 1000, 2) if price_chf and w else None,
            "on_sale": on_sale, "regular_price_chf": conv(v.get("compare_at")) if on_sale else None,
            "subscription_price_chf": conv(sub_local),
            "_regular_price_local": v.get("compare_at") if on_sale else None, "_subscription_price_local": sub_local,
            "_fx_chf": chf_rate, "_fx_usd": usd_rate, "_fx_date": fx_date,
            "in_stock": stock,
            "origin_country": "; ".join([c[0] for c in cs] + conts) or None, "origin_iso3": "; ".join(c[1] for c in cs) or None,
            "origin_country_raw": oraw if (cs or conts) else kv.get("origin"), "origin_country_confidence": conf.get("origin"),
            "origin_region": region, "origin_farm_or_station": farm, "producer_name": producer, "cooperative": coop,
            "is_blend": is_blend, "blend_countries": "; ".join([c[0] for c in cs] + conts) if is_blend == "blend" and (cs or conts) else None,
            "n_origins": n_or if n_or else None,
            "species": "; ".join(sp) or None,
            "variety": "; ".join(vs) or None, "variety_raw": kv.get("variety"), "variety_confidence": conf.get("variety"),
            "process": "; ".join(ps) or None, "process_raw": kv.get("process"), "process_confidence": conf.get("process"),
            "altitude_min_m": alt[0] if alt else None, "altitude_max_m": alt[1] if alt else None,
            "altitude_mean_m": alt[2] if alt else None, "altitude_raw": alt[3] if alt else kv.get("altitude"),
            "altitude_confidence": conf.get("altitude"),
            "harvest_year": harvest_n, "harvest_raw": harvest, "lot_type": lot,
            "cupping_score": sc[0] if sc else None, "cupping_score_raw": sc[1] if sc else kv.get("score"),
            "score_source": score_source(sc[1] + " " + full[:3000]) if sc else None,
            "tasting_notes": notes_raw, "tasting_notes_list": "; ".join(tl) or None, "n_tasting_notes": len(tl) if tl else None,
            "tasting_notes_confidence": conf.get("notes"),
            "coe_or_award": coe, "coe_or_award_detail": coe_detail,
            "roast_level": rl, "roast_level_raw": roast_raw, "roast_level_confidence": conf.get("roast"),
            "intended_use": use_v or use_prod, "intended_use_raw": (otext if use_v else use_src)[:120] if (use_v or use_prod) else None,
            "acidity_raw": acid, "body_raw": body, "sweetness_raw": sweet,
            "decaf": decaf, "decaf_method": decaf_method,
            "organic": "; ".join(org) or None, "fairtrade": fair, "rainforest_alliance": rfa,
            "other_certifications": "; ".join(certs) or None, "direct_trade": direct,
            "price_paid_to_producer_raw": fob.group(0) if fob else None, "importer": importer,
            "roast_city": S.city, "roast_canton": S.canton,
            "roast_location_declared": roast_decl.group(1) if roast_decl else None,
            "roaster_name": roaster, "grind_options": grind_opts,
            "packaging_info": "; ".join(pack) or None, "language_of_page": lang,
            "extraction_overall_confidence": "baja" if lowc else "alta" if "API" in man.get("method", "") or "Squarespace" in it["source"] else "media",
            "raw_file": f"raw/{sid}/{it['file']}", "market_country": man.get("market_country"),
            "raw_text": (name + "\n" + text)[:12000],
        })
    if not out and it["variants"] == []:
        pass
    return out


if __name__ == "__main__":
    rows, excluded, counts = build_rows()
    df = pd.DataFrame(rows)
    # booleans -> TRUE/FALSE, missing -> NA
    df.to_csv(OUT / "coffees_extract.csv", index=False, encoding="utf-8", na_rep="NA")
    pd.DataFrame(excluded).to_csv(OUT / "excluded_products.csv", index=False, encoding="utf-8", na_rep="NA")
    pd.DataFrame(counts).to_csv(OUT / "extract_counts.csv", index=False, encoding="utf-8")
    print(len(df), "coffee rows;", df.product_id.nunique() if len(df) else 0, "products;", len(excluded), "excluded items")
