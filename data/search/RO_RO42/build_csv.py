"""Write data/search/RO_RO42.csv for Romania Vest (NUTS 2 RO42).

Sources read (full URLs in data/search/RO_RO42_README.md):
  * Arad county water master plan, rev. 2023 (adiac-arad.com, MP-2023.pdf)
  * DSP Timis, county drinking-water report 2024 (docx, ZAP table + source type)
  * DSP Timis, county drinking-water report 2021 (15 large ZAPs with source and locality list)
  * Aquatim SA, annual report 2024 (Timișoara 61.78% surface; rest of the area mostly boreholes)
  * ABA Banat, water-quality synthesis 2025 (32 public intakes in the Banat, with operator and place)
  * CJ Hunedoara, PATJ 2025, vol. "Infrastructurile tehnice majore" (Apa Prod systems and their sources)
  * Apa Serv Valea Jiului, management plan 2022-2026 (9 surface + 5 underground sources)

Run: python data/search/RO_RO42/build_csv.py
"""
import csv
import unicodedata

import pandas as pd

MUN = "data/search/RO_RO42/municipalities.csv"
OUT = "data/search/RO_RO42.csv"

ARAD_MP = "https://adiac-arad.com/wp-content/uploads/2023/05/MP-2023.pdf"
T_DSP24 = ("https://dsptimis.ro/public/data_files/media/raport-sanatate-populatie/2025/"
           "202502271106-Raport%20apa%20potabila%20jud%20Timis%202024-27-02-2025.docx")
T_DSP21 = ("https://www.dsptimis.ro/info-publice-articole/data_files/content/files/"
           "raport-apa-potabila-2021-02-03-2022.pdf")
AQUATIM = "https://www.aquatim.ro/media/1933/raport-anual-2024_ro.pdf"
ABA = ("http://banat.rowater.ro/wp-content/uploads/2026/07/"
       "Sinteza-privind-protectia-calitatii-apelor-in-Spatiul-Hidrografic-BANAT-2025.pdf")
HD_PATJ = ("https://www.cjhunedoara.ro/documente/2025/Urbanism/PATJ%202025/"
           "1.d.%20SF%20Infrastructurile%20tehnice%20majore-2025.pdf")
ASVJ = "https://asvj.ro/fisiere/plan-management-2022-2026.pdf"

HEADER = ["country", "lau_id", "municipality", "population", "current_category",
          "current_value_type", "found_category", "confidence", "evidence",
          "source_name", "source_url", "year", "status", "notes"]


def norm(s):
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.replace("ş", "s").replace("ţ", "t").replace("ş", "s")
    for p in ("Municipiul ", "Oraş ", "Oras "):
        if s.startswith(p):
            s = s[len(p):]
    return s.strip().lower()


rows = {}

# ---------------------------------------------------------------- Arad
AD_ARAD = ("The Arad county water master plan (2023) states that the county's public supply is "
           "mostly groundwater — \"Alimentarea cu apă a populației județului Arad este asigurată în "
           "majoritate din subteran\" (\"the water supply of the population of Arad county is ensured "
           "in the majority from underground\") — and that the county has only four surface intakes "
           "for public supply (\"Exista 4 captari din ape de suprafata pentru alimentarea populației: "
           "Sebiș, raul Dezna; Hălmăgel, Valea Sarbilor; Căsoaia\").")
AD_ARAD_SYS = ("The Arad zonal system abstracts groundwater: \"Frontul de Captare Nord Arad, care "
               "captează apă subterană de medie adâncime prin cele 105 foraje existente\" (\"the Arad "
               "Nord capture field, which takes medium-depth groundwater through the 105 existing "
               "boreholes\"), and the master plan states the county's supply is mostly groundwater.")

# Arad: LAUs on the Arad zonal system (groundwater, 105 boreholes)
arad_zonal = ["Arad", "Fântânele", "Frumuşeni", "Şofronea", "Curtici", "Dorobanţi", "Macea",
              "Livada", "Zimandu Nou", "Şimand", "Sântana", "Olari", "Vladimirescu",
              "Zădăreni", "Ghioroc", "Covăsinţ", "Păuliş", "Iratoşu"]
# Arad: microsystems whose own description names boreholes
arad_own_gw = {
    "Secusigiu": "\"Sursa de apă este reprezentată de 6 foraje\" (\"the source is 6 boreholes\"), of which 4 in use.",
    "Şagu": "\"Sursa de apa o constituie cele 2 foraje de mare adâncime H=95 m\" (\"the source is the 2 deep boreholes, 95 m\").",
    "Oraş Chişineu-Criş": "\"Sursa de apa pentru zona de deservire Chișineu Criș include 9 foraje de mare adâncime\" (9 deep boreholes).",
    "Mişca": "\"Sat Vânători: captare 2 foraje\" (the Vânători capture is 2 boreholes).",
    "Oraş Pecica": "\"Sursa de apă este sursa subterană şi este compusă din 5 puțuri de medie adâncime (100 m)\" (5 medium-depth wells).",
    "Oraş Lipova": "\"Sursa de apă o constituie Frontul de captare al localităţii Lipova și include 10 foraje de mică adâncime\" (10 shallow boreholes).",
    "Oraş Nădlac": "\"Sursa de alimentare cu apă a microsistemului Nădlac o constituie apa subterană de medie adâncime, captată prin 10 puțuri forate la 100 m -120 m\" (10 boreholes).",
    "Vinga": "\"Captarea apei subterane de medie adâncime, se face prin 2 foraje\" (2 boreholes).",
    "Moneasa": "\"Captarea apei din sursa de mare adâncime se face dintr-un foraj de 498 m adâncime\" plus the Grota spring (\"Captarea apei din izvor subteran\").",
    "Dezna": "The Moneasa microsystem, which serves Dezna, takes \"apă din sursa de mare adâncime\" from a 498 m borehole and from the Grota spring.",
}
# Arad: surface-water exceptions
arad_surface = {
    "Oraş Sebiş": ("The Sebiș microsystem abstracts surface water: \"Sursa de apa pentru zona de "
                   "deservire Sebiș include o captare din râul Valea Deznei\" (\"the source for the "
                   "Sebiș service area is an intake on the Valea Deznei river\"); the county master "
                   "plan lists Sebiș (Dezna river) among its four surface intakes.",
                   "The same system also has a borehole at Prunișor and a stream intake at Nădălbești; "
                   "the town itself is supplied from the Dezna intake."),
    "Hălmăgel": ("The county master plan lists Hălmăgel among the four surface intakes for public "
                 "supply: \"Hălmăgel, Valea Sarbilor\" (\"Hălmăgel, the Sărbilor valley\").",
                 "Commune-level: the Hălmăgel microsystem also serves Hălmagiu, Vârfurile and the "
                 "villages around it."),
    "Hălmagiu": ("Hălmagiu is on the Hălmăgel microsystem, whose source the county master plan lists "
                 "as surface water: \"Hălmăgel, Valea Sarbilor\".",
                 "utility-level: the commune is named among the localities of the Hălmăgel system; its "
                 "own intake is not described."),
    "Vârfurile": ("Vârfurile is on the Hălmăgel microsystem, whose source the county master plan lists "
                  "as surface water: \"Hălmăgel, Valea Sarbilor\".",
                  "utility-level: named among the localities served by the Hălmăgel system."),
}

# ---------------------------------------------------------------- Timiș
T_DSP24_TXT = ("The Timiș county drinking-water report for 2024 names supply zone \"ZAP_{zap}\" and gives "
               "its source as deep groundwater: \"ZAP afectat: ZAP_{zap} … sursa de apa: profunzime\" "
               "(\"affected zone ZAP_{zap} … water source: deep groundwater\").")
TIMIS_GW = {
    # ZAP name in the report -> (LAU name, extra note)
    "Giarmata": ("Giarmata", ""),
    "Banloc": ("Banloc", ""),
    "Beba Veche": ("Beba Veche", ""),
    "Bethausen": ("Bethausen", ""),
    "Checea": ("Checea", ""),
    "Ciacova": ("Ciacova", ""),
    "Comlosu Mic": ("Comloşu Mare", "the zone is the village Comloșu Mic, part of Comloșu Mare commune"),
    "Costeiu": ("Coşteiu", "the report spells the zone \"Costeiu\""),
    "Darova": ("Darova", ""),
    "Faget": ("Oraş Făget", ""),
    "Ghilad": ("Ghilad", ""),
    "Giera": ("Giera", ""),
    "Grabat": ("Jamu Mare", "the zone is the village Grabaț, part of Jamu Mare commune"),
    "Jebel": ("Jebel", ""),
    "Lenauheim": ("Lenauheim", ""),
    "Livezile": ("Livezile", ""),
    "Lugojel": ("Coşteiu", "the zone is the village Lugojel, part of Coșteiu commune"),
    "Ohaba Lunga": ("Ohaba Lungă", ""),
    "Otelec": ("Otelec", ""),
    "Parta": ("Parta", ""),
    "Peciu Nou": ("Peciu Nou", ""),
    "Periam": ("Periam", ""),
    "Teremia Mare": ("Teremia Mare", ""),
    "Tomnatic": ("Tomnatic", ""),
    "Traian Vuia": ("Traian Vuia", ""),
    "Uivar": ("Uivar", ""),
    "Valcani": ("Valcani", ""),
    "Voiteg": ("Voiteg", ""),
    "Valea Lunga Romana": ("Coşteiu", "the zone is the village Valea Lungă Română, part of Coșteiu commune"),
}
TIMIS_ZAP_GW_LARGE = {  # from the 2021 report, 15 large zones: name -> (LAU, quote)
    "Oraş Sânnicolau Mare": "\"Sursa de apă: profunzime; Numele sursei: 9 foraje\" (9 boreholes).",
    "Oraş Jimbolia": "\"Sursa de apă: profunzime; Numele sursei: 9 foraje\" (9 boreholes).",
    "Oraş Buziaş": "\"Sursa de apă: profunzime; Numele sursei: 7 foraje\" (7 boreholes).",
    "Oraş Deta": "\"Sursa de apă: profunzime; Numele sursei: 5 foraje\" (5 boreholes).",
    "Oraş Recaş": "\"Sursa de apă: profunzime; Numele sursei: 5 foraje\" (5 boreholes).",
    "Oraş Gătaia": "\"Sursa de apă: profunzime; Numele sursei: 6 foraje\" (6 boreholes).",
    "Giarmata": "\"Sursa de apă: profunzime; Numele sursei: 6 foraje\" (6 boreholes).",
    "Dumbrăviţa": "\"Sursa de apă: adâncime - 14 foraje profunzime\" (14 deep boreholes).",
}

# ---------------------------------------------------------------- Caraș-Severin
ABA_TXT = ("The Banat water administration's 2025 synthesis describes the public water intake of "
           "\"{name}\" as \"{typ}\" (surface water) and names \"{op}\" as the operator ({yr}).")
ABACARAS = [
    # LAU, intake name, type quote, operator quote
    ("Oraş Anina", "Acumulare Buhui (priză potabilizare Anina)", "captare din sursă de suprafaţă",
     "AQUACARAŞ SA – Exploatare Anina"),
    ("Răcăşdia", "Pârâul Ciclova (priză potabilizare Răcăşdia și Vraniuț)", "captare de suprafaţă",
     "Comuna Răcăşdia"),
    ("Ciudanoviţa", "Pârâul Jitin (priză potabilizare Ciudanovița)", "captare de suprafaţă",
     "Comuna Ciudanovița"),
    ("Goruia", "Pârâul Goruia (priză potabilizare Goruia)", "captare de suprafaţă", "Comuna Goruia"),
    ("Oraş Băile Herculane", "Acumulare Herculane (priză potabilizare Băile Herculane)",
     "captare de suprafaţă", "S.C. AQUACARAŞ SA Exploatarea Băile Herculane"),
    ("Mehadica", "Am.cf.Verendin - pârâul Mehadica", "captare de suprafaţă", "Comuna Mehadica"),
    ("Mehadia", "Pârâul Sverdinul Mare (priză potabilizare Mehadia)",
     "priză tiroleză, compusă dintr-un prag de fund", "Serviciul Public de Alimentare cu Apă Mehadia"),
    ("Berzasca", "Râul Berzasca (priză potabilizare Berzasca și Liubcova)", "suprafaţă – priză tiroleză",
     "Comuna Berzasca"),
            ("Bozovici", "Acumulare Tăria (priză potabilizare Tăria – localitate Bozovici)",
     "priză la lacul de acumulare Tăria", "S.C. NERA GOSP BOZOVICI SRL"),
    ("Eftimie Murgu", "Pârâul Rudăria si Pârâul Prisăcina (priză potabilizare Eftimie Murgu)",
     "captare de suprafaţă", "Serviciul Apă și Comuna Eftimie Murgu"),
    ("Dalboşeţ", "Pârâul Şopot (priză potabilizare Şopotu Vechi si Dalboșeț)", "captare de suprafaţă",
     "Consiliul Local al Comunei Dalboșeț"),
    ("Prigor", "Râul Nera (priză potabilizare Prigor – Borlovenii Vechi şi Pătaş)",
     "captare din râul Nera", "Comuna Prigor"),
    ("Bănia", "Râul Bănia (priză potabilizare Bănia)", "captare de suprafaţă", "Comuna Bănia"),
    ("Municipiul Reşiţa", "Acumulare Secu (priză potabilizare Reşiţa)", "captare de suprafaţă",
     "AQUACARAŞ SA Reşiţa"),
    ("Municipiul Caransebeş", "Acumulare Zervești (priză potabilizare Caransebeş)",
     "suprafață. Apa este captată din acumularea Zerveşti", "AQUACARAŞ S.A. – Exploatare Caransebeş"),
    ("Armeniş", "Râul Deavoia (priză potabilizare Feneș)", "suprafaţă", "Comuna Armeniş"),
    ("Bolvaşniţa", "Râul Valea Mare (priză potabilizare Bolvaşniţa)", "captare de suprafaţă",
     "Comuna Bolvaşniţa"),
    ("Bucoşniţa", "Râul Goleţ (priză potabilizare Goleţ, Bucoșnița, Petroșnița și Vălișoara)",
     "captare de suprafaţă", "Comuna Bucoşniţa"),
    ("Marga", "Pârâul Mârzu (priză potabilizare Marga)", "captare de suprafaţă", "Comuna Marga"),
    ("Rusca Montană", "Pârâul Șoimu (priză potabilizare Rusca Montană)", "captare de suprafaţă",
     "Comuna Rusca Montană"),
    ("Oraş Oţelu Roşu", "Râul Bistra Mărului (priză potabilizare Oţelu Roşu)",
     "captare de suprafaţă. Râul Bistra Mărului prin priza Măgura – Crâșma",
     "AQUACARAŞ SA – Exploatare Oţelu Roşu"),
    ("Turnu Ruieni", "Râul Sebeş (priză potabilizare Turnu Ruieni)", "captare de suprafaţă",
     "Comuna Turnu Ruieni"),
    ("Văliug", "Râul Gozna (priză potabilizare Văliug)", "suprafaţă – prag de captare", "Comuna Văliug"),
    ("Zăvoi", "Pârâul Bolvaşniţa Mare (priză potabilizare Zăvoi)", "captare de suprafaţă - priză tiroleză",
     "Comuna Zăvoi"),
    ("Nădrag", "Râul Nădrag (priză potabilizare Nădrag)", "suprafață – pârâul Cornet (Padeş)",
     "Serviciul de alimentare cu apa si canalizare al Comunei Nădrag"),
]

# ---------------------------------------------------------------- Hunedoara
HD_ORLEA = ("The Hunedoara county spatial plan (PATJ 2025) states that the Orlea–Deva zonal system is "
            "supplied \"din surse de suprafaţă (lacul de acumulare al Hidrocentralei Haţeg)\" (\"from "
            "surface sources, the reservoir of the Hațeg hydropower plant\") and lists this unit among "
            "the localities of that system.")
HD_HOBITA = ("The Hunedoara county spatial plan (PATJ 2025) states that the Hobița–Hunedoara zonal "
             "system takes surface water (\"sursă de suprafață\", Râul Bărbat and the Cinciș reservoir) "
             "and lists this unit among the localities of that system.")
HD_BRAD = ("The Hunedoara county spatial plan (PATJ 2025) states that the Brad–Crișcior zonal system "
           "is supplied \"din sursa de suprafaţă amenajată pe râul Crisul Alb\" (\"from the surface "
           "source on the Crișul Alb\") and lists this unit among the localities of that system.")
HD_BANIU = ("The Hunedoara county spatial plan (PATJ 2025) states that the Baniu–Dobra zonal system "
            "takes groundwater (\"sursă subterană - izvorul Baniu\") and lists this unit among the "
            "localities of that system.")
HD_VJ = ("Apa Serv Valea Jiului's management plan lists the company's sources: \"9 surse de suprafata: "
         "Lacul de acumulare Valea de Pesti … raurile Taia, Jiet si Polatiste\" and \"5 surse "
         "subterane\"; the company is the sole regional operator for the six Jilei valley towns, and "
         "the Valea de Pești reservoir is described as supplying Uricani, Lupeni, Vulcan, Aninoasa and "
         "Petroșani.")

HD_ORLEA_LAU = ["Municipiul Deva", "Oraş Haţeg", "Oraş Călan", "Oraş Simeria",
                "Sântămăria-Orlea", "Băcia", "Veţel", "Bretea Română"]
HD_HOBITA_LAU = ["Municipiul Hunedoara", "Teliucu Inferior", "Pui"]
HD_BRAD_LAU = ["Municipiul Brad", "Crişcior"]
HD_BANIU_LAU = ["Gurasada"]
HD_VJ_LAU = ["Municipiul Petroşani", "Municipiul Lupeni", "Municipiul Vulcan", "Oraş Petrila",
             "Oraş Aninoasa", "Oraş Uricani"]
HD_GEoagiu = ("The Hunedoara county spatial plan (PATJ 2025) states that the Geoagiu system is "
              "supplied \"din sursa subterană Folorat\" (\"from the Folorat groundwater source\"); the "
              "same document lists the local systems of Certeju de Sus, Hondol and Bocșa, fed from the "
              "Bocșa and Hondol springs.")
HD_GW_LAU = {
    "Oraş Geoagiu": ("The Hunedoara county spatial plan (PATJ 2025) states: \"pentru SZA Geoagiu din "
                     "sursa subterană Folorat\" (\"for the Geoagiu system, from the Folorat groundwater "
                     "source\").", ""),
}
# DSP Hunedoara 2025: the source of every supply zone that had a non-conformity
HD_DSP = "https://asphd.ro/wp-content/uploads/2026/03/RAPORT-JUDETEAN-CALITATEA-APEI-POTABILE-2025.pdf"
HD_ZAP = {
    "Municipiul Hunedoara": ("suprafață - Râul Bărbat", "Surface water"),
    "Municipiul Brad": ("suprafață – Crișul Alb", "Surface water"),
    "Oraş Haţeg": ("suprafață – Baraj Orlea", "Surface water"),
    "Municipiul Deva": ("suprafață – Baraj Orlea", "Surface water"),
    "Oraş Simeria": ("suprafață – Baraj Orlea", "Surface water"),
    "Pui": ("suprafață - Râul Bărbat", "Surface water"),
    "Buceş": ("suprafață / Pârâu Tarnița", "Surface water"),
    "Vaţa de Jos": ("profunzime / Puț P1 și Puț P2", "Groundwater"),
    "Sântămăria-Orlea": ("suprafață – Baraj Orlea", "Surface water"),
    "Densuş": ("profunzime – dren Râul Galbena", "Groundwater"),
    "Şoimuş": ("suprafață – Baraj Orlea", "Surface water"),
    "Veţel": ("suprafață – Baraj Orlea", "Surface water"),
    "Băiţa": ("profunzime - 7 Izvoare", "Groundwater"),
    "Rapoltu Mare": ("suprafață – Râul Sibișel", "Surface water"),
    "Crişcior": ("suprafață – Crișul Alb", "Surface water"),
    "Bucureşci": ("suprafață – Crișul Alb", "Surface water"),
    "Certeju de Sus": ("suprafață – Lac Făerag", "Surface water"),
}

# ---------------------------------------------------------------- build
m = pd.read_csv(MUN, dtype={"LAU_ID": str})
byname = {}
for _r in m.itertuples():
    byname.setdefault(norm(_r.LAU_NAME), []).append(_r)

timis_gw_by_lau = {}
for zap, (lau, note) in TIMIS_GW.items():
    timis_gw_by_lau.setdefault(lau, []).append((zap, note))


def add(lau_name, cat, conf, ev, sname, url, year, notes, status="found", county=None):
    cands = byname.get(norm(lau_name), [])
    if county:
        cands = [c for c in cands if c.county == county]
    if not cands:
        print("!! not found in LAU list:", lau_name, county or "")
        return
    if len(cands) > 1:
        print("!! ambiguous name:", lau_name, [c.county for c in cands])
        return
    r = cands[0]
    if r.LAU_ID in rows:
        if rows[r.LAU_ID]["found_category"] != cat:
            print("!! conflicting duplicate:", lau_name, rows[r.LAU_ID]["found_category"], "vs", cat)
        return
    rows[r.LAU_ID] = dict(country="RO", lau_id=r.LAU_ID, municipality=r.LAU_NAME,
                          population=int(r.POP_2021) if pd.notna(r.POP_2021) else "",
                          current_category="", current_value_type="", found_category=cat,
                          confidence=conf, evidence=ev, source_name=sname, source_url=url,
                          year=year, status=status, notes=notes)


# Timiș — per-zone groundwater from the 2024 county report
for lau, zaps in timis_gw_by_lau.items():
    zap, note = zaps[0]
    add(lau, "Groundwater", "medium", T_DSP24_TXT.format(zap=zap),
        "Direcția de Sănătate Publică Timiș, county drinking-water report", T_DSP24, 2024,
        "zone-level (ZAP " + zap + ")" + ("; " + note if note else ""), county="Timiş")

# Timiș — large zones described in the 2021 report
for lau, quote in TIMIS_ZAP_GW_LARGE.items():
    if norm(lau) in {norm(k) for k in timis_gw_by_lau}:
        continue
    add(lau, "Groundwater", "medium",
        "The county drinking-water report for 2021 describes supply zone " + norm(lau) +
        " as deep groundwater: " + quote,
        "Direcția de Sănătate Publică Timiș, county drinking-water report", T_DSP21, 2021,
        "zone-level (ZAP), 2021 report; the 2024 report does not re-describe the zone", county="Timiş")

add("Municipiul Timişoara", "Surface water", "medium",
    "Aquatim, the city's operator, gives the split for Timișoara: \"circa 75%-80% apă din canalul Bega, "
    "iar restul din foraje de mare adâncime\" (\"about 75-80% water from the Bega canal, the rest from deep "
    "boreholes\"), and the health report's northern zone is \"Sursa de apă: suprafață; numele sursei: râul "
    "Bega\".",
    "Aquatim SA, annual report 2024 (with DSP Timiș 2021 for the zone split)", AQUATIM, 2024,
    "share from the operator's own annual report; the two city zones are surface (north) and boreholes (south)", county="Timiş")

for lau, which in [("Săcălaz", "Săcălaz"), ("Giroc", "Giroc"), ("Moşniţa Nouă", "Moșnița Nouă"),
                   ("Sânmihaiu Român", "Sânmihaiu Român")]:
    add(lau, "Surface water", "low",
        "The health report gives supply zone " + which + " as \"mixtă; Numele sursei: alimentare cu apă "
        "potabilă din Timișoara\" (\"mixed; the source is the drinking-water supply from Timișoara\"); "
        "Aquatim's 2024 annual report says about 75-80% of Timișoara's water comes from the Bega.",
        "Direcția de Sănătate Publică Timiș, county drinking-water report / Aquatim SA", T_DSP21, 2021,
        "utility-level: the zone is fed from the Timișoara network; the category is Timișoara's majority kind", county="Timiş")

add("Municipiul Lugoj", "Mixed", "low",
    "The health report describes the Lugoj zone as \"mixtă – suprafață râul Timiș și 27 foraje "
    "profunzime\" (\"mixed - surface water from the Timiș river and 27 deep boreholes\"); no share is "
    "given for either kind.",
    "Direcția de Sănătate Publică Timiș, county drinking-water report", T_DSP21, 2021,
    "both kinds are used and the report gives no share; the system's main intake (Uzina 2 on the Timiș) "
    "is surface water per ABA Banat 2025", county="Timiş")

# Caraș-Severin — ABA Banat intakes
for lau, name, typ, op in ABACARAS:
    cty = "Timiş" if lau == "Nădrag" else "Caraş-Severin"
    add(lau, "Surface water", "medium", ABA_TXT.format(name=name, typ=typ, op=op, yr="2025"),
        "Administrația Bazinală de Apă Banat, water-quality synthesis 2025 (public intakes)",
        ABA, 2025,
        "intake-level: the intake is the public supply of the place named in its title", county=cty)

# Hunedoara — county health report 2025 (per supply zone)
for lau, (src, cat) in HD_ZAP.items():
    add(lau, cat, "medium",
        "The Hunedoara county drinking-water report for 2025 gives the source of supply zone " +
        lau.replace("Municipiul ", "").replace("Oraş ", "") + ": \"Sursa de apă: profunzime/suprafață "
        "(nume)… " + src + "\" — the zone is typed " +
        ("surface water" if cat == "Surface water" else "deep groundwater") + " and the intake is " +
        src.split("–")[-1].split("/")[-1].strip() + ". The report counts 8 of the 12 large zones as "
        "surface and 4 as deep groundwater.",
        "Direcția de Sănătate Publică Hunedoara, county drinking-water report", HD_DSP, 2025,
        "zone-level (ZAP); the commune is the zone's town", county="Hunedoara")

# Hunedoara — PATJ systems (fallback for units the health report does not describe)
for lau in HD_ORLEA_LAU:
    add(lau, "Surface water", "medium", HD_ORLEA,
        "Consiliul Județean Hunedoara, PATJ 2025 (Apa Prod systems)", HD_PATJ, 2025,
        "system-level: the unit is listed among the localities of the Orlea–Deva system", county="Hunedoara")
for lau in HD_HOBITA_LAU:
    add(lau, "Surface water", "medium", HD_HOBITA,
        "Consiliul Județean Hunedoara, PATJ 2025 (Apa Prod systems)", HD_PATJ, 2025,
        "system-level: the unit is listed among the localities of the Hobița–Hunedoara system", county="Hunedoara")
for lau in HD_BRAD_LAU:
    add(lau, "Surface water", "medium", HD_BRAD,
        "Consiliul Județean Hunedoara, PATJ 2025 (Apa Prod systems)", HD_PATJ, 2025,
        "system-level: the unit is listed among the localities of the Brad–Crișcior system", county="Hunedoara")
for lau in HD_BANIU_LAU:
    add(lau, "Groundwater", "medium", HD_BANIU,
        "Consiliul Județean Hunedoara, PATJ 2025 (Apa Prod systems)", HD_PATJ, 2025,
        "system-level: the unit is listed among the localities of the Baniu–Dobra system", county="Hunedoara")
for lau, (ev, note) in HD_GW_LAU.items():
    add(lau, "Groundwater", "medium", ev,
        "Consiliul Județean Hunedoara, PATJ 2025 (Apa Prod systems)", HD_PATJ, 2025, note, county="Hunedoara")
add("Ilia", "", "", "The Hunedoara county spatial plan (PATJ 2025) lists Ilia both among the localities of "
    "the Baniu–Dobra system (groundwater, \"izvorul Baniu\") and as a sector of the Orlea–Deva system "
    "(\"SZA Orlea-Deva (cu sector Dobra, Ilia, Certej)\"), whose source is the Hațeg reservoir; the "
    "document does not say which source serves the commune.",
    "Consiliul Județean Hunedoara, PATJ 2025 (Apa Prod systems)", HD_PATJ, 2025,
    "two different systems are named for the same commune", status="needs check", county="Hunedoara")
for lau in HD_VJ_LAU:
    add(lau, "Surface water", "low", HD_VJ,
        "Apa Serv Valea Jiului SA, management plan 2022-2026", ASVJ, 2022,
        "utility-level: the operator's whole network has more surface than underground sources", county="Hunedoara")

# Arad
for lau in arad_zonal:
    add(lau, "Groundwater", "medium", AD_ARAD_SYS,
        "Master Plan județul Arad, rev. 2023 (ADIAC Arad)", ARAD_MP, 2023,
        "system-level: the unit is named among the localities of the Arad zonal system", county="Arad")
for lau, quote in arad_own_gw.items():
    add(lau, "Groundwater", "medium",
        "The Arad county master plan describes this unit's own system as groundwater: " + quote,
        "Master Plan județul Arad, rev. 2023 (ADIAC Arad)", ARAD_MP, 2023,
        "system-level: the master plan's chapter on the unit's microsystem", county="Arad")
for lau, (ev, note) in arad_surface.items():
    add(lau, "Surface water", "medium", ev,
        "Master Plan județul Arad, rev. 2023 (ADIAC Arad)", ARAD_MP, 2023, note, county="Arad")

# Arad — remaining units: county-level statement only
low_note = ("county-level statement from the county master plan, not a per-commune value; "
            "the unit's own system is not described")
for r in m.itertuples():
    if r.county != "Arad" or r.LAU_ID in rows:
        continue
    add(r.LAU_NAME, "Groundwater", "low", AD_ARAD, "Master Plan județul Arad, rev. 2023 (ADIAC Arad)",
        ARAD_MP, 2023, low_note, county="Arad")

# searched but nothing usable
add("Municipiul Orăştie", "", "", "", "", "", "", 
    "searched: the town site and Orăștie local press name the operator (SC Activitatea Goscom SA) and "
    "a new treatment plant, but no page states whether the intake is surface or groundwater; not searched (time box) for the rest",
    status="no source found", county="Hunedoara")

# everything else: not searched
for r in m.itertuples():
    if r.LAU_ID in rows:
        continue
    add(r.LAU_NAME, "", "", "", "", "", "", "not searched (time box)", status="no source found",
        county=r.county)

with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=HEADER)
    w.writeheader()
    for r in m.itertuples():
        w.writerow(rows[r.LAU_ID])

print(len(rows), "rows written")
