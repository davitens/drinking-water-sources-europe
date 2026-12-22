"""Build data/search/RO_RO12.csv (main drinking-water source per LAU unit, Romania Centru).

Every row is one of
  found            - the kind of source is stated for the supply zone / system that serves the unit,
  needs check      - an official page names the source or plant but not the kind (or the share),
  no source found  - documented negative, or not reached inside the time box.

Sources (all opened; URLs in RO_RO12_README.md):
  * DSP Alba, Raport județean calitatea apei potabile 2024   -> zone - localities - source
  * PDD Harghita, Studiul de fezabilitate 2025               -> system - UATs - intake
  * Compania Apa Brașov, Captarea apei brute / Istoric Rapoarte
  * DSP Sibiu, Raport județean calitatea apei potabile 2024
  * Compania AQUASERV, "Apa" page (+ APM Mureș project UAT list)
  * ABA Olt, Anexa 9.2 (măsuri de bază apă potabilă)

Run: python data/search/RO_RO12/make_csv.py
"""
import re
import sys
import unicodedata

import pandas as pd

MUNI = "data/search/RO_RO12/municipalities.csv"
OUT = "data/search/RO_RO12.csv"
ALBA_TXT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/opencode/ro12/dsp/alba2024.txt"

COLS = ["country", "lau_id", "municipality", "population", "current_category",
        "current_value_type", "found_category", "confidence", "evidence",
        "source_name", "source_url", "year", "status", "notes"]

ALBA_URL = "https://dspalba.ro/wp-content/uploads/2025/04/RAPORT-JUDETEAN-APA-2024.pdf"
HARGHITA_URL = "https://hargitamegye.ro/wp-content/uploads/2025/05/Anexa-1-.pdf"
BRASOV_CAPTARE = "https://www.apabrasov.ro/servicii/captarea-apei-brute/"
BRASOV_RAPOARTE = ("https://www.apabrasov.ro/monitorizarea-calitatii-apei/"
                   "rapoarte-de-analiza-a-apei-potabile-2/rapoarte-de-analiza-a-apei-potabile/"
                   "istoric-rapoarte/")
SIBIU_URL = "https://www.dspsibiu.ro/pdf/evaluare-factori/Raport-judetean-apa-Sibiu-2024.pdf"
AQUASERV_URL = "https://aquaserv.ro/apa"
AQUASERV_PDD = ("https://anmap.gov.ro/documents/24337/149522375/"
                "Proiect%20DEI_8154din2025.03.07_COMPANIA%20AQUASERV%20SA-proiect%20regional%20"
                "infrastructura%20apa.pdf")
ORADESIBIU_URL = ("https://www.oradesibiu.ro/2024/06/28/explicatia-directorului-apa-canal-"
                   "despre-a-doua-principala-sursa-de-apa-din-judetul-sibiu-care-este-contaminata-cu-fecale/")

ABAOLT_URL = ("https://olt.rowater.ro/abaolt/wp-content/uploads/2021/10/"
              "Anexa-9.2-Masuri-de-baza-apa-potabila_ABA-Olt.pdf")

# Covasna regional operator (Gospodărie Comunală S.A.), service specification annexed to HCL 348/2023 of
# Sfântu Gheorghe: Tabelul 1 lists the localities of each zonal supply system, Centralizator nr. 2 each
# system's intake and its kind.
CV_CAIET = "https://www.sfantugheorgheinfo.ro/uploads/4-anexa2-aa-caiet-de-sarcini-1697006905.pdf"
CV_NAME = ("Gospodărie Comunală S.A. (operator regional Covasna), Caiet de sarcini al serviciului de alimentare "
           "cu apă și de canalizare (anexa HCL 348/2023)")
BRASOV_MP = ("https://www.apabrasov.ro/documente/pdfs/poim/"
             "02.Cap%202%20Analiza%20situatiei%20existente%20revi1.pdf")

# ------------------------------------------------------------------ Alba (DSP Alba)
# supply zone -> (kind, what the county report calls the source)
ALBA_ZAP = {
    "RO-AB-L-001": ("Surface water", "Râul Sebeș-acumulare Obreja de Căpâlna"),
    "RO-AB-L-002": ("Surface water", "Râul Sebeș-acumulare Obreja de Căpâlna"),
    "RO-AB-L-003": ("Surface water", "Râul Sebeș-acumulare Obreja de Căpâlna / Stația de tratare Petrești FIR I"),
    "RO-AB-L-004": ("Surface water", "Râul Sebeș-acumulare Obreja de Căpâlna"),
    "RO-AB-L-005": ("Surface water", "Stația de tratare Cugir (r. Mare)"),
    "RO-AB-L-006": ("needs check", "Stație de tratare Sebeșel FIR II + sursă de profunzime Măgina"),
    "RO-AB-L-007": ("Surface water", "Stație de tratare Sebeșel FIR II"),
    "RO-AB-S-001": ("needs check", "Stația de tratare Mihoiești"),
    "RO-AB-S-002": ("Groundwater", "Sursă de profunzime"),
    "RO-AB-S-003": ("needs check", "Stația de tratare apă Zlatna"),
    "RO-AB-S-004": ("needs check", "Stația de tratare apă Buninginea"),
    "RO-AB-S-005": ("Groundwater", "Sursă subterană Săliștea"),
    "RO-AB-S-006": ("needs check", "Stația de tratare Țarina"),
    "RO-AB-S-007": ("needs check", "Stația de tratare Dobra (Șugag)"),
    "RO-AB-S-008": ("Groundwater", "Sursă de profunzime"),
    "RO-AB-S-009": ("Groundwater", "Sursă subterană"),
    "RO-AB-S-010": ("Groundwater", "Sursă de profunzime"),
    "RO-AB-S-011": ("Groundwater", "Sursă de profunzime"),
    "RO-AB-S-012": ("Groundwater", "Sursă de profunzime"),
    "RO-AB-S-013": ("Groundwater", "Sursă de profunzime"),
    "RO-AB-S-014": ("Groundwater", "Sursă subterană"),
    "RO-AB-S-015": ("Groundwater", "Sursă de profunzime"),
    "RO-AB-S-016": ("Groundwater", "Sursă de profunzime"),
    "RO-AB-S-017": ("Groundwater", "Sursă de profunzime"),
    "RO-AB-S-018": ("Groundwater", "Sursă de profunzime"),
    "RO-AB-S-019": ("Groundwater", "Sursă de profunzime"),
    "RO-AB-S-020": ("Groundwater", "Sursă subterană - Iapa1 și Izbucul Ghețarului"),
    "RO-AB-S-021": ("Groundwater", "Sursă de profunzime"),
    "RO-AB-S-022": ("needs check", "Sursă subterană + Firul II"),
    "RO-AB-S-023": ("Groundwater", "Sursă subterană - Izbucul Mic"),
}
# communes the plain name search cannot pin to one zone, or that two zones serve
ALBA_OVERRIDE = {
    "Alba Iulia": "RO-AB-L-003", "Sebeș": "RO-AB-L-002", "Blaj": "RO-AB-L-004",
    "Ocna Mureș": "RO-AB-L-001", "Teiuș": "RO-AB-L-003", "Valea Lungă": "RO-AB-L-007",
    "Meteș": "RO-AB-S-003", "Sâncel": "RO-AB-L-007", "Gârbova": "RO-AB-L-002",
    "Gârda de Sus": "RO-AB-S-020", "Fărău": "RO-AB-L-001", "Bucium": "RO-AB-S-019",
    "Poșaga": "RO-AB-S-010", "Ocoliș": "RO-AB-S-013",
}
ALBA_SPLIT = {
    "Noșlac": ("The 2024 county drinking-water report puts this commune in two supply zones at once: "
               "RO-AB-L-001, fed from the Sebeș reservoir (surface water), and the small zones "
               "RO-AB-S-014 and RO-AB-S-022, fed from deep wells (groundwater). No share between the two "
               "kinds is published.",
               "supply-zone level: zones of different kinds serve different villages of the commune"),
    "Lupșa": ("The 2024 county drinking-water report puts this commune in two supply zones: RO-AB-S-001 "
              "(Mușca, treated at Mihoiești, kind not stated) and RO-AB-S-015 (Valea Lupșii, deep wells, "
              "groundwater). No share is published.",
              "supply-zone level: one zone names only a treatment plant"),
}
ALBA_NOZAP = ["Roșia Montană", "Arieșeni", "Vidra", "Scărișoara", "Sălciua", "Vadu Moților",
              "Almașu Mare", "Livezile", "Poiana Vadului", "Râmetea", "Ponor", "Întregalde",
              "Râmeț"]


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return re.sub(r"[^a-z]+", " ", s).strip()


def strip_prefix(name):
    return re.sub(r"^(Municipiul|Oraş|Oraș|Comuna|Orașul)\s+", "", name).strip()


def alba_blocks():
    text = open(ALBA_TXT, encoding="utf-8").read()
    parts = re.split(r"\n(?=\s*RO-AB-[LS]-\d{3}\s*:)", text)
    blocks = {}
    for p in parts:
        m = re.match(r"\s*(RO-AB-[LS]-\d{3})\s*:\s*(.*)", p)
        if not m:
            continue
        blocks.setdefault(m.group(1), {"title": m.group(2).strip(), "body": norm(p)})
    return blocks


# ------------------------------------------------------------------- Harghita (PDD)
HARG = [
    ("Surface water", ["Frumoasa", "Mihăileni", "Ciceu", "Siculeni", "Racu", "Miercurea Ciuc",
                       "Sâncrăieni", "Leliceni", "Păuleni Ciuc"],
     "The feasibility study of the Harghita regional water project describes the Ciuc system: the water "
     "is abstracted from the Frumoasa dam [captarea apei se face din barajul Frumoasa] and treated at "
     "Frumoasa; it lists this commune in the Ciucul de Sus or Ciucul de Mijloc zone of that system.",
     "supply-system level (Ciuc system, Frumoasa reservoir)"),
    ("Surface water", ["Plăieșii de Jos"],
     "The Harghita project study lists this commune in the Ciuc system of the Ciucul de Jos area, whose "
     "water comes from the Frumoasa dam [captarea apei se face din barajul Frumoasa].",
     "supply-system level (Ciuc system); the study does not describe a separate source for this UAT"),
    ("Surface water", ["Cozmeni"],
     "The Harghita project study: the source of the Cozmeni supply system is \"a capture on the Eregeto "
     "stream and a capture on the right bank of the Cozmeni stream\" [o captare pe paraul Eregeto si o "
     "captare pe malul drept al paraului Cozmeni].",
     "supply-system level (Cozmeni system)"),
    ("Surface water", ["Zetea", "Brădești", "Satu Mare", "Odorheiu Secuiesc", "Feliceni", "Mugeni"],
     "The Harghita project study: the Zetea-Odorheiu Secuiesc system takes water from the Ivo stream "
     "[are ca sursa de apa paraul Ivo] and, for Odorheiu Secuiesc, from the Târnava Mare river [are ca "
     "sursă de apă râul Târnava Mare]; it lists this commune as served by that system.",
     "supply-system level (Zetea-Odorheiu Secuiesc system)"),
    ("Surface water", ["Dârjiu", "Ulieș"],
     "The Harghita project study lists this commune under the Zetea-Odorheiu Secuiesc system, whose "
     "sources are the Ivo stream and the Târnava Mare river [râul Târnava Mare].",
     "supply-system level; the study marks it as outside the project but inside the served area"),
    ("Surface water", ["Vlăhița"],
     "The Harghita project study: the Vlăhița system takes water from two surface intakes, the Vârghiș "
     "and Zmeuriș streams [doua captari de suprafata: paraul Varghis si paraul Zmeuris].",
     "supply-system level (Vlăhița system)"),
    ("Surface water", ["Praid"],
     "The Harghita project study: the Praid system abstracts from the Târnava Mică river [o captare de "
     "mal pe raul Tarnava Mica] and serves Praid, Ocna de Jos and Ocna de Sus.",
     "supply-system level (Praid system)"),
    ("Groundwater", ["Sândominic", "Tomești", "Cârța", "Dănești", "Mădăraș"],
     "The Harghita project study: the Sândominic system is fed by the karst spring \"Lacul fără Fund\" "
     "[sursa de alimentare cu apă – izvorul carstic Lacul fără Fund] and supplies this commune.",
     "supply-system level (Sândominic system)"),
    ("Groundwater", ["Sânsimion"],
     "The Harghita project study: the Sânsimion system uses \"two boreholes drilled on the left bank of "
     "the Olt (F101 and F119)\" [doua puturi forate pe malul stang al raului Olt].",
     "supply-system level (Sânsimion system)"),
    ("Groundwater", ["Sânmartin"],
     "The Harghita project study: the Sânmartin system's source is \"a medium-depth borehole\" [un foraj "
     "de medie adancime] north-west of the commune.",
     "supply-system level (Sânmartin system)"),
    ("Groundwater", ["Tușnad", "Băile Tușnad"],
     "The Harghita project study: the Tușnad system's source is \"3 boreholes 70 m deep drilled on the "
     "left bank of the Olt\" [3 foraje cu adâncimea de 70 m], and it supplies these localities.",
     "supply-system level (Tușnad system)"),
    ("Groundwater", ["Dealu"],
     "The Harghita project study: the Dealu system's raw water is \"5 hillside springs\" [5 izvoare de "
     "coasta].",
     "supply-system level (Dealu system)"),
]

BRASOV_90 = ("Compania Apa Brașov, Captarea apei brute")
BRASOV_90_EV = ("Compania Apa Brașov, the county's regional operator, describes its system: \"Lake "
                "Târlung, the most important source, covers more than 90% of the supply system\" [Lacul "
                "Târlung, sursa cea mai importantă ce acoperă mai mult de 90% din sistemul de alimentare] "
                "and names this locality among those it supplies.")
BRASOV_SERVED = ["Sânpetru", "Hărman", "Bod", "Hălchiu", "Ghimbav", "Teliu", "Prejmer",
                 "Tărlungeni", "Hoghiz", "Homorod"]

MURES_UATS = ["Târgu Mureș", "Reghin", "Târnăveni", "Luduș", "Miercurea Nirajului", "Acățari",
              "Bahnea", "Bălăușeri", "Ceuașu de Câmpie", "Coroisânmărtin", "Fântânele", "Gălești",
              "Gheorghe Doja", "Mica", "Nadeș", "Neaua", "Ogra", "Pănet", "Păsăreni",
              "Sângeorgiu de Pădure", "Sânpaul", "Solovăstru", "Vărgata", "Vețca", "Viișoara",
              "Zagar", "Sângeorgiu de Mureș", "Ernei", "Cristești", "Ungheni", "Sâncraiu de Mureș",
              "Livezeni", "Corunca", "Sântana de Mureș", "Gornești", "Petelea", "Fărăgău"]

SIBIU = [
    ("Surface water", ["Mediaș"],
     "The 2024 county drinking-water report gives the source of supply zone Mediaș as surface water, the "
     "Târnava Mare river [ZAP Mediaș: sursă de suprafață – râul Târnava Mare]."),
    ("Surface water", ["Avrig"],
     "The 2024 county drinking-water report gives the source of supply zone Avrig as surface water, the "
     "Avrig river [ZAP Avrig: sursă de suprafață – râul Avrig]."),
    ("Surface water", ["Agnita"],
     "The 2024 county drinking-water report gives the source of supply zone Agnita as surface water, the "
     "Arpășel river [ZAP Agnita: sursă de suprafață – râul Arpășel]."),
    ("Surface water", ["Tilișca"],
     "The 2024 county drinking-water report gives the source of supply zone Tilișca as surface water, the "
     "Tilișca stream [ZAP Tilișca: sursă de suprafață – pârâul Tilișca]."),
    ("Groundwater", ["Șeica Mare"],
     "The 2024 county drinking-water report describes the water of supply zone Șeica Mare as groundwater "
     "from drilled wells [Sursă de apă: sursă subterană – puțuri forate]."),
]

COVASNA = [
    ("Groundwater", ["Sfântul Gheorghe"],
     "The Olt basin management plan's drinking-water measures table, for the Sfântu Gheorghe "
     "agglomeration, prescribes \"rehabilitation of the existing source (10 boreholes)\" [Reabilitare "
     "sursa existenta (10 foraje)], so the town's source is a well field."),
    ("Groundwater", ["Târgu Secuiesc"],
     "The Olt basin plan's measures table, for the Târgu Secuiesc agglomeration, prescribes "
     "\"rehabilitation of the existing source (20 boreholes)\" [reabilitare sursa existenta (20 foraje)]."),
    ("Surface water", ["Covasna"],
     "The Olt basin plan's measures table, for the Covasna agglomeration, prescribes \"extension of the "
     "intake – surface water source for 25 l/s\" [extindere captare-sursa de suprafata ptr 25l/s]."),
    ("Surface water", ["Baraolt"],
     "The Olt basin plan's measures table, for the Baraolt agglomeration, prescribes \"extension of the "
     "intake – surface water source for 50 l/s\" [extindere captare-sursa de suprafata ptr 50l/s]."),
]

GROUPED = []
for cat, names, ev, note in HARG:
    for n in names:
        GROUPED.append(("RO124", n, cat, "medium", ev, note, HARGHITA_URL,
                        "Proiectul regional de dezvoltare a infrastructurii de apă și apă uzată din "
                        "județul Harghita, Studiu de fezabilitate vol. I", 2025))
for n in BRASOV_SERVED:
    GROUPED.append(("RO122", n, "Surface water", "low", BRASOV_90_EV,
                    "utility-level: the operator says the Târlung reservoir covers more than 90% of its "
                    "system; this locality is listed among its customers but has no own source statement",
                    BRASOV_CAPTARE, BRASOV_90, 2026))
for n in MURES_UATS:
    GROUPED.append(("RO125", n, "Surface water", "low",
                    "COMPANIA AQUASERV S.A., the regional operator of Mureș county, states that drinking "
                    "water is produced from raw water of surface origin: \"For the production of drinking "
                    "water, raw water is used – a natural surface source\" [Pentru producerea apei potabile "
                    "se utilizează apă brută – sursă naturală de suprafață]. The county project of the same "
                    "operator lists this UAT in its operating area.",
                    "utility-level: operator statement for its whole service area; the UAT is named in the "
                    "operator's project area, not in a source-specific statement",
                    AQUASERV_URL, "Compania AQUASERV S.A., \"Apa\" (operator page)", 2015))
for cat, names, ev in SIBIU:
    for n in names:
        GROUPED.append(("RO126", n, cat, "medium", ev,
                        "supply-zone level (ZAP); the report gives the zone's own source",
                        SIBIU_URL, "DSP Sibiu, Raport județean calitatea apei potabile 2024", 2024))
for cat, names, ev in COVASNA:
    for n in names:
        GROUPED.append(("RO123", n, cat, "medium", ev,
                        "agglomeration-level: the measure describes the existing source of the town's "
                        "supply", ABAOLT_URL,
                        "Administrația Bazinală de Apă Olt, Planul de management al bazinului hidrografic "
                        "Olt, Anexa 9.2", 2021))

# one-off rows: kind stated for the town or for its zone by the operator / by news
ONE_OFF = [
    ("RO122", "Brașov", "Surface water", "high",
     "The operator's water-quality page for Brașov Zone I states the source as \"Surface water – Târlung "
     "reservoir\" [Sursa de apă: Apă de suprafață Lac de acumulare Târlung]; the company adds that the "
     "lake covers more than 90% of its supply system.",
     "Brasov city zone I is a surface-water zone (Târlung); zones II-V of the city use springs and wells, "
     "so the city as a whole is mixed but Târlung is the main source", BRASOV_RAPOARTE,
     "Compania Apa Brașov, Istoric rapoarte de analiză a apei potabile", 2025),
    ("RO122", "Codlea", "Groundwater", "medium",
     "The operator's water-quality page gives the source of Codlea as \"groundwater captures\" [Sursa de "
     "apă: apă subterană captări].",
     "town-level statement by the operator", BRASOV_RAPOARTE,
     "Compania Apa Brașov, Istoric rapoarte de analiză a apei potabile", 2025),
    ("RO122", "Săcele", "", "low",
     "The operator's water-quality page gives the source of Săcele as \"surface water lake / groundwater "
     "captures\" [Sursa de apă: apă de suprafaţă lac/apă subterană captări] without a share.",
     "both kinds are named, no share published", BRASOV_RAPOARTE,
     "Compania Apa Brașov, Istoric rapoarte de analiză a apei potabile", 2025),
    ("RO122", "Rupea", "Surface water", "medium",
     "The operator lists \"Lake Dopca, the water source for consumers in the Rupea, Racoș and Dopca area\" "
     "[Lacul Dopca, sursa de alimentare cu apă a consumatorilor din zona Rupea, Racoș, Dopca].",
     "town-level statement by the operator", BRASOV_CAPTARE,
     "Compania Apa Brașov, Captarea apei brute", 2019),
    ("RO122", "Racoș", "Surface water", "medium",
     "The operator lists \"Lake Dopca, the water source for consumers in the Rupea, Racoș and Dopca area\" "
     "[Lacul Dopca, sursa de alimentare cu apă a consumatorilor din zona Rupea, Racoș, Dopca].",
     "commune-level statement by the operator (Dopca zone)", BRASOV_CAPTARE,
     "Compania Apa Brașov, Captarea apei brute", 2019),
    ("RO126", "Sibiu", "Surface water", "medium",
     "The 2024 county drinking-water report gives the source of supply zone Sibiu as a surface source, the "
     "Cibin river (Gura Râului reservoir) and the Sadu river, plus a deep source, the Steaza wells and the "
     "Păltiniș springs [o sursă de suprafață: râul Cibin (baraj Gura Râului) și râul Sadu; o sursă de "
     "profunzime: puțuri Steaza și izvoare Păltiniș].",
     "the city also has a deep-well source, but the operator calls the Cibin the main source",
     SIBIU_URL, "DSP Sibiu, Raport județean calitatea apei potabile 2024", 2024),
    ("RO126", "Cisnădie", "Surface water", "medium",
     "The general manager of Apă Canal Sibiu, quoted by the local press, says the company takes water from "
     "the Sadu river \"for Sadu commune, for Cisnădie, Rășinari, Cisnădioara\" [Din râul Sadu luăm pentru "
     "comuna Sadu, pentru Cisnădie, Rășinari, Cisnădioara]; the Sadu is a surface source.",
     "town-level statement by the water company; river intake", ORADESIBIU_URL,
     "Apă Canal Sibiu (general manager), quoted by Ora de Sibiu", 2024),
    ("RO126", "Rășinari", "Surface water", "medium",
     "The general manager of Apă Canal Sibiu, quoted by the local press, says the company takes water from "
     "the Sadu river \"for Sadu commune, for Cisnădie, Rășinari, Cisnădioara\" [Din râul Sadu luăm pentru "
     "comuna Sadu, pentru Cisnădie, Rășinari, Cisnădioara].",
     "commune-level statement by the water company; river intake", ORADESIBIU_URL,
     "Apă Canal Sibiu (general manager), quoted by Ora de Sibiu", 2024),
    ("RO126", "Sadu", "Surface water", "medium",
     "The general manager of Apă Canal Sibiu, quoted by the local press, says the company takes water from "
     "the Sadu river \"for Sadu commune\" [Din râul Sadu luăm pentru comuna Sadu].",
     "commune-level statement by the water company; river intake", ORADESIBIU_URL,
     "Apă Canal Sibiu (general manager), quoted by Ora de Sibiu", 2024),
    ("RO125", "Sighișoara", "Surface water", "low",
     "COMPANIA AQUASERV S.A. lists Sighișoara among its own branches [SUCURSALE: ... Sighișoara] and states "
     "that drinking water is produced from raw water of surface origin: \"raw water is used – a natural "
     "surface source\" [se utilizează apă brută – sursă naturală de suprafață].",
     "utility-level: the branch is named by the operator; the source statement is for the whole company",
     AQUASERV_URL, "Compania AQUASERV S.A., \"Apa\" / \"Compania\" (operator pages)", 2015),
    ("RO123", "Întorsura Buzăului", "Groundwater", "medium",
     "The Covasna regional operator's service specification lists the town with the villages Brădet and Floroaia among the localities of the "
     "Întorsura Buzăului zonal supply system [Tabelul 1, SZAA Întorsura Buzăului], and gives that system's intake as "
     "\"the groundwater intake front of the Întorsura Buzăului regional system\" [Frontul de captare subteran al sistemului regional de apă Înt. Buzăului], on both banks of the Buzău river.",
     "utility-level: zonal supply system; the table names the villages served", CV_CAIET, CV_NAME, 2023),
    ("RO123", "Sita Buzăului", "Groundwater", "low",
     "The Covasna regional operator's service specification lists com. Sita Buzăului (sat Sita Buzăului) among the localities of the "
     "Întorsura Buzăului zonal supply system [Tabelul 1, SZAA Întorsura Buzăului], and gives that system's intake as "
     "\"the groundwater intake front of the Întorsura Buzăului regional system\" [Frontul de captare subteran al sistemului regional de apă Înt. Buzăului], on both banks of the Buzău river.",
     "utility-level: zonal supply system; the table names the villages served", CV_CAIET, CV_NAME, 2023),
    ("RO123", "Barcani", "Groundwater", "medium",
     "The Covasna regional operator's service specification lists com. Barcani (villages Barcani, Sărămaș, Lădăuți) among the localities of the "
     "Întorsura Buzăului zonal supply system [Tabelul 1, SZAA Întorsura Buzăului], and gives that system's intake as "
     "\"the groundwater intake front of the Întorsura Buzăului regional system\" [Frontul de captare subteran al sistemului regional de apă Înt. Buzăului], on both banks of the Buzău river.",
     "utility-level: zonal supply system; the table names the villages served", CV_CAIET, CV_NAME, 2023),
    ("RO123", "Ilieni", "Groundwater", "medium",
     "The Covasna regional operator's service specification lists com. Ilieni (villages Sâncrai, Ilieni, Dobolii de Jos) among the localities of the "
     "Sfântu Gheorghe zonal supply system [Tabelul 1, SZAA Sfântu Gheorghe], and gives that system's intake as "
     "\"the groundwater intake front of the Sfântu Gheorghe regional system\" [Frontul de captare subteran al sistemului regional de apă Sfântu Gheorghe], on both banks of the Olt.",
     "utility-level: zonal supply system; the table names the villages served", CV_CAIET, CV_NAME, 2023),
    ("RO123", "Chichiș", "Groundwater", "low",
     "The Covasna regional operator's service specification lists com. Chichiș (sat Chichiș) among the localities of the "
     "Sfântu Gheorghe zonal supply system [Tabelul 1, SZAA Sfântu Gheorghe], and gives that system's intake as "
     "\"the groundwater intake front of the Sfântu Gheorghe regional system\" [Frontul de captare subteran al sistemului regional de apă Sfântu Gheorghe], on both banks of the Olt.",
     "utility-level: zonal supply system; the table names the villages served", CV_CAIET, CV_NAME, 2023),
    ("RO123", "Sânzieni", "Groundwater", "low",
     "The Covasna regional operator's service specification lists com. Sânzieni (sat Sânzieni) among the localities of the "
     "Târgu Secuiesc zonal supply system [Tabelul 1, SZAA Târgu Secuiesc], and gives that system's intake as "
     "\"the groundwater intake front of the Târgu Secuiesc regional system\" [Frontul de captare subteran al sistemului regional de apă Târgu Secuiesc].",
     "utility-level: zonal supply system; the table names the villages served", CV_CAIET, CV_NAME, 2023),
    ("RO123", "Brateș", "Surface water", "medium",
     "The Covasna regional operator's service specification lists com. Brateș (villages Brateș, Telechia, Pachia) among the localities of the "
     "Covasna zonal supply system [Tabelul 1, SZAA Covasna], and gives that system's intake as "
     "surface intakes on the Bâsca Mare and Covasna streams [Captare de suprafață din pârâul Bâsca Mare / din pârâul Covasna din care se alimentează parțial sistemul regional de apă Covasna].",
     "utility-level: zonal supply system; the table names the villages served", CV_CAIET, CV_NAME, 2023),
    ("RO122", "Feldioara", "Groundwater", "low",
     "The Brașov county water master plan (2013) says that the commune's former stream intake was replaced "
     "by supply from Brașov's sources, and that of three supply options the base one is the Hărman-Sânpetru "
     "groundwater source [cea de baza, din sursa de subteran Harman – Sanpetru, prin rezervoare \"Dealul lui "
     "Lupan\"]; the alternatives are the Târlung reservoir and reserve wells.",
     "utility-level: base option of three named in the master plan (2013); no shares", BRASOV_MP,
     "Compania Apa Brașov, Master Plan judetul Brasov 2013, cap. 2 Analiza situatiei existente", 2013),
]


def main():
    m = pd.read_csv(MUNI, dtype={"LAU_ID": str})
    blocks = alba_blocks()
    grouped = {}
    for county, name, cat, conf, ev, note, url, srcname, year in GROUPED:
        grouped[(county, norm(name))] = (cat, conf, ev, note, url, srcname, year)
    oneoffs = {(c, norm(n)): (cat, conf, ev, note, url, srcname, year)
               for c, n, cat, conf, ev, note, url, srcname, year in ONE_OFF}

    rows = []
    for _, r in m.iterrows():
        base = strip_prefix(r.LAU_NAME)
        key = norm(base)
        rec = {c: "" for c in COLS}
        rec.update(country="RO", lau_id=r.LAU_ID, municipality=base,
                   population=int(r.POP_2021) if pd.notna(r.POP_2021) else "",
                   status="no source found", notes="not searched (time box)")

        # ---- explicit rows for counties other than Alba, and a few one-offs
        if (r.county_code, key) in oneoffs:
            cat, conf, ev, note, url, srcname, year = oneoffs[(r.county_code, key)]
            rec.update(evidence=ev, notes=note, source_url=url, source_name=srcname, year=year,
                       confidence=conf, found_category=cat,
                       status="found" if cat else "needs check")
            rows.append(rec)
            continue
        if (r.county_code, key) in grouped:
            cat, conf, ev, note, url, srcname, year = grouped[(r.county_code, key)]
            rec.update(evidence=ev, notes=note, source_url=url, source_name=srcname, year=year,
                       confidence=conf, found_category=cat, status="found")
            rows.append(rec)
            continue

        if r.county_code == "RO121":
            code = None
            for k, v in ALBA_OVERRIDE.items():
                if norm(k) == key:
                    code = v
            split = next((v for k, v in ALBA_SPLIT.items() if norm(k) == key), None)
            if split:
                rec.update(
                    status="needs check", evidence=split[0], notes=split[1],
                    source_name="DSP Alba, Raport județean calitatea apei potabile 2024",
                    source_url=ALBA_URL, year=2024)
                rows.append(rec)
                continue
            if code is None:
                cands = [c for c, b in blocks.items()
                         if re.search(r"(?<![a-z])" + re.escape(key) + r"(?![a-z])", b["body"])]
                if len(cands) == 1:
                    code = cands[0]
            if code:
                kind, src = ALBA_ZAP[code]
                title = blocks[code]["title"]
                if kind == "needs check":
                    rec.update(
                        status="needs check",
                        evidence=f"The 2024 county drinking-water report lists supply zone {code} "
                                 f"\"{title}\", which covers this commune, and names its water source as "
                                 f"\"{src}\" [Sursa de apă ZAP: - {src}] without saying whether that "
                                 f"intake is surface water or groundwater.",
                        notes="supply-zone level: the report names a treatment plant, not the kind of water")
                else:
                    rec.update(
                        status="found", found_category=kind, confidence="medium",
                        evidence=f"The 2024 county drinking-water report lists supply zone {code} "
                                 f"\"{title}\", which covers this commune, with the water source "
                                 f"\"{src}\" [Sursa de apă ZAP Mari/Mic: - {src}].",
                        notes=f"supply-zone level (ZAP {code}); the report lists the commune among the "
                              f"localities of the zone")
                rec.update(source_name="DSP Alba, Raport județean calitatea apei potabile 2024",
                           source_url=ALBA_URL, year=2024)
                rows.append(rec)
                continue
            if key in {norm(x) for x in ALBA_NOZAP}:
                rec["notes"] = ("not searched (time box); the 2024 county drinking-water report lists no "
                                "supply zone for this commune")
        rows.append(rec)

    df = pd.DataFrame(rows, columns=COLS)
    df.to_csv(OUT, index=False)
    print(df.status.value_counts().to_string())
    print(df.found_category.value_counts().to_string())


if __name__ == "__main__":
    main()
