"""Manual QC record: three random samples of 30 products checked by hand against the stored product page text
(raw/<seller>/...) and, where needed, the raw HTML. Round 1 = qc_sample_30_round1.csv (random_state=42, first
extraction); round 2 = qc_sample_30_round2.csv (random_state=2026, after the round-1 fixes); round 3 =
qc_sample_30_round3.csv (random_state=2026 on the data after the round-2 fixes).

Status per variable:  ok = correct (incl. correctly NA)   wrong = value contradicts the page
                      missed = NA although the page states it   partial = some components missing/extra
                      n.v. = not verifiable from the stored page   - = product out of scope (not evaluated)
`fixed` says whether the error is corrected in the delivered coffees.csv (re-checked after the last extraction).
Writes output/qc_manual_review.csv and output/qc_error_rates.csv."""
import pandas as pd
from common import OUT

V = ["in_scope", "price", "weight", "origin", "is_blend", "variety", "process", "altitude", "tasting_notes", "roast_level",
     "intended_use", "species", "decaf", "organic", "cupping_score"]
OKS = dict.fromkeys(V[1:], "ok")


def rec(rnd, qid, sid, name, in_scope="yes", note="", fixed="", **st):
    s = dict(OKS)
    if in_scope != "yes":
        s = dict.fromkeys(V[1:], "-")
    s.update(st)
    return {"round": rnd, "qc_id": qid, "seller_id": sid, "product_name": name, "in_scope": in_scope, **s,
            "comment": note, "fixed_in_final_data": fixed}


R = [
    # ------------------------------------------------------------------ round 1 (first extraction)
    rec(1, 1, 105, "Coffee blend “Wiener”", process="wrong", roast_level="missed", intended_use="missed", cupping_score="n.v.",
        note="'honey' taken from free text; 'Roasting degree: medium' and 'ideal for filter / French press / automatic' missed", fixed="yes"),
    rec(1, 2, 88, "Bustine monodose caffè liofilizzato", "no (instant sticks)", "instant coffee kept as coffee", "yes"),
    rec(1, 3, 54, "Tipico", origin="partial", is_blend="wrong", tasting_notes="wrong", cupping_score="n.v.",
        note="'Brésil – Amérique Centrale – Afrique', 80/20 Arabica/Robusta read as single origin Brazil; phrase kept as note", fixed="yes"),
    rec(1, 4, 49, "Amore Kaffee", process="wrong", tasting_notes="missed", cupping_score="n.v.",
        note="'honey' was a tasting note; notes only in running text", fixed="process yes; notes no"),
    rec(1, 5, 75, "Royal Arabica", process="wrong", tasting_notes="missed", roast_level="missed", cupping_score="n.v.",
        note="'Tannenhonig' -> honey process; 'mittlere Röstung', 'Gaumen:' not parsed", fixed="yes"),
    rec(1, 6, 80, "Costa Rica La Loma", roast_level="missed", cupping_score="n.v.", note="'mittlere bis helle Röstung' missed", fixed="yes"),
    rec(1, 7, 105, "Curry Annapurna 50g", "no (spice)", "spice blend kept (category 'Spice blends' matched 'blend')", "yes"),
    rec(1, 8, 66, "Sidamo (Single Origin)", variety="missed", roast_level="missed", intended_use="missed", cupping_score="n.v.",
        note="'Arabica (Heirloom)', 'Cinnamon' roast, 'Filterkaffee | French Press' missed", fixed="yes"),
    rec(1, 9, 111, "Keza", variety="missed", tasting_notes="missed", cupping_score="n.v.",
        note="'Red Bourbon' in running text; 'purple fruit and raisin notes'", fixed="variety yes; notes no"),
    rec(1, 10, 54, "Bio Monsoon Malabar", cupping_score="n.v."),
    rec(1, 11, 105, "Bockshornklee bio 80g", "no (spice)", "", "yes"),
    rec(1, 12, 27, "Mischung No. 3 Directtrade im Mehrweggebinde", weight="n.v.", cupping_score="n.v.",
        note="bulk bucket with deposit; net weight not in stored text"),
    rec(1, 13, 57, "Pastilles de nettoyage 2 phases", "no (cleaning tablets)", "", "yes"),
    rec(1, 14, 44, "Honduras Capucas entkoffeiniert (Decaf) - Abo", cupping_score="n.v.",
        note="subscription version of a one-off product: now merged into subscription_price_chf", fixed="yes"),
    rec(1, 15, 105, "Kuna Rio Verde Esmeraldas organic 100%", "no (chocolate)", "", "yes"),
    rec(1, 16, 96, "Office Coffee", "no (choice of 3 coffees, unidentified)", "", "yes"),
    rec(1, 17, 105, "Chimichurri Mix organic 40g", "no (spice)", "", "yes"),
    rec(1, 18, 94, "Koffein Probepaket", "no (sample set of 5 coffees)", "", "yes"),
    rec(1, 19, 105, "Vanille Madagaskar bio", "no (spice)", "", "yes"),
    rec(1, 20, 140, "Leodan Bautista – El Caliche – Honduras Espresso", tasting_notes="wrong", roast_level="missed", cupping_score="n.v.",
        note="heading 'So schmeckt El Caliche' kept as note; 'mittlere bis dunklere Röstung'", fixed="yes"),
    rec(1, 21, 55, "Pérou - Finca La Chirimoya", variety="missed", roast_level="missed", cupping_score="n.v.",
        note="'Gesha (Geisha) lavé', 'Torréfaction légère'", fixed="yes"),
    rec(1, 22, 105, "Mokkabohnen 90g", "no (chocolate beans)", "", "yes"),
    rec(1, 23, 98, "Blue Skies", cupping_score="n.v."),
    rec(1, 24, 105, "Piquillo peppers smoked 255g", "no (vegetables)", "", "yes"),
    rec(1, 25, 135, "Miscela Suiso", cupping_score="n.v."),
    rec(1, 26, 19, "Robusta Rocket Kaffee Bohnen", variety="wrong", cupping_score="n.v.",
        note="species Robusta stored as a variety", fixed="yes"),
    rec(1, 27, 66, "Morgenrot (Premium Blend)", roast_level="missed", cupping_score="n.v.", note="'Full city'", fixed="yes"),
    rec(1, 28, 133, "Brazil Pedra Azul Bio Medium roast", weight="n.v.", cupping_score="n.v.",
        note="Squarespace variants give no weight; page text has none"),
    rec(1, 29, 36, "Guatemala La Senda Pache Champagne", variety="missed", cupping_score="n.v.", note="'CULTIVAR Pache' not in vocabulary", fixed="yes"),
    rec(1, 30, 15, "Helvetas Classico", origin="missed", cupping_score="n.v.", note="'Herkunft: Mittel- und Südamerika'", fixed="yes"),
    # ------------------------------------------------------------------ round 2 (after round-1 fixes)
    rec(2, 1, 88, "Exclusiv", weight="wrong", note="560 g = Shopify shipping weight, not stated on page", fixed="yes (now NA)"),
    rec(2, 2, 7, "Base Camp Espresso", tasting_notes="missed", note="description is only 'dark chocolate, prune jam, full body'", fixed="yes"),
    rec(2, 3, 45, "Hermano’s Strong Brew 250g", species="wrong", intended_use="missed",
        note="'ganz ohne Robusta' read as robusta; use only in running text", fixed="species yes; use no"),
    rec(2, 4, 69, "Mokka Orient", variety="wrong", process="partial", intended_use="missed",
        note="'Mokka' trade name as variety; 'Trockene Aufbereitung' missed; 'Geröstet für: Siebträger'", fixed="yes"),
    rec(2, 5, 106, "Espresso Bio im Grossbrief", origin="partial", variety="wrong",
        note="soft hyphens ('Indi­en', 'Bra­si­li­en') hid countries; 'Sorte: 25% Robusta' as variety", fixed="yes"),
    rec(2, 6, 2, "POTTKORN Hüftgold", "no (popcorn)", "", "yes"),
    rec(2, 7, 36, "Decaf Espresso"),
    rec(2, 8, 154, "Colombia Zarza Decaf", weight="missed", tasting_notes="partial",
        note="weight only in the page's embedded JSON; 'a creamy body' kept as note", fixed="yes"),
    rec(2, 9, 126, "Los Pirineos Konka", variety="missed", altitude="wrong", tasting_notes="missed", intended_use="missed",
        note="'1 500 mètres' read as 500 m", fixed="altitude, variety yes; notes, use no"),
    rec(2, 10, 45, "Äthiopien Yirgacheffe Light Roast", price="partial", note="1000 g variation price not returned by the Store API"),
    rec(2, 11, 68, "Uganda 100g", origin="partial", note="blend 'Robusta aus Uganda und Arabica aus Brasilien'", fixed="yes"),
    rec(2, 12, 99, "Cafiosa Amore Bohnen"),
    rec(2, 13, 154, "Apas FT Blend", weight="missed", tasting_notes="missed", fixed="weight yes; notes no"),
    rec(2, 14, 154, "Monte Albán Decaf", weight="missed", tasting_notes="missed", fixed="yes"),
    rec(2, 15, 88, "Caffè monorigine – Honduras", "no (Caffitaly capsules)", "", "yes"),
    rec(2, 16, 114, "BATAK LINTONG", roast_level="missed", note="'mittleren bis dunklen ... geröstet'", fixed="yes"),
    rec(2, 17, 96, "Anokha - Indien", altitude="missed", weight="n.v.", note="'Höhe m.ü.M.: 1'050 - 1'200'", fixed="yes"),
    rec(2, 18, 14, "Mexico (BIO)", tasting_notes="missed", note="'Haselnussnote im Abgang'"),
    rec(2, 19, 15, "Euro Bio Bravo Espresso Kaffee", tasting_notes="wrong", note="origin words kept as notes", fixed="yes"),
    rec(2, 20, 77, "Vulcano"),
    rec(2, 21, 7, "Colombia Decaf - espresso roast", tasting_notes="missed", fixed="yes"),
    rec(2, 22, 68, "Mexiko 500g", tasting_notes="wrong", note="'zurückhaltender Säure' kept as note", fixed="yes"),
    rec(2, 23, 2, "BULLS Blue Edition Bio"),
    rec(2, 24, 106, "Espresso (Café Noir)", origin="missed", variety="wrong", roast_level="missed",
        note="soft hyphens; '10% Robusta' as variety; 'Mitteldunkel'", fixed="yes"),
    rec(2, 25, 42, "AROMAWERK #001 im KAFFEE-ZYLINDER / M", weight="n.v.", note="catalogue tile only ('ab CHF 34')"),
    rec(2, 26, 65, "Brazil - Fairtrade", process="wrong", tasting_notes="missed", weight="n.v.",
        note="'au naturel' (style) read as natural process; 'notes d’amande douce et de nougat'", fixed="yes"),
    rec(2, 27, 110, "Janson Washed Geisha #232"),
    rec(2, 28, 56, "Blend 1 / Espresso / Bio"),
    rec(2, 29, 49, "Sunny Espresso"),
    rec(2, 30, 75, "Viva", origin="missed", note="'Rohkaffees aus Zentral- und Südamerika'", fixed="yes"),
    # ------------------------------------------------------------------ round 3 (after round-2 fixes = delivered rules)
    rec(3, 1, 42, "AROMAWERK #003 im KAFFEE-ZYLINDER / M", weight="n.v.", note="catalogue tile only ('ab CHF 40')"),
    rec(3, 2, 126, "Hambela", altitude="wrong", tasting_notes="partial", roast_level="missed", intended_use="missed",
        note="'entre 1 800 et 2 200 m' read as 2200; 'de nectarine'; 'Torréfié légèrement'; 'aussi bien en filtre qu’en espresso'",
        fixed="altitude, notes yes; roast, use no"),
    rec(3, 3, 106, "Crema Bio Fair im Grossbrief", origin="missed", note="origins only as adjectives ('Aromen Brasiliens, ... Indonesiens')"),
    rec(3, 4, 45, "Äthiopien Dimtu (B2BGK)"),
    rec(3, 5, 54, "333"),
    rec(3, 6, 102, "Ethiopia Miju Farm Filter Profile", process="missed", note="'dry-processed'", fixed="yes"),
    rec(3, 7, 45, "Crema Blend (B2BCaffetta)", origin="partial", note="'Mittel- & Südamerika, Afrika': Central America missed", fixed="yes"),
    rec(3, 8, 10, "El Botón - Kaffee für den Vollautomaten"),
    rec(3, 9, 103, "Ethiopia Lalessa", tasting_notes="missed", note="'Ananas, Brombeere und Datteln' in prose"),
    rec(3, 10, 2, "BULLS Red Bio Edition - Cafe Creme"),
    rec(3, 11, 106, "DECOFF Bio Fair im Grossbrief"),
    rec(3, 12, 45, "Brasil Matas De Minas (B2BGK)", note="15 varieties listed; the 8 in the vocabulary are extracted"),
    rec(3, 13, 2, "BULLS Black Edition - Espresso"),
    rec(3, 14, 97, "Finca Milan | Colombia", tasting_notes="missed", note="'Geschmacksnoten |' (pipe separator)", fixed="yes"),
    rec(3, 15, 102, "Honduras Aprolma Organic"),
    rec(3, 16, 143, "Banko Gotiti Lot #1", altitude="missed", note="'1950-2100 metres'", fixed="yes"),
    rec(3, 17, 76, "Aromatico Vollautomat"),
    rec(3, 18, 155, "ESPRESSO HAUSMISCHUNG (Stadtrösterei)"),
    rec(3, 19, 133, "Le Navigateur Bio", note="page text has no product information"),
    rec(3, 20, 99, "Amaretti Morbidi Classici", "no (biscuits)", "", "yes"),
    rec(3, 21, 75, "Napoli"),
    rec(3, 22, 61, "Espresso (Bivio)", process="partial", altitude="wrong",
        note="'unwashed' components missed; 1'769 m is the roastery altitude", fixed="yes"),
    rec(3, 23, 101, "Samba", process="missed", tasting_notes="missed", weight="n.v.",
        note="'natürlich verarbeiteten Bohnen'; notes in prose"),
    rec(3, 24, 121, "NATURAL clean 500g", "no (machine cleaner)", "", "yes"),
    rec(3, 25, 37, "India Kerehaklu", tasting_notes="missed", note="'red fruit notes' in prose"),
    rec(3, 26, 143, "Burtukaana Danche Lot #9"),
    rec(3, 27, 55, "Mexique - Décaféiné", tasting_notes="missed", note="'Rond, chocolaté'"),
    rec(3, 28, 48, "Typica Libre Microlot", roast_level="wrong", note="'Medium-Hell' read as light", fixed="yes"),
    rec(3, 29, 93, "Ticino (Radical Beans)", note="intended_use 'filter' comes from a grind variant (see limitations)"),
    rec(3, 30, 2, "Mocambo Suprema - Lungo", origin="partial", note="'Herkunft:' block lists Brazil, Costa Rica, India on separate lines"),
]
df = pd.DataFrame(R)
df.to_csv(OUT / "qc_manual_review.csv", index=False, encoding="utf-8")

rates = []
for rnd, g in df.groupby("round"):
    rates.append({"round": rnd, "variable": "in_scope (inclusion)", "n_checked": len(g),
                  "n_errors": int((g.in_scope != "yes").sum()), "n_wrong": int((g.in_scope != "yes").sum()), "n_missed": 0,
                  "error_rate_pct": round((g.in_scope != "yes").mean() * 100, 1)})
    g = g[g.in_scope == "yes"]
    for v in V[1:]:
        s = g[v]
        s = s[s != "n.v."]
        err = s.isin(["wrong", "missed", "partial"])
        rates.append({"round": rnd, "variable": v, "n_checked": len(s), "n_errors": int(err.sum()),
                      "n_wrong": int(s.isin(["wrong", "partial"]).sum()), "n_missed": int((s == "missed").sum()),
                      "error_rate_pct": round(err.mean() * 100, 1) if len(s) else None})
pd.DataFrame(rates).to_csv(OUT / "qc_error_rates.csv", index=False, encoding="utf-8")
print(pd.DataFrame(rates).pivot(index="variable", columns="round", values="error_rate_pct"))
