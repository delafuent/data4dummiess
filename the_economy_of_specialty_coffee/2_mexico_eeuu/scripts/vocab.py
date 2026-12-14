"""Normalisation dictionaries (DE/FR/IT/EN/ES -> English) used by 03_extract.py.
MX/US extension: Spanish & US-English terms added; Mexican producing regions map to Mexico; ambiguous Spanish
words removed from country patterns ("flores" = flowers, "Salvador"/"Guerrero"/"Hidalgo" = person names)."""
import re

COUNTRIES = [  # (regex of names in DE/FR/IT/EN/ES, English, ISO3)
    (r"äthiopien|ethiopia|éthiopie|ethiopie|etiopia|äthiopia|ethiopian|yirga\s?ch?effe|sidam[ao]|guji|limu|limmu|harrar|djimmah", "Ethiopia", "ETH"),
    (r"kenia|kenya|kenyan", "Kenya", "KEN"),
    (r"kolumbien|colombia|colombie|kolumbia|colombian", "Colombia", "COL"),
    (r"brasilien|brazil|brésil|bresil|brasile|brasil|brazilian", "Brazil", "BRA"),
    (r"guatemala", "Guatemala", "GTM"),
    (r"honduras", "Honduras", "HND"),
    (r"costa\s?rica", "Costa Rica", "CRI"),
    (r"panam[aá]", "Panama", "PAN"),
    (r"el\s?salvador|salvadoran", "El Salvador", "SLV"),
    (r"nicaragua", "Nicaragua", "NIC"),
    (r"(?<!new\s)(?:mexiko|mexico|méxico|mexique|messico|mexican[oa]?)|chiapas|veracruz|oaxaca|puebla|nayarit|coatepec|xalapa|huatusco|"
     r"soconusco|pluma\s?hidalgo|sierra\s?mazateca|cuetzalan|xilitla|tapachula|zongolica|ixhuat[lá]n|tlaltetela|costa\s?grande|atoyac|"
     r"jaltenango|la\s?concordia|motozintla|tacan[aá]|sierra\s?norte\s?de\s?puebla|cosautl[aá]n|teocelo|totutla|zozocolco", "Mexico", "MEX"),
    (r"peru|pérou|perou|perù", "Peru", "PER"),
    (r"bolivien|bolivia|bolivie", "Bolivia", "BOL"),
    (r"ecuador|équateur|equateur|galapagos", "Ecuador", "ECU"),
    (r"ruanda|rwanda", "Rwanda", "RWA"),
    (r"burundi", "Burundi", "BDI"),
    (r"uganda|ouganda", "Uganda", "UGA"),
    (r"tansania|tanzania|tanzanie", "Tanzania", "TZA"),
    (r"kongo|congo|rdc|drc|kivu", "DR Congo", "COD"),
    (r"malawi", "Malawi", "MWI"),
    (r"sambia|zambia|zambie", "Zambia", "ZMB"),
    (r"simbabwe|zimbabwe", "Zimbabwe", "ZWE"),
    (r"kamerun|cameroon|cameroun|camerun", "Cameroon", "CMR"),
    (r"madagaskar|madagascar", "Madagascar", "MDG"),
    (r"jemen|yemen|yémen", "Yemen", "YEM"),
    (r"indien|india|inde|monsooned|malabar|karnataka|chikmagalur", "India", "IND"),
    (r"indonesien|indonesia|indonésie|sumatra|sulawesi|java|bali|flores\s?(?:island|bajawa|indonesia)|bajawa|aceh|gayo|toraja", "Indonesia", "IDN"),
    (r"papua[\s-]?neuguinea|papua new guinea|papouasie|papua", "Papua New Guinea", "PNG"),
    (r"vietnam|viêt\s?nam", "Vietnam", "VNM"),
    (r"laos", "Laos", "LAO"),
    (r"thailand|thaïlande|tailandia", "Thailand", "THA"),
    (r"china|chine|cina|yunnan", "China", "CHN"),
    (r"myanmar|burma", "Myanmar", "MMR"),
    (r"osttimor|timor", "Timor-Leste", "TLS"),
    (r"philippinen|philippines|filippine", "Philippines", "PHL"),
    (r"nepal|népal", "Nepal", "NPL"),
    (r"taiwan", "Taiwan", "TWN"),
    (r"jamaika|(?<!de\s)jamaica|jamaïque|blue mountain", "Jamaica", "JAM"),
    (r"haiti|haïti", "Haiti", "HTI"),
    (r"dominikanische|dominican|dominicaine|dominicana", "Dominican Republic", "DOM"),
    (r"kuba|cuba", "Cuba", "CUB"),
    (r"puerto\s?rico", "Puerto Rico", "PRI"),
    (r"venezuela", "Venezuela", "VEN"),
    (r"hawaii|kona", "United States (Hawaii)", "USA"),
    (r"australien|australia|australie", "Australia", "AUS"),
    (r"guatemalan", "Guatemala", "GTM"), (r"hondure[ñn]o|honduran", "Honduras", "HND"), (r"et[ií]op[ií]a|etiope", "Ethiopia", "ETH"),
    (r"brasile[ñn]o|brasileiro", "Brazil", "BRA"), (r"per[uú]", "Peru", "PER"), (r"ruanda|rwandan", "Rwanda", "RWA"),
    (r"panama|panam[aá]", "Panama", "PAN"), (r"rep[uú]blica\s?dominicana", "Dominican Republic", "DOM"), (r"bur[uú]ndi", "Burundi", "BDI"),
    (r"st\.?\s?helena|sainte-hélène", "Saint Helena", "SHN"),
]
COUNTRY_RE = [(re.compile(r"(?<![a-zäöüéè])(?:" + p + r")(?![a-zäöüéè])", re.I), en, iso) for p, en, iso in COUNTRIES]

VARIETIES = [
    (r"pink\s?bourbon|bourbon\s?rosado|borb[oó]n\s?rosado", "Pink Bourbon"), (r"yellow\s?bourbon|bourbon\s?amarillo|bourbon\s?jaune|gelber\s?bourbon|borb[oó]n\s?amarillo", "Yellow Bourbon"),
    (r"red\s?bourbon|bourbon\s?rouge|roter\s?bourbon|borb[oó]n\s?rojo", "Red Bourbon"), (r"bourbon\s?pointu|laurina", "Bourbon Pointu/Laurina"),
    (r"bourbon|borb[oó]n", "Bourbon"), (r"caturra", "Caturra"), (r"catuca[ií]", "Catucai"), (r"(?<!c)catua[ií]", "Catuai"), (r"ethiosar", "Ethiosar"), (r"typica|tipica|típica", "Typica"),
    (r"ge[i]?sha", "Geisha/Gesha"), (r"sl[\s-]?28", "SL28"), (r"sl[\s-]?34", "SL34"), (r"sl[\s-]?14", "SL14"),
    (r"ruiru\s?11", "Ruiru 11"), (r"batian", "Batian"),
    (r"heirloom|landrace|indigenous|einheimische|autochton|74110|74112|74158|kurume|wolisho|dega|jarc", "Heirloom (Ethiopian landraces)"),
    (r"pache(?![a-z])", "Pache"), (r"wush[\s-]?wush", "Wush Wush"), (r"mibirizi", "Mibirizi"), (r"(?<![a-z])konka(?![a-z])", "Konka"), (r"(?<![a-z])jackson(?![a-z])", "Jackson"),
    (r"pacamara", "Pacamara"), (r"pacas", "Pacas"), (r"maragog[iy]pe", "Maragogype"), (r"mundo\s?novo", "Mundo Novo"),
    (r"castillo", "Castillo"), (r"variedad\s?colombia|var\.?\s?colombia", "Colombia (variety)"), (r"catimor", "Catimor"),
    (r"sarchimor", "Sarchimor"), (r"villa\s?sarchi", "Villa Sarchi"), (r"sidra", "Sidra"), (r"chiroso", "Chiroso"),
    (r"obat[aã]", "Obata"), (r"parainema", "Parainema"), (r"marsellesa", "Marsellesa"), (r"tabi(?![a-z])", "Tabi"),
    (r"arara", "Arara"), (r"top[aá]zio", "Topazio"), (r"(?<!c)icatu(?!a)", "Icatu"), (r"acai[aá]", "Acaia"), (r"kent(?![a-z])", "Kent"),
    (r"s\s?795", "S795"), (r"tekisic", "Tekisic"), (r"lempira", "Lempira"), (r"ihcafe\s?90", "IHCAFE 90"),
    (r"anacaf[eé]\s?14", "Anacafe 14"), (r"costa\s?rica\s?95", "Costa Rica 95"), (r"catigu[aá]", "Catigua"),
    (r"starmaya", "Starmaya"), (r"centroamericano|h1(?![0-9])", "Centroamericano (H1)"), (r"mokka|moka(?![a-z])", "Mokka"),
    (r"java(?![a-z])", "Java"), (r"garnica", "Garnica"), (r"oro\s?azteca", "Oro Azteca"), (r"mundo\s?maya", "Mundo Maya"),
    (r"pluma\s?hidalgo|(?<![a-z])pluma(?![a-z])", "Pluma Hidalgo"), (r"mejorado", "Mejorado"), (r"ombligon", "Ombligon"),
    (r"bourbon\s?aj[ií]|(?<![a-z])aj[ií](?![a-z])", "Bourbon Aji"), (r"papayo", "Papayo"), (r"marago(?![a-z])", "Marago"), (r"rume\s?sudan", "Rume Sudan"), (r"eugenioides", "Eugenioides"),
    (r"robusta|canephora|conilon", "Robusta (C. canephora)"), (r"liberica", "Liberica"), (r"excelsa", "Excelsa"),
]
VARIETY_RE = [(re.compile(r"(?<![a-z])(?:" + p + r")", re.I), n) for p, n in VARIETIES]

PROCESSES = [
    (r"carbonic|kohlens[äa]ure|macération carbonique|macerazione carbonica|maceraci[oó]n\s?carb[oó]nica|carb[oó]nic[oa]", "carbonic maceration"),
    (r"anaerob|anaérob|anaerobic|anaerobico|anaer[oó]bic[oa]", "anaerobic"),
    (r"thermal\s?shock|thermoschock|double\s?ferment|doppelt?\s?fermentiert|yeast|hefe|koji|infused|co-?ferment|"
     r"doppelte?\s?fermentation|lactic|laktisch|experimental|expérimental|sperimentale|extended\s?ferment|fermentation\s?longue|"
     r"doble\s?fermentaci[oó]n|fermentaci[oó]n\s?(?:extendida|prolongada|l[aá]ctica)|levadura|inoculad[oa]|inoculated|l[aá]ctic[oa]|experimental", "experimental"),
    (r"honey|honig|miel(?![a-z])|miele|pulped\s?natural", "honey"),
    (r"natural(?!ly)|(?<!au\s)natur(?:e|el|ell)?\b|naturale|trocken\s?aufbereitet|trockene[n]?\s?aufbereitung|unwashed|sun[\s-]?dried|dry[\s-]?process|voie\s?sèche|beneficio\s?seco|v[ií]a\s?seca", "natural"),
    (r"washed|gewaschen|lavé|lave(?![a-z])|lavato|nass\s?aufbereitet|wet\s?process|voie\s?humide|fully\s?washed|semi[\s-]?washed|lavad[oa](?![a-z])|semi[\s-]?lavad[oa]|beneficio\s?h[uú]medo|v[ií]a\s?h[uú]meda", "washed"),
    (r"wet[\s-]?hulled|giling\s?basah", "wet-hulled"),
    (r"monsoon", "monsooned"),
]
PROCESS_RE = [(re.compile(p, re.I), n) for p, n in PROCESSES]
# In free text "honey"/"Honig" is usually a tasting note: require process context there.
HONEY_FREE_RE = re.compile(r"honey[\s-]?(?:process|processed|prozess|aufbereit|verfahren|method|méthode|lavorazione|lot)|"
                           r"(?:red|yellow|black|white|golden?|rot|roter|gelb|gelber|schwarz|schwarzer)[\s-]?honey|"
                           r"(?:aufbereitung|process(?:ing)?|procédé|processo|traitement|verarbeitung)\W{0,6}(?:\w+\s){0,2}(?:honey|honig|miel|miele)(?![a-z])|"
                           r"pulped\s?natural|semi[\s-]?lavé|"
                           r"(?:proceso|beneficio|m[eé]todo)\W{0,6}(?:\w+\s){0,2}(?:honey|miel)(?![a-z])|honey\s?(?:rojo|amarillo|negro|blanco)|miel\s?(?:roja|amarilla|negra|blanca)", re.I)

# continents / macro-regions named as origin of a blend ("Brésil – Amérique Centrale – Afrique")
CONTINENTS = [
    (r"mittel-\s?(?:und|&)|zentral-\s?(?:und|&)|mittelamerika|zentralamerika|central\s?america|centro\s?am[eé]rica|am[eé]rique\s?centrale|america\s?centrale", "Central America (unspecified)"),
    (r"centroam[eé]rica|am[eé]rica\s?central", "Central America (unspecified)"),
    (r"südamerika|south\s?america|am[eé]rique\s?du\s?sud|sud\s?america|sudam[eé]rica", "South America (unspecified)"),
    (r"lateinamerika|latin\s?america|am[eé]rique\s?latine|america\s?latina|latinoam[eé]rica", "Latin America (unspecified)"),
    (r"afrika|africa|afrique", "Africa (unspecified)"),
    (r"asien|asia(?![a-z])|asie(?![a-z])", "Asia (unspecified)"),
]
# trailing (?![a-z]): "Centroamericano" is a variety, not a macro-region
CONTINENT_RE = [(re.compile(r"(?:" + p + r")(?![a-z])", re.I), n) for p, n in CONTINENTS]

NOTES = {  # descriptor (lowercase, DE/FR/IT/ES) -> English
    "dunkle schokolade": "dark chocolate", "zartbitterschokolade": "dark chocolate", "chocolat noir": "dark chocolate",
    "cioccolato fondente": "dark chocolate", "milchschokolade": "milk chocolate", "chocolat au lait": "milk chocolate",
    "cioccolato al latte": "milk chocolate", "schokolade": "chocolate", "chocolat": "chocolate", "cioccolato": "chocolate",
    "kakao": "cocoa", "cacao": "cocoa", "kakaonibs": "cocoa nibs", "karamell": "caramel", "caramello": "caramel",
    "haselnuss": "hazelnut", "haselnüsse": "hazelnut", "noisette": "hazelnut", "nocciola": "hazelnut",
    "mandel": "almond", "mandeln": "almond", "amande": "almond", "mandorla": "almond", "nuss": "nuts", "nüsse": "nuts",
    "noix": "walnut", "walnuss": "walnut", "pekannuss": "pecan", "erdnuss": "peanut", "honig": "honey", "miel": "honey",
    "miele": "honey", "zitrone": "lemon", "citron": "lemon", "limone": "lemon", "limette": "lime", "limetten": "lime",
    "arancia": "orange", "orangen": "orange", "blutorange": "blood orange", "mandarine": "tangerine", "mandarino": "tangerine",
    "pamplemousse": "grapefruit", "pompelmo": "grapefruit", "zitrus": "citrus", "zitrusfrüchte": "citrus", "agrumes": "citrus",
    "agrumi": "citrus", "beeren": "berries", "baies": "berries", "frutti di bosco": "berries", "waldbeeren": "berries",
    "rote beeren": "red berries", "fruits rouges": "red fruits", "frutti rossi": "red fruits", "erdbeere": "strawberry",
    "fraise": "strawberry", "fragola": "strawberry", "himbeere": "raspberry", "framboise": "raspberry", "lampone": "raspberry",
    "heidelbeere": "blueberry", "blaubeere": "blueberry", "myrtille": "blueberry", "mirtillo": "blueberry",
    "brombeere": "blackberry", "mûre": "blackberry", "mora": "blackberry", "kirsche": "cherry", "kirschen": "cherry",
    "cerise": "cherry", "ciliegia": "cherry", "johannisbeere": "currant", "schwarze johannisbeere": "blackcurrant",
    "cassis": "blackcurrant", "ribes": "currant", "cranberry": "cranberry", "preiselbeere": "lingonberry",
    "pfirsich": "peach", "pêche": "peach", "pesca": "peach", "aprikose": "apricot", "abricot": "apricot", "albicocca": "apricot",
    "nektarine": "nectarine", "pflaume": "plum", "zwetschge": "plum", "prune": "plum", "prugna": "plum",
    "apfel": "apple", "grüner apfel": "green apple", "pomme": "apple", "mela": "apple", "birne": "pear", "poire": "pear",
    "pera": "pear", "traube": "grape", "trauben": "grape", "raisin": "grape", "uva": "grape", "rosine": "raisin",
    "rosinen": "raisin", "dattel": "date", "datte": "date", "dattero": "date", "feige": "fig", "figue": "fig", "fico": "fig",
    "tropische früchte": "tropical fruit", "fruits tropicaux": "tropical fruit", "frutta tropicale": "tropical fruit",
    "mangue": "mango", "ananas": "pineapple", "maracuja": "passion fruit", "passionsfrucht": "passion fruit",
    "fruit de la passion": "passion fruit", "frutto della passione": "passion fruit", "banane": "banana",
    "kokosnuss": "coconut", "noix de coco": "coconut", "cocco": "coconut", "melone": "melon", "wassermelone": "watermelon",
    "papaya": "papaya", "litschi": "lychee", "lychee": "lychee", "guave": "guava", "jasmin": "jasmine", "gelsomino": "jasmine",
    "blumig": "floral", "floreale": "floral", "blüten": "floral", "fleurs": "floral", "rosen": "rose", "bergamotte": "bergamot",
    "bergamote": "bergamot", "bergamotto": "bergamot", "vanille": "vanilla", "vaniglia": "vanilla", "zimt": "cinnamon",
    "cannelle": "cinnamon", "cannella": "cinnamon", "gewürze": "spices", "gewürzig": "spicy", "épices": "spices",
    "épicé": "spicy", "spezie": "spices", "speziato": "spicy", "nelke": "clove", "kardamom": "cardamom", "pfeffer": "pepper",
    "rohrzucker": "cane sugar", "brauner zucker": "brown sugar", "cassonade": "brown sugar", "sucre de canne": "cane sugar",
    "zucchero di canna": "cane sugar", "melasse": "molasses", "ahornsirup": "maple syrup", "sirop d'érable": "maple syrup",
    "tee": "tea", "thé": "tea", "tè": "tea", "schwarztee": "black tea", "thé noir": "black tea", "grüntee": "green tea",
    "wein": "winey", "vin": "winey", "vino": "winey", "rotwein": "red wine", "vin rouge": "red wine", "tabak": "tobacco",
    "tabac": "tobacco", "holz": "woody", "holzig": "woody", "boisé": "woody", "getreide": "cereal", "céréales": "cereal",
    "keks": "biscuit", "biscuit": "biscuit", "biscotto": "biscuit", "marzipan": "marzipan", "massepain": "marzipan",
    "marzapane": "marzipan", "nougat": "nougat", "torrone": "nougat", "toffee": "toffee", "butter": "butter",
    "beurre": "butter", "burro": "butter", "sahnig": "creamy", "cremig": "creamy", "crémeux": "creamy", "cremoso": "creamy",
    "rhabarber": "rhubarb", "hibiskus": "hibiscus", "lavendel": "lavender", "lavande": "lavender", "rum": "rum",
    "whisky": "whisky", "likör": "liqueur", "sirup": "syrup", "gebrannte mandeln": "roasted almonds", "praline": "praline",
    "praliné": "praline", "brownie": "brownie", "malz": "malt", "malt": "malt", "lakritz": "licorice", "réglisse": "licorice",
    "liquirizia": "licorice", "ingwer": "ginger", "gingembre": "ginger", "zenzero": "ginger", "orangenblüte": "orange blossom",
    "fleur d'oranger": "orange blossom", "zitronengras": "lemongrass", "kräuter": "herbal", "kräuterig": "herbal",
    "erdig": "earthy", "terreux": "earthy", "süss": "sweet", "süß": "sweet", "doux": "sweet", "dolce": "sweet",
    "fruchtig": "fruity", "fruité": "fruity", "fruttato": "fruity", "saftig": "juicy", "juteux": "juicy",
    "erdbeer": "strawberry", "erdbeeren": "strawberry", "steinfrucht": "stone fruit", "steinobst": "stone fruit",
    "trockenfrucht": "dried fruit", "trockenfrüchte": "dried fruit", "süssholz": "licorice", "dörrpflaume": "prune",
    "kandiszucker": "rock sugar", "sternanis": "star anise", "muskatnuss": "nutmeg", "mélasse": "molasses",
    "amande": "almond", "noci": "nuts", "nussig": "nutty", "nutty": "nutty", "schokoladig": "chocolatey",
    # Spanish
    "chocolate amargo": "dark chocolate", "chocolate oscuro": "dark chocolate", "chocolate negro": "dark chocolate",
    "chocolate con leche": "milk chocolate", "chocolate blanco": "white chocolate", "caramelo": "caramel", "piloncillo": "panela",
    "panela": "panela", "azúcar morena": "brown sugar", "azucar morena": "brown sugar", "azúcar mascabado": "brown sugar",
    "nuez": "walnut", "nueces": "nuts", "avellana": "hazelnut", "avellanas": "hazelnut", "almendra": "almond", "almendras": "almond",
    "cacahuate": "peanut", "frutos secos": "nuts", "naranja": "orange", "mandarina": "tangerine", "limón": "lemon", "limon": "lemon",
    "lima": "lime", "toronja": "grapefruit", "cítricos": "citrus", "citricos": "citrus", "cítrico": "citrus", "frutos rojos": "red fruits",
    "frutos del bosque": "berries", "fresa": "strawberry", "frambuesa": "raspberry", "mora azul": "blueberry", "arándano": "blueberry",
    "arándanos": "blueberry", "zarzamora": "blackberry", "cereza": "cherry", "durazno": "peach", "melocotón": "peach",
    "chabacano": "apricot", "albaricoque": "apricot", "ciruela": "plum", "ciruela pasa": "prune", "manzana": "apple",
    "manzana verde": "green apple", "pasas": "raisin", "uva pasa": "raisin", "dátil": "date", "higo": "fig",
    "frutas tropicales": "tropical fruit", "frutos tropicales": "tropical fruit", "piña": "pineapple", "maracuyá": "passion fruit",
    "plátano": "banana", "coco": "coconut", "melón": "melon", "sandía": "watermelon", "guayaba": "guava",
    "flor de jamaica": "hibiscus", "jamaica": "hibiscus", "flores": "floral", "flores blancas": "white flowers", "jazmín": "jasmine",
    "lavanda": "lavender", "vainilla": "vanilla", "canela": "cinnamon", "especias": "spices", "especiado": "spicy", "clavo": "clove",
    "cardamomo": "cardamom", "pimienta": "pepper", "jengibre": "ginger", "té negro": "black tea", "té verde": "green tea",
    "té": "tea", "vino tinto": "red wine", "tabaco": "tobacco", "madera": "woody", "cereales": "cereal", "galleta": "biscuit",
    "mazapán": "marzipan", "turrón": "nougat", "dulce de leche": "dulce de leche", "cajeta": "dulce de leche",
    "mantequilla": "butter", "regaliz": "licorice", "hierbas": "herbal", "herbal": "herbal", "terroso": "earthy",
    "dulce": "sweet", "afrutado": "fruity", "frutal": "fruity", "jugoso": "juicy", "fruta de hueso": "stone fruit",
    "frutos deshidratados": "dried fruit", "fruta seca": "dried fruit", "melaza": "molasses", "jarabe de maple": "maple syrup",
    "ron": "rum", "licor": "liqueur", "malta": "malt", "azahar": "orange blossom", "flor de azahar": "orange blossom",
    "bergamota": "bergamot", "té de limón": "lemongrass", "hierbabuena": "mint", "menta": "mint", "tamarindo": "tamarind",
    "lichi": "lychee", "nuez moscada": "nutmeg", "anís": "anise", "miel de abeja": "honey", "chocolate de mesa": "chocolate",
    "praliné": "praline", "pay de manzana": "apple pie", "pan dulce": "pastry", "ciruela roja": "red plum", "mora": "blackberry",
}
NOTE_KEYS = sorted(NOTES, key=len, reverse=True)

ROAST = [(r"hel\w*\s?(?:bis|to|-|–)\s?mittel|light\s?(?:to|-|–)\s?medium|clair\w*\s?(?:à|-)\s?moyen|"
          r"mittl?\w*\s?(?:bis|-|–)\s?hel|medium\s?(?:to|-|–)\s?light|moyen\w*\s?(?:à|-)\s?clair|medi[oa][\s-]?clar[oa]|clar[oa][\s-]?medi[oa]|medio[\s-]?bajo", "medium-light"),
         (r"mittl?\w*\s?(?:bis|-|–)\s?dunk|medium\s?(?:to|-|–)\s?dark|moyen\w*\s?(?:à|-)\s?fonc|full\s?city|vienn|medi[oa][\s-]?oscur[oa]|medio[\s-]?alto", "medium-dark"),
         (r"sehr\s?hel|very\s?light|extra\s?light|nordic|cinnamon|new\s?england|light\s?city", "light"),
         (r"mittel[\s-]?hel|medium[\s-]?(?:light|hel)|hell[\s-]?mittel", "medium-light"),
         (r"mittel[\s-]?dunk|medium[\s-]?dark", "medium-dark"),
         (r"hell(?![a-z])|helle[rnms]?(?![a-z])|light(?![a-z])|claire|clair(?![a-z])|l[ée]g[eè]re?(?![a-z])|chiar[ao]|blond|clar[oa](?![a-z])", "light"),
         (r"mittel(?![a-z])|mittlere[rnms]?(?![a-z])|medium(?![a-z])|moyen(?:ne)?|medi[ao](?![a-z])|city(?![a-z])", "medium"),
         (r"dunk(?:el|le)|dark(?![a-z])|fonc[ée]|scur[ao]|italian|french\s?roast|forte|oscur[oa]|(?<![a-z])alto(?![a-z])", "dark")]
ROAST_RE = [(re.compile(p, re.I), n) for p, n in ROAST]

# product exclusion categories (checked on product name / type / tags first)
EXCLUDE_RULES = [
    ("capsules", r"kapsel|capsul|capsule|c[aá]psula|nespresso|pods?(?![a-z])|cialde|pad(?:s)?(?![a-z])|k-?cups?"),
    ("green coffee", r"roh[\s-]?kaffee|rohkaffee|green\s?coffee|grüne?r?\s?kaffee|café\s?vert|caffè\s?verde|ungeröstet|unroasted|caf[eé]\s?verde|grano\s?verde|green\s?beans?|sin\s?tostar"),
    ("drip bags", r"drip[\s-]?bags?|dripbag|filterbeutel|coffee\s?bags?|kaffeebeutel|sachets?\s?filtre|steep|brew\s?bags?|single\s?serve|bolsitas?|filtrantes?|sobres?\s?(?:de\s?)?caf"),
    ("cold brew / RTD", r"cold[\s-]?brew|ready[\s-]?to[\s-]?drink|eiskaffee|iced\s?coffee|flasche|bottle|dose\s?\d|canette|concentrat|konzentrat|concentrado|nitro|lata(?![a-z])|botella|\d+\s?ml(?![a-z])|\d+\s?cl(?![a-z])"),
    ("gift box / mixed set", r"geschenk|gift|coffret|cadeau|regalo|probier|probe[\s-]?paket|probepaket|sample\s?(?:pack|set|box)|office\s?coffee|büro[\s-]?kaffee|welcome\s?pack|\d+\s?days\s?of|\d+\s?caf[eé]s(?![a-z])|tasting\s?(?:box|set|kit|pack)|discovery|entdecker|sampler|variety\s?pack|flight(?![a-z])|collection(?![a-z])|colecci[oó]n|kit(?![a-z])|caja(?![a-z])|regalo|paquete\s?(?:de\s?)?(?:degustaci|muestra|regalo|\d+\s?caf)|muestras?(?![a-z])|degustaci[oó]n|explorer\s?pack|degustations?|set(?![a-z])|bundle|trio|duo(?![a-z])|kennenlern|adventskalender|advent|calendar|kalender|box(?![a-z])"),
    ("subscription without identified coffee", r"abo(?:nnement)?(?![a-z])|subscription|abonnement|abbonamento|überraschung|surprise|sorpresa|roaster'?s\s?choice|suscripci[oó]n|coffee\s?club|club\s?de\s?caf|membership"),
    ("voucher", r"gutschein|voucher|gift\s?card|bon\s?cadeau|carte\s?cadeau|buono|e-?gift|gift\s?certificate|tarjeta\s?de\s?regalo|certificado\s?de\s?regalo"),
    ("instant / soluble", r"instant|löslich|soluble|solubile|liofilizzat|lyophilis|gefriergetrocknet|freeze[\s-]?dried|instant[aá]neo"),
    ("accessories / non-coffee", r"tasse|becher|mug|cup(?![a-z\s]*(?:of excellence|profile|score))|glas(?![a-z])|filterpapier|filter\s?paper|papierfilter|"
     r"mühle|grinder|moulin|macinino|v60|chemex|aeropress|kalita|origami|dripper|kanne|kettle|bouilloire|waage|scale|"
     r"tamper|siebträger|portafilter|maschine|machine|macchina|t-?shirt|hoodie|cap(?![a-z])|mütze|tote|tasche|sticker|"
     r"kurs|course|workshop|cours(?![a-z])|seminar|barista\s?training|schulung|tee(?![a-z])|thé|tea(?![a-z])|schokolade(?![a-z\s]*note)|"
     r"chocolate\s?bar|sirup|syrup|reinig|cleaning|entkalk|descal|milch|milk(?![a-z\s]*chocolate)|zucker|biscotti|"
     r"buch|book|livre|poster|karte(?![a-z])|french\s?press|moka\s?pot|bialetti|thermos|vorratsdose|"
     r"canister|airscape|kaffeedose|filter(?:halter|holder)|ersatzteil|spare|dichtung|gasket|"
     r"pflanze(?![a-z])|plant(?![a-z])|blütenhonig|olivenöl|wein(?![a-z])|ticket|event|spende|donation|"
     r"trinkgeld|tip(?![a-z])|versand|shipping|porto|pfand|deposit|"
     r"taza|tazas|termo|tarro|vaso|cafetera|molino|molinillo|b[aá]scula|filtros?\s?de\s?papel|prensa|jarra|tetera|hervidor|"
     r"playera|camiseta|sudadera|gorra|calcoman|libro|curso|taller|clase(?![a-z])|tote|sticker|shirt|hat(?![a-z])|beanie|socks|"
     r"apron|delantal|pin(?![a-z])|patch|tumbler|enamel|filters(?![a-z])|brewer|decanter|server(?![a-z])|jab[oó]n|cerveza|"
     r"jarabe|galletas?|merch|gear|equipment|accessor|accesorio|chocolate\s?de\s?mesa|tableta|envío|env[ií]o|"
     r"wall\s?mug|mugs?(?![a-z])|bruer|melodrip|utensilio|water\s?for\s?coffee|third\s?wave\s?water|agua\s?para\s?caf|pasaporte|"
     r"c[oó]mo\s?tostar|gu[ií]a|manual(?![a-z])|revista|magazine|leche\s?de|l\*che|oat\s?milk|grupos?(?![a-z])|refacci[oó]n|"
     r"donaci[oó]n\s?(?:de|para)|cupping\s?class|clase\s?de|catación\s?(?:en\s?l[ií]nea|virtual)|"
     r"guide(?![a-z])|notebook|journal|book(?![a-z])|bomb[oó]n(?:es)?|combo(?![a-z])|roast\s?beef|dulces|chocolates|"
     r"postcard|print(?![a-z])|ornament|gift\s?wrap|tasting\s?wheel|flavou?r\s?wheel"),
]
EXCLUDE_RE = [(n, re.compile(r"(?<![a-zäöü])(?:" + p + ")", re.I)) for n, p in EXCLUDE_RULES]

# Strong non-coffee words that also appear inside German compounds (Holzkapseln, Kaffeemühle, Wasserkocher...).
# Checked anywhere in the product name, no word boundary, and never overridden.
HARD_EXCLUDE = [
    ("capsules", re.compile(r"kapsel|capsul|cialde|e\.?s\.?e\.?|kaffeepads|(?<![a-z])pads?(?![a-z])|nespresso", re.I)),
    ("not coffee (other product)", re.compile(r"kakao|cacao|(?<![a-z])nibs|schoggi|(?<![a-z])schokolade(?![a-z])|(?<![a-z])chocolat(?:e)?(?![a-z\s]*(?:notes|blend|roast))|pralin|biscotti|guetzli|(?<![a-z])gin(?![a-z])|likör|liqueur|popcorn|seife|savon|soap", re.I)),
    ("green coffee", re.compile(r"rohkaffee|roh-kaffee|green\s?coffee|café\s?vert|caffè\s?verde|ungeröstet", re.I)),
    ("drip bags", re.compile(r"drip[\s-]?bag|dripbag|filterbeutel|kaffeebeutel|coffee\s?bags", re.I)),
    ("accessories / non-coffee", re.compile(
        r"mühle|grinder|moulin|macinino|maschine|machine(?!a)|macchina|kocher|kettle|bouilloire|waage|scale(?![a-z])|"
        r"tamper|tasse(?![a-z]*n?\s?(?:profil|test))|becher|(?<![a-z])mug(?![a-z])|filterpapier|papierfilter|filter\s?paper|filtertüte|"
        r"wasserfilter|filter\s?tab|filterpatrone|filterhalter|filteraufsatz|korb-?filter|kanne|dripper|aeropress|chemex|"
        r"(?<![a-z])v60(?![a-z\s]*(?:blend|roast|röst))|(?<![a-z])siebe?(?![a-z])|duschsieb|bürste|(?<![a-z])brush|reiniger|cleaner|"
        r"entkalk|ersatz|dichtung|schlauch|verbinder|dosier|thermometer|(?<![a-z])timer|karaffe|carafe|postkarte|postcard|"
        r"musette|t-?shirt|hoodie|pullover|mietgerät|(?<![a-z])kurs(?![a-z])|workshop|seminar|gutschein|voucher|gift\s?card|"
        r"cascara|kaffeekirsche|coffee\s?cherry|coffeecherry|elixir|kombucha|(?<![a-z])tee(?![a-z])|earl\s?grey|chai(?![a-z])|"
        r"breakfast\s?tea|english\s?breakfast|englisch\s?breakfast|schlüsselanhänger|zuckerbeutel|zucker(?![a-z]*rohr)|"
        r"fruchtschale|knock\s?box|abklopf|milchkänn|pitcher|latte\s?art|griff(?![a-z])|tablett|tray(?![a-z])|"
        r"handmühle|siebträger(?:griff|halter|bodenlos)|bodenlos|portafilter|messbecher|subscale|lanzenreiniger|"
        r"espressokanne|moka[\s-]?kanne|french\s?press|thermos|vorratsdose|kaffeedose|canister|airscape|vakuum|"
        r"(?<![a-z])(?:jura|impressa|giga\s?\d|ena\s?\d|marzocco|rocket\s?(?:appartamento|giotto|mozzafiato|r\s?\d|espresso)|lelit|ecm|profitec|ascaso|bezzera|rancilio|gaggia|"
        r"de.?longhi|krups|siemens|eureka|mignon|mazzer|baratza|comandante|timemore|fellow|hario|kinto|acaia|brewista|bialetti|"
        r"moccamaster|unica|niche\s?(?:zero|duo)|df64|wilfa|graef|ninja|bodum|melitta\s?(?:aroma|filter|porzellan)|macap|fiorenzato|anfim|"
        r"mahlk[oö]nig|ditting|victoria\s?arduino|nuova\s?simonelli|simonelli|la\s?pavoni|olympia|quick\s?mill|izzo|bezzera|"
        r"puck\s?screen|wdt|knockbox|nespresso|dolce\s?gusto|tassimo|senseo)(?![a-z])|"
        r"nettoyage|détartr|pastille|(?<![a-z])clean(?:er)?(?![a-z])|(?<![a-z])amaretti(?![a-z])|kekse|cookies|^\s*kaffee-?zylinder|(?<![a-z])chili(?![a-z])|(?<![a-z])ají(?![a-z])|brita|aquagusto|(?<![a-z])lupin|kaffeetafel|coffee\s?bar(?![a-z])|coffeebar|aufstrich|"
        r"(?<![a-z])spread(?![a-z])|(?<![a-z])drops(?![a-z])|kaffeeblätter|coffee\s?leaves|coffee\s?leaf|émulsionneur|lattiera|milchaufschäumer|aufschäumer|(?<![a-z])sucre(?![a-z])|bâtonnets|erdnüsse|(?<![a-z])nüsse|"
        r"konfitüre|(?<![a-z])jam(?![a-z])|confiture|senf|moutarde|(?<![a-z])mehl(?![a-z])|zopfmehl|olive|(?<![a-z])pasta(?![a-z])|"
        r"penne|spaghetti|risotto|(?<![a-z])reis(?![a-z])|essig|vinaigre|(?<![a-z])öl(?![a-z])|(?<![a-z])huile|crème\s|stengeli|"
        r"(?<![a-z])wein(?![a-z])|prosecco|grappa|(?<![a-z])bier(?![a-z])|salami|käse|fromage|gewürz|épice|(?<![a-z])salz(?![a-z])|"
        r"pfeffer(?![a-z]*minz)|minze|menthe|kräutertee|tisane|rooibos|matcha|sencha|bancha|darjeeling|assam|"
        r"teedose|teekanne|teefilter|teebeutel|untersetzer|rührstäbchen|löffel|cuill|serviette|kerze|candle|"
        r"flower|blume|(?<![a-z])aroma\s?[–-]|(?<![a-z])(?:tea|thé|tè|oolong|pu-?erh|sencha|genmaicha|white\s?tea|green\s?tea|black\s?tea)(?![a-z])|"
        r"silver\s?needle|dragon\s?(?:phoenix|pearl|well)|gefriergetrocknet|freeze[\s-]?dried|himbeeren|tazz[ae]|tazzone|contenitore|"
        r"lupinen|zichorie|chicorée|chicory|cicoria|getreidekaffee|malzkaffee|mit\s?zusatz|esperienza|experience|erlebnis|"
        r"brunch|führung|(?<![a-z])tour(?![a-z])|laflor|pinsel|\(test\)|(?<![a-z])testprodukt|(?<![a-z])test\s?product|(?<![a-z])(?:rice|reis|flour|oatmeal|haferflocken|flocken|flockenmischung|nüssli|nuts|peanuts?|erdnuss\w*|cashew\w*|mandeln|almonds|pistazien|pistachio\w*|chips|seeds|kerne|kürbis\w*|sesam|quinoa|linsen|lentils|dörr\w*|dried\s?(?:fruit|mango|banana|apple)|trockenfr\w*|bananen\w*|banana|ananas\w*|pineapple|papaya\w*|melonen\w*|mango(?:s|streifen)?|aprikosen|apricots|datteln|dates|feigen|figs|rosinen|raisins|cranberries|ingwerstäbchen|stängel|kokos\w*|coconut|zucker\w*|honig|honey\s?jar|sirup|müesli|granola|cracker|biscuits?|cookies?|guetzli|nougat|marzipan|bonbons?|caramels?|lakritz\w*|gummi\w*|risotto|polenta|couscous|bulgur|stärke|starch|backpulver)(?![a-z])|(?<!\d)[5-9]\d\s?%(?!\s?(?:arabica|robusta))|franke|occasion|(?<![a-z])miete(?![a-z])|leasing", re.I)),
]

# shop categories that are clearly not roasted coffee (checked on the product type / category string when it has no coffee word)
NONCOFFEE_CATEGORY = re.compile(
    r"gewürz|spice|épice|spezie|sauce|saucen|schokolade|chocolat|cioccolat|honig|honey|miel(?![a-z])|(?<![a-z])tee(?![a-z])|"
    r"(?<![a-z])tea(?![a-z])|(?<![a-z])thé(?![a-z])|tisane|kräuter|herbs|salz|(?<![a-z])salt(?![a-z])|backzutat|baking|dekoration|"
    r"konserve|conserve|antipasti|süsse\s?spezialit|sweet\s?special|salzige|salty|nougat|aufstrich|spread|confiserie|"
    r"entretien|nettoyage|reinigung|pflegeprodukt|cleaning|zucker|sugar|(?<![a-z])öl(?![a-z])|olive|essig|vinegar|pasta|"
    r"(?<![a-z])reis(?![a-z])|rice|getränk(?!.*kaffee)|wein(?![a-z])|spirituosen|spirits|sirup|syrup|snacks?(?![a-z])|"
    r"geschirr|tableware|textil|merch|bücher|books|legume|hülsenfr|dried\s?fruit|gedörrt|(?<![a-z])nüsse|(?<![a-z])nuts|"
    r"kernels|teigwaren|konfitür|jam(?![a-z])|pastry|gebäck|konfekt|confectioner|bonbons", re.I)
CATEGORY_COFFEE_WORD = re.compile(r"kaffee|coffee|caf[eé]s?(?![a-z])|caff[eè]|espresso|röst|roast|torréf|tostat|"
                                  r"single\s?origin|filter(?![a-z]*(?:papier|paper))|kafi|kaffi|grano|tostado|blends?(?![a-z])", re.I)

COFFEE_SIGNAL = re.compile(r"kaffee|kafi(?![a-z]*bar)|kaffi|coffee|caf[eé](?![a-z]*\s?(?:bar|shop))|caff[eè]|espresso|filter|bohnen|beans|grains|chicchi|"
                           r"blend|mischung|mélange|miscela|single\s?origin|röst|roast|torréf|tostat|arabica|"
                           r"\bsidra\b|geisha|gesha|grano|tostado|tueste|microlote|micro[\s-]?lot|whole\s?bean", re.I)
