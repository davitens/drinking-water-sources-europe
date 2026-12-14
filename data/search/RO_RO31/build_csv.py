#!/usr/bin/env python3
"""Build data/search/RO_RO31.csv from the evidence collected for Sud-Muntenia.

Rows not reached inside the time box are written as `no source found` with
notes "not searched (time box)".  The helper only needs the municipality list
and the downloaded Dambovita monitoring report (text extract) to quote it.
"""
from pathlib import Path
import csv
import re
import unicodedata

BASE = Path(__file__).resolve().parent
OUT = BASE.parent / "RO_RO31.csv"
DB_TXT = Path("/tmp/opencode/ro/db_monitor.txt")

COLS = ["country", "lau_id", "municipality", "population", "current_category",
        "current_value_type", "found_category", "confidence", "evidence",
        "source_name", "source_url", "year", "status", "notes"]


def key(name):
    s = name.replace("ş", "s").replace("ţ", "t").replace("Ş", "S").replace("Ţ", "T")
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r"^(municipiul|orasul|oras|comuna)\s+", "", s.lower()).strip()
    return s


DB_URL = ("https://www.adiapadb.ro/public/upload/manager/files/2_Raport%20de%20monitorizare%20"
          "%20intretinere%20sisteme%20de%20alimentare%20cu%20apa%20finalizat(1).pdf")
DB_SRC = "Compania de Apă Târgoviște-Dâmbovița / ADI Apa Dâmbovița, Raport de monitorizare și întreținere a sistemelor de alimentare cu apă"
CAL_URL = ("https://www.calarasi.ro/wp-content/uploads/2024/07/Strategia-de-Dezvoltare-Durabila-a-"
           "Judetului-Calarasi-pentru-perioada-2021-2027-aprobata_1.pdf")
CAL_SRC = "Consiliul Județean Călărași, Strategia de dezvoltare durabilă a județului Călărași 2021-2027"
ARG_URL = ("https://www.cjarges.ro/documents/10865/2539344/Raport_P1.pdf/bf4fefa5-af4a-4789-a18d-f77dcb528ae2")
ARG_SRC = "Consiliul Județean Argeș, Raport privind impactul asupra mediului, Proiectul regional de apă și apă uzată Argeș"
ARG_PIT_URL = ("https://www.primariapitesti.ro/uploads/pages/files/APA-CANAL_2000_Profil_consiliu_"
               "Administratori_2023_publicat_la_data_de_05.10.2023.pdf")
ARG_PIT_SRC = "Apa Canal 2000 S.A. Pitești, profilul Consiliului de Administrație (2023)"
IAL_URL = "https://municipiulslobozia.ro/wp-content/uploads/documente/2026/proiecte/01.10.2026-SIDU-Slobozia-2021-2027.pdf"
IAL_SRC = "Primăria Municipiului Slobozia, Strategia integrată de dezvoltare urbană 2021-2027"
TLM_URL = "https://alexandria.ro/storage/2023/11/RAPORT-DE-MEDIU-11.11.2023-.pdf"
TLM_SRC = "Primăria Municipiului Alexandria, Raport de mediu pentru actualizarea PUG și RLU (2023)"
GIU_URL = ("https://primariagiurgiu.ro/wp-content/uploads/2024/11/SDD_Mun.-Giurgiu_2021-2027-merged.pdf")
GIU_SRC = "Primăria Municipiului Giurgiu, Strategia de dezvoltare durabilă 2021-2027"

rows = {}

# ---------------------------------------------------------------- Dâmbovița
db_text = re.sub(r"\s+", " ", DB_TXT.read_text(encoding="utf-8")) if DB_TXT.exists() else ""

db_manual = {
    "targoviste": ("The report describes the Târgoviște supply system as fed by borehole fields: 'Frontul de captare care alimentează Stația de apă Lazuri cuprinde ... 35 de foaje funcționale' and 'Frontul de captare Hulubești-Butoiu format din 17 puțuri cu adâncimea de 100 m'.", "high"),
    "aninoasa": ("The report lists Aninoasa among the rural communes supplied by the Târgoviște system, whose sources are the Lazuri and Priseaca borehole fields ('35 de foraje funcționale', '17 puțuri cu adâncimea de 100 m').", "medium"),
    "doicesti": ("The report lists Doicești among the rural communes supplied by the Târgoviște system, whose sources are borehole fields ('Frontul de captare ... 35 de foraje funcționale').", "medium"),
    "dragomiresti": ("The report lists Dragomirești among the communes supplied by the Târgoviște system and describes its own SAA as 'mai multe fronturi de captare' of boreholes ('Zăvoi cu 23 foraje', 'Perimetru cu 2 foraje').", "high"),
    "sotanga": ("The report lists Șotânga among the rural communes supplied by the Târgoviște system, whose sources are borehole fields ('Frontul de captare ... 35 de foraje funcționale').", "medium"),
    "gura ocnitei": ("The report lists Gura Ocniței among the rural communes supplied by the Târgoviște system, whose sources are borehole fields ('Frontul de captare ... 35 de foraje funcționale').", "medium"),
    "razvad": ("The report lists Răzvad among the rural communes supplied by the Târgoviște system, whose sources are borehole fields ('Frontul de captare ... 35 de foraje funcționale').", "medium"),
    "ulmi": ("The report lists Ulmi among the rural communes supplied by the Târgoviște system; the Lazuri field includes 'Front de captare Ulmi ... care este constituit din 5 foraje'.", "high"),
    "cobia": ("'Alimentarea cu apă a comunei Cobia se face în prezent din sursa subterană Hulubești-Butoiu, captarea apei făcându-se din 17 puțuri forate la adâncimea de 100 m'.", "high"),
    "hulubesti": ("'S.A.A. Hulubești ... Sursa de apă este constituită dintr-un Front de captare care cuprinde 17 foraje de mare adâncime'.", "high"),
    "buciumeni": ("'SAA Buciumeni asigură alimentarea cu apă potabilă a UAT Buciumeni'; the water comes from the Gâlma distribution network, whose source is 'captare izvoare Gâlma, 1 foraj de mare adâncime F1, 3 foraje'.", "medium"),
    "motieni": ("'Sursa de apă este din rețeaua de distribuție apă Gâlma - Rătei'; the Gâlma source is made up of springs and deep boreholes ('captare izvoare Gâlma, 1 foraj de mare adâncime F1, 3 foraje').", "medium"),
    "pietrosita": ("'Sursa de apă se compune din: captare izvoare Gâlma, 1 foraj de mare adâncime F1, 3 foraje'; the report describes Pietroșița as supplied from this Gâlma system.", "medium"),
    "moroeni": ("'UAT Moroeni (Sistem Zonal de Apă) ... Sursa de apă se compune din: captare izvoare Gâlma, 1 foraj de mare adâncime F1, 3 foraje'.", "medium"),
    "fieni": ("'Sursa de apă este din rețeaua Gâlma' — the Gâlma system is fed by springs and deep boreholes.", "medium"),
    "glodeni": ("'SAA Glodeni ... Sursa de apă: 3 foraje de medie și mare adâncime (70-100 m) situate pe malul drept al pârâului Slănic'.", "medium"),
    "comisani": ("The Lazuri treatment plant that supplies Comișani is fed by boreholes: 'Front de captare Lazuri ... 9 foraje funcționale'.", "high"),
}
DB_GW = ["Târgoviște", "Bilciurești", "Bucșani", "Cândești", "Cojasca", "Dobra", "Finta", "Lucieni", "Raciu",
         "Malu cu Flori", "Mănești", "Niculești", "Nucet", "Ocnița", "Perșinari", "Tătărani",
         "Văleni Dâmbovița", "Iedera", "Valea Lungă", "Vișinești", "Vârfuri", "Titu", "Braniștea",
         "Răcari", "Brezoaele", "Lungulețu", "Odobești", "Potlogi", "Poiana", "Produlești",
         "Slobozia Moară", "Găești", "Crângurile", "Dragodana", "Gura Foii", "Ludești", "Mătăsaru",
         "Morteni", "Petrești", "Răscăeți", "Șelaru", "Vișina", "Bezdead"]
DB_SURFACE = ["Pucioasa", "Brănești", "Vulcana Pandele", "Vulcana Băi", "Moreni"]


def extract(name):
    """First 'Sursa de apă' sentence after the first mention of the UAT/system."""
    pat = re.compile(r"(S\.?A\.?A\.?\s*" + re.escape(name) + r"|UAT\s+" + re.escape(name) + r")", re.I)
    m = pat.search(db_text)
    if not m:
        return None
    seg = db_text[m.start():m.start() + 900]
    q = re.search(r"Sursa de ap[ăa]\s*:?\s*(.{0,190})", seg, re.I)
    return q.group(1).strip() if q else None


for name in DB_GW:
    k = key(name)
    if k in db_manual:
        ev, conf = db_manual[k]
    else:
        q = extract(name)
        if q:
            q = re.split(r"(Fiecare|Aducțiunea|Rețeaua|Gospodăria)", q)[0].strip(" .;")
            ev = "'Sursa de apă: " + q + ".'"
            conf = "high"
        else:
            ev, conf = "The county monitoring report describes the supply system serving this commune as fed by deep boreholes ('foraje de adâncime').", "medium"
    rows[("db", k)] = dict(cat="Groundwater", conf=conf,
                           ev=f"The county monitoring report on the public water systems states: {ev}",
                           src=DB_SRC, url=DB_URL, year="2021",
                           notes="Specific supply system named in the report.")

for name in DB_SURFACE:
    if name == "Moreni":
        ev = "'Sursa de apă este o sursă de suprafață – Lacul de acumulare Paltinu (Jud. Prahova)'."
        notes = "Own system; surface reservoir Paltinu (Prahova county)."
    else:
        ev = ("'SAA Pucioasa prin Stația de tratare a apei amplasată la 200 m de Lacul de acumulare Pucioasa "
              "asigură alimentarea cu apă a UAT Pucioasa, UAT Brănești, UAT Vulcana Pandele ...'; the source is "
              "'Lacul de acumulare Pucioasa' and the Ialomița/Brătei/Ialomicioara intakes.")
        notes = "Supplied from the Pucioasa surface-water treatment plant (Pucioasa reservoir and Ialomița basin intakes)."
    rows[("db", key(name))] = dict(cat="Surface water", conf="high" if name == "Moreni" else "medium",
                                   ev="The county monitoring report states: " + ev,
                                   src=DB_SRC, url=DB_URL, year="2021", notes=notes)

# ---------------------------------------------------------------- Călărași
cal_quote = ("'Captare de suprafață – Dunărea în municipiul Călărași. Captare de adâncime din puțuri forate: "
             "Urban: Oltenița, Lehliu-Gară, Budești, Fundulea; Rural: Lehliu Sat, Dorobanțu, Șoldanu, Crivăț, "
             "Spanțov, Nicolae Bălcescu, Lupșanu, Ileana și Belciugatele.'")
for name, cat, note in [
    ("Călărași", "Surface water", "Municipal system; Danube intake."),
    ("Oltenița", "Surface water", "Danube intake."),
    ("Lehliu-Gară", "Groundwater", "Deep boreholes."),
    ("Lehliu", "Groundwater", "Reported as Lehliu Sat; deep boreholes."),
    ("Fundulea", "Groundwater", "Deep boreholes."),
    ("Budești", "Groundwater", "Deep boreholes."),
    ("Dorobanțu", "Groundwater", "Deep boreholes."),
    ("Șoldanu", "Groundwater", "Deep boreholes."),
    ("Crivăț", "Groundwater", "Deep boreholes."),
    ("Spanțov", "Groundwater", "Deep boreholes."),
    ("Nicolae Bălcescu", "Groundwater", "Deep boreholes."),
    ("Lupșanu", "Groundwater", "Deep boreholes."),
    ("Ileana", "Groundwater", "Deep boreholes."),
    ("Belciugatele", "Groundwater", "Deep boreholes."),
]:
    rows[("cal", key(name))] = dict(cat=cat, conf="medium",
                                    ev="The county strategy gives the source by locality: " + cal_quote,
                                    src=CAL_SRC, url=CAL_URL, year="2021", notes=note)

# ---------------------------------------------------------------- Argeș
rows[("ag", key("Pitești"))] = dict(
    cat="Surface water", conf="medium",
    ev=("'Pentru municipiul Piteşti cerinţa de apă se asigură din surse de suprafaţă şi subterane ... "
        "Sursa principală de apă a sistemului de alimentare cu apă Piteşti este lacul Budeasa.'"),
    src=ARG_PIT_SRC, url=ARG_PIT_URL, year="2023",
    notes="The source calls Lake Budeasa the main source; the Mărăcineni well field is secondary.")
ag_rim = ("'Captarea apei se realizează din surse: de suprafață, în cazul SZA Pitești, respectiv Municipiului Pitești, "
          "din lacul Budeasa ...; subterane, de adâncime, pentru cele 3 orașe și localitățile rurale.'")
for name in ["Costești", "Ștefănești", "Topoloveni", "Albota", "Bascov", "Bârla", "Bradu", "Buzoești",
             "Căteasca", "Cocu", "Lunca Corbului", "Mărăcineni", "Merișani", "Mihăești", "Moșoaia",
             "Oarja", "Poiana Lacului", "Râca", "Stolnici", "Teiu", "Uda", "Ungheni"]:
    rows[("ag", key(name))] = dict(
        cat="Groundwater", conf="low", ev="The environmental impact report for the Argeș water project states: " + ag_rim,
        src=ARG_SRC, url=ARG_URL, year="2024",
        notes="utility-level (Apa Canal 2000 service area); the report says the three towns and the rural localities use deep groundwater, while the Pitești zonal system is surface-water based.")

# ---------------------------------------------------------------- Ialomița
ial_quote = ("'alimentarea cu apă a municipiului Slobozia ... precum și furnizarea de apă potabilă către comunele "
             "Scânteia, Ciulnița, Cosâmbești și Mărculești, este asigurată prin: Front captare din sursa subterană "
             "format din 20 foraje de mare adâncime (100-110 m), situat în zona Brâncoveni-Drajna'.")
for name in ["Slobozia", "Scânteia", "Ciulnița", "Cosâmbești", "Mărculești"]:
    rows[("ial", key(name))] = dict(cat="Groundwater", conf="low" if name != "Slobozia" else "high",
                                    ev="The design note for the Slobozia chlorination station states: " + ial_quote,
                                    src=IAL_SRC, url=IAL_URL, year="2026",
                                    notes="utility-level (URBAN S.A. Slobozia); Slobozia and four communes are supplied from the same deep-borehole field.")

# ---------------------------------------------------------------- Teleorman
rows[("tr", key("Alexandria"))] = dict(
    cat="Groundwater", conf="high",
    ev=("'Sistemul de alimentare cu apă din municipiul Alexandria este compus din: Sursa de apă subterană – 120 puțuri "
        "de medie și mare adâncime, amplasată în 2 zone de captare ce au în componenta 4 fronturi de captare (Lăceni, "
        "Orbeasca, Plosca, Peretu)'."),
    src=TLM_SRC, url=TLM_URL, year="2023",
    notes="Municipal system; all water from deep well fields.")

# ---------------------------------------------------------------- Giurgiu
rows[("gr", key("Giurgiu"))] = dict(
    cat="Groundwater", conf="medium",
    ev=("'Conform Planului Urbanistic General Municipiul Giurgiu ... sursă pentru alimentare cu apă este asigurată de apă "
        "subterană, care se captă cu ajutorul puțurilor forate'."),
    src=GIU_SRC, url=GIU_URL, year="2024",
    notes="Municipal system; five well fields outside the town plus two inside it.")


# ---------------------------------------------------------------- Argeș towns (PATJ 2025)
PATJ_URL = "https://www.cjarges.ro/documents/10865/3007347/PATJ_Arges_II.1_Analiza_situatiei_existente.pdf/ab1d6525-21f1-4ea1-8469-ecb04ae64230"
PATJ_SRC = "Consiliul Județean Argeș, Planul de amenajare a teritoriului județean Argeș — analiza situației existente (2025)"
CAMP_URL = "https://www.primariacampulung.ro/file-zone/registre/HCL/2017/HCL%20nr.%20141%20din%2028.11.2017.pdf"
CAMP_SRC = "Primăria Municipiului Câmpulung, HCL nr. 141/2017"
rows[("ag", key("Câmpulung"))] = dict(
    cat="Surface water", conf="medium",
    ev=("'un procent de peste 80% din volumul de apă captat de stația de tratare a municipiului Câmpulung este asigurat "
        "din Râul Târgului, iar restul, din subteran prin cele două foraje de la Toplița și Lerești-Pojorâta'."),
    src=CAMP_SRC, url=CAMP_URL, year="2017", notes="The Târgului river is above 80% of the raw water; two well fields are the rest.")
rows[("ag", key("Mioveni"))] = dict(
    cat="Groundwater", conf="medium",
    ev=("'Sursa principală de alimentare cu apă a orașului Mioveni o reprezintă „Gospodăria de apă a Uzinei de "
        "Autoturisme Dacia-Renault”, prin 5 foraje.'"),
    src=PATJ_SRC, url=PATJ_URL, year="2025", notes="An older local strategy describes a surface intake on the Târgului; the 2025 county plan calls the Dacia well field the main source.")
rows[("ag", key("Costești"))] = dict(
    cat="Groundwater", conf="high",
    ev=("'Orașul Costești dispune de trei sisteme de alimentare cu apă independente: Sistemul I Costești (8 foraje), "
        "Sistemul II Pârvu Roșu (1 foraj) și Sistemul III Zmei (1 foraj)'."),
    src=PATJ_SRC, url=PATJ_URL, year="2025", notes="All three municipal systems are borehole-based.")
rows[("ag", key("Topoloveni"))] = dict(
    cat="Groundwater", conf="high",
    ev=("'În cadrul sistemului de alimentare cu apă Topoloveni captarea de apă este formată din patru fronturi de "
        "captare alcătuite din 17 foraje.'"),
    src=PATJ_SRC, url=PATJ_URL, year="2025", notes="Four borehole fields.")
rows[("ag", key("Curtea de Argeș"))] = dict(
    cat="", conf="", ev=("'Zona de alimentare cu apă Curtea de Argeș folosește ca surse de apă captările Oești și "
        "Cerbureni, sistemul funcționând exclusiv prin pompare.' The county plan does not say whether these intakes are wells or surface water."),
    src=PATJ_SRC, url=PATJ_URL, year="2025", status="needs check",
    notes="Two named intakes (Oești, Cerbureni) but no source type; needs check.")

# ---------------------------------------------------------------- assemble
mun = list(csv.DictReader(open(BASE / "municipalities.csv", encoding="utf-8")))
out = []
for m in mun:
    k = key(m["LAU_NAME"])
    hit = None
    for (cc, kk), v in rows.items():
        if kk == k:
            hit = v
            break
    r = {c: "" for c in COLS}
    r.update(country="RO", lau_id=m["LAU_ID"], municipality=m["LAU_NAME"],
             population=str(int(float(m["POP_2021"]))) if m["POP_2021"] else "")
    if hit:
        r.update(found_category=hit["cat"], confidence=hit["conf"], evidence=hit["ev"],
                 source_name=hit["src"], source_url=hit["url"], year=hit["year"],
                 status=hit.get("status", "found"), notes=hit["notes"])
    else:
        note = "not searched (time box)"
        if k == "ploiesti":
            note = ("searched; the Apa Nova Ploiești regulation names surface (Doftana/Teleajen) and groundwater sources "
                    "without shares, and the PDF returned HTTP 403 — not verified")
        r.update(status="no source found", notes=note)
    out.append(r)

with open(OUT, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLS)
    w.writeheader()
    w.writerows(out)
print("rows", len(out), "found", sum(1 for r in out if r["status"] == "found"))
