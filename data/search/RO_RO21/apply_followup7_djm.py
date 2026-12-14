#!/usr/bin/env python3
"""Seventh pass: the county environment agencies' (DJM, ANMAP) document libraries.

Each county's DJM publishes, per commune, the environmental permits („autorizația de
mediu”, activity code CAEN 3600 „captarea, tratarea și distribuția apei”) and the
memorii de prezentare of the communes' water projects. The permits carry a
„Sursa de apă” block that names the intake and its kind, which is exactly the
evidence this file was missing for the communes whose county master plan records
no system (Suceava 2014 plan) or whose county report does not describe them.

Read with /tmp/opencode/djm_index.py (media index of the five DJMs), then the
documents were screened with pdftotext and Tesseract (Romanian model) for the
scanned permits; the quotes below are the permits' wording with the diacritics
restored where the PDF's font encoding drops them.

    python data/search/RO_RO21/apply_followup7_djm.py
"""
import csv
from pathlib import Path

CSV = Path(__file__).resolve().parents[1] / "RO_RO21.csv"
FIELDS = list(csv.DictReader(open(CSV)).fieldnames)

SV = "https://djmsv.anmap.gov.ro/wp-content/uploads/sites/59"
VS = "https://djmvs.anmap.gov.ro/wp-content/uploads/sites/63"
NT = "https://djmnt.anmap.gov.ro/wp-content/uploads/sites/67"
BC = "https://djmbc.anmap.gov.ro/wp-content/uploads/sites/14"

DJMSV = "Direcția Județeană de Mediu Suceava (ANMAP), autorizații și proiecte de mediu ale comunelor"
DJMVN = "Direcția Județeană de Mediu Vaslui (ANMAP), autorizații și proiecte de mediu ale comunelor"
DJMNT = "Direcția Județeană de Mediu Neamț (ANMAP), autorizații și proiecte de mediu ale comunelor"

# lau_id: (category, confidence, evidence, source_name, source_url, year, notes, water_body)
ROWS = {
    # ---------------- Suceava ----------------
    "148453": (  # Fântânele
        "Groundwater", "high",
        "The commune's environmental permit for its drinking-water system (AM 338/10.12.2025) "
        "describes the source in a „Surse apă” block: „Sursa de apă Fântânele, care deservește cu "
        "apă potabilă comuna Fântânele … este compusă din 11 puțuri, grupate în 5 zone de captare” "
        "(\"the Fântânele water source, which supplies the commune of Fântânele with drinking water, "
        "consists of 11 wells grouped in 5 capture zones\"). The permit then lists the wells with "
        "their depths (zone C1: well PF1, 120 m).",
        DJMSV,
        f"{SV}/2026/01/AM-338-din-10.12.2025-COMUNA-FANTANELE-ALIMENTARE-CU-APA-RETEA-DE-CANALIZARE-"
        "STATIE-DE-EPURARE-IN-SISTEM-CENTRALIZAT.pdf",
        "2025",
        "permit-level: the operator's own list of the commune's 11 wells in 5 capture zones "
        "(Q = 7,8 l/s installed, 5,1 l/s exploited); no surface intake appears. Read by OCR "
        "(the permit is a scan), no figure taken from a doubtful token.",
        ""),
    "148729": (  # Frumosu
        "Groundwater", "medium",
        "The commune's environmental permit for the water service (AM 116/13.05.2025) gives the "
        "source as „Sursa de apă – Front de captare pe malul stâng al râului Moldovița, alcătuit din "
        "3 chesoane echipate cu pompe submersibile. Puțurile au un diametru de 3000 mm și adâncime "
        "de 8 m” (\"water source: a capture front on the left bank of the Moldovița, made of 3 "
        "caissons fitted with submersible pumps; the wells are 3,000 mm across and 8 m deep\").",
        DJMSV,
        f"{SV}/2025/08/AM-116-din-13.05.2025-Comuna-Frumosu.pdf",
        "2025",
        "permit-level: three shallow (8 m) wells in the river bank; the permit calls them „puțuri” "
        "(wells) and gives no infiltration/injection works, so they are counted as groundwater and "
        "not as bank filtration. Read by OCR (scan): the depth and the river name are the permit's "
        "own words, no figure taken from a doubtful token.",
        ""),
    "148916": (  # Grămești
        "Groundwater", "low",
        "The commune's environmental permit (AM 102/28.04.2026) states: „Sursa de alimentare cu apă "
        "este rețeaua de alimentare cu apă a orașului Siret, prin intermediul unui cămin de racord. "
        "Debitul sursei este de 4,36 l/s” (\"the water supply source is the water network of the "
        "town of Siret, through a connection chamber\"). Siret's own main source in this file is the "
        "Austriac dug well („Puțul Austriac reprezintă principala sursă de apă a orașului Siret”).",
        DJMSV,
        f"{SV}/2026/04/AM-102-din-28.04.2026-Comuna-Gramesti-Alimentare-cu-apa-sistem-canalizare-ape-uzate.pdf",
        "2026",
        "utility-level: the commune buys its water from the Siret town network, whose source is "
        "groundwater (the Austriac well, already in this file under Oraș Siret). Two-step reading: "
        "the permit names the network, the ACET study names Siret's well. Read by OCR (scan).",
        ""),
    "151479": (  # Horodnic de Sus
        "Groundwater", "low",
        "The commune's environmental permit (AM 333/24.09.2024) gives: „Sursa de apă – Branșament la "
        "conducta de distribuție a apei în municipiul Rădăuți, conform avizului de branșare și "
        "racordare nr. 534/2020 emis de ACET SA Suceava” (\"water source: connection to the water "
        "distribution main of Rădăuți municipality\"). Rădăuți's source in this file is the Măneuți "
        "well field of 36 wells („Apa brută este captată din sursa subterană situată de-a lungul "
        "râului Suceava”).",
        DJMSV,
        f"{SV}/2025/08/AM-333-din-24.09.2024-COMUNA-HORODNIC-DE-SUS-Alimentare-cu-apa-canalizare-in-sistem-centralizat.pdf",
        "2024",
        "utility-level: the commune is supplied from the Rădăuți town network, whose water comes "
        "from the Măneuți well field (already in this file under Municipiul Rădăuți). Two-step "
        "reading; the permit itself states no kind. Read by OCR (scan).",
        ""),
    "149101": (  # Horodnic de Jos
        "Groundwater", "low",
        "The decision of the environmental screening stage for „Înființare rețea de apă în comuna "
        "Horodnic de Jos” states: „În vederea alimentării cu apă a comunei Horodnic de Jos, "
        "proiectul propune execuția unei branșări a sistemului de alimentare cu apă la rețeaua de "
        "distribuție existentă în comuna Horodnic de Sus” (\"for the water supply of Horodnic de Jos "
        "the project proposes a connection of the water system to the distribution network that "
        "already exists in the commune of Horodnic de Sus\").",
        DJMSV,
        f"{SV}/2025/11/DEI-36-din-02.03.2023-COMUNA-HORODNIC-DE-JOS_Retea-apa.pdf",
        "2023",
        "utility-level, three-step reading: the commune connects to Horodnic de Sus, which the "
        "2024 permit (recorded under Horodnic de Sus) shows is fed from the Rădăuți network, whose "
        "water is the Măneuți well field. No document of the commune names an intake of its own. "
        "Read by OCR (scan).",
        ""),
    "149049": (  # Horodniceni
        "Groundwater", "low",
        "The commune's water-project memorandum („Extindere sistem de alimentare cu apă și "
        "canalizare”, 2026, PNDL) states under „Sursa de apă”: „s-a optat racordarea la rețeaua "
        "existentă (DN300 mm), magistrala ce alimentează cu apă potabilă orașul Suceava, de la sursa "
        "de captare Berchișești” (\"the option taken is the connection to the existing DN300 main "
        "that supplies the town of Suceava with drinking water, from the Berchișești capture "
        "source\").",
        DJMSV,
        f"{SV}/2026/04/Memoriu-de-prezentare_Com-Horodniceni_Extindere-sistem-de-alimentare-cu-apa-si-canalizare.pdf",
        "2026",
        "utility-level: the commune is on the Berchișești–Suceava adduction, i.e. the Berchișești "
        "well field (75 wells) that this file records as Suceava's main source. The branch is made "
        "on that adduction (not on the Mihoveni surface intake), so the kind is groundwater. "
        "Read by OCR (scan).",
        ""),
    "150196": (  # Satu Mare
        "Groundwater", "medium",
        "The commune's memorandum for the change of its water source („Modificare sursă de "
        "alimentare cu apă”, 2025) states: „Noua captare propusă este amplasată tot pe malul drept "
        "al râului Suceava, fiind alcătuită din 4 puțuri de adâncime, rezervor tampon și stație de "
        "pompare” (\"the new capture is also on the right bank of the Suceava and consists of 4 deep "
        "wells, a buffer tank and a pumping station\"), the wells being „puțuri forate de adâncime … "
        "4 bucăți, H = 100 m”; the earlier collector wells „nu au fost interceptate straturile "
        "acvifere” (\"the aquifer layers were not met\").",
        DJMSV,
        f"{SV}/2025/09/Memoriu-de-prezentare-INFIINTARE-INFRASTRUCTURA-DE-APA-SI-APA-UZATA-IN-COMUNA-SATU-MARE.pdf",
        "2025",
        "project-level: the commune's system was built for collector wells that did not reach the "
        "aquifer; the source was changed in 2025 to four 100 m drilled wells, approved by permit "
        "AM 160/03.06.2026. Deep wells, not river water, so groundwater; the river is only the "
        "location of the field.",
        ""),
    "150310": (  # Stroiești
        "Groundwater", "medium",
        "The commune's environmental permit for its water system (AM 140/26.05.2025) gives: "
        "„Surse: aducțiunea Berchișești-Suceava, rețeaua de alimentare cu apă a municipiului "
        "Suceava” and „Branșarea conductei de aducțiune a comunei Stroiești s-a făcut în conducta de "
        "aducțiune Berchișești-Suceava OL DN800 mm” (\"sources: the Berchișești–Suceava adduction, "
        "the water network of Suceava municipality\"; \"the branch of the commune's adduction was "
        "made in the Berchișești–Suceava DN800 adduction\").",
        DJMSV,
        f"{SV}/2025/08/AM-140-din-26.05.2025-Com.-Stroiesti-alimentare-cu-apa-canalizare-epurare.pdf",
        "2025",
        "utility-level: the branch is made specifically in the Berchișești–Suceava adduction, which "
        "carries the Berchișești well field (Suceava's main groundwater source in this file), not in "
        "the town network that also takes the Mihoveni surface water. Read by OCR (scan).",
        ""),
    "147884": (  # Crucea — was needs check
        "Surface water", "medium",
        "The memorandum for the commune's new water and sewerage system (December 2026) states: "
        "„Sursa de alimentare cu apă a sistemului proiectat o constituie captarea de suprafață "
        "existentă, amplasată pe cursul de apă Bârnărel” (\"the water source of the projected system "
        "is the existing surface intake, located on the Bârnărel watercourse\"), and that the raw "
        "water „va fi transportată către stația de tratare proiectată” (\"will be carried to the "
        "projected treatment plant\").",
        DJMSV,
        f"{SV}/2026/12/Memoriu_prezentare_COMUNA-CRUCEA.pdf",
        "2026",
        "resolves the earlier `needs check` (the ACET study described the network but not the "
        "intake). The same memorandum also says of the treatment plant that „apa captată provine "
        "din surse subterane de mică adâncime” (\"the captured water comes from shallow underground "
        "sources\") — the two statements are kept side by side; the intake is explicitly called a "
        "surface capture on a named watercourse, which is what is recorded here. Coordinates in the "
        "document are Stereo 70, not WGS84, so none are given.",
        "Bârnărel (stream)"),
    # ---------------- Vaslui ----------------
    "166770": (  # Vinderei
        "Groundwater", "high",
        "The operator's environmental permit (AM 22/14.05.2026, Serviciul de Gospodărie Comunală "
        "Vinderei, CAEN 3600) states under „Sursa de apă”: „Alimentarea cu apă a localității "
        "Vinderei se realizează prin captarea apei subterane prin intermediul a două foraje, F1 și "
        "F2” (\"the water supply of Vinderei is carried out by capturing groundwater through two "
        "boreholes, F1 and F2\"), F1 being 180 m deep.",
        DJMVN,
        f"{VS}/2026/01/AM-nr.-22-din-14.05.2026-SERVICIUL-DE-GOPODARIE-COMUNALA-VINDEREI-3600.pdf",
        "2026",
        "permit-level: the commune's own water service, two deep boreholes; the permit also gives "
        "one 200 m borehole for the village Bradești. The PDF's font encoding drops the diacritics "
        "(„api”, „forajutui”); the quote is the same wording with normal spelling.",
        ""),
    "165416": (  # Pogana
        "Groundwater", "high",
        "The commune's environmental permit (AM 91/08.12.2025) gives: „Sistemul de alimentare cu apă "
        "în localitatea Pogana: sursa de apă – puț forat, cu adâncimea de 150 m, echipat cu o "
        "electropompă submersibilă” (\"the water system of Pogana: the source is a drilled well "
        "150 m deep\").",
        DJMVN,
        f"{VS}/2025/08/A.M.-nr.-91-din-08.12.2025-COMUNA-POGANA-Alimentare-cu-apa-loc.-Pogana.pdf",
        "2025",
        "permit-level: one 150 m drilled well for the commune's supply. The PDF's font encoding "
        "drops the diacritics; the quote is the same wording with normal spelling.",
        ""),
    "167222": (  # Ibanești
        "Groundwater", "medium",
        "The commune's environmental permit (AM 26/18.05.2026) gives: „Sistemul de alimentare cu apă "
        "în localitatea Mânzați: sursa de apă – 3 foraje, F1 (în conservare) cu adâncimea H = 78 m, "
        "F2 (în conservare) cu adâncimea H = 30 m și F3 cu adâncimea H = 140 m” (\"the water system of "
        "Mânzați: the source is 3 boreholes, F1 and F2 in reserve, F3 at 140 m\"); the 2025 screening "
        "decision for the village Ibanești approves „un front de captare format din două foraje F1 și "
        "F2, cu adâncimea H = 150 m” (\"a capture front of two boreholes, 150 m deep\").",
        DJMVN,
        f"{VS}/2026/01/A.M.-nr.-26-din-18.05.2026-COMUNA-IBANESTI-Alimentare-cu-apa-loc.-Manzati-cod-CAEN-3600.pdf",
        "2026",
        "village-level: the permit covers the Mânzați system (three boreholes, two in reserve); the "
        "commune's second village gets its own two-borehole front under the 2025 decision. Both are "
        "groundwater, but no document gives the share of the whole commune. PDF font encoding drops "
        "the diacritics; the quote is the same wording with normal spelling.",
        ""),
    "165470": (  # Puiești
        "Groundwater", "high",
        "The operator's environmental permit (AM 33/03.06.2024, Serviciul de Gospodărire Comunală "
        "Puiești, CAEN 3600) describes „Sistemul de alimentare cu apă din sursa nouă: două foraje, "
        "F1 și F2, cu adâncimea de 120m … amplasate în lunca râului Tutova” (\"the water system from "
        "the new source: two boreholes, F1 and F2, 120 m deep, in the floodplain of the Tutova\") "
        "and adds: „Sistemul vechi de captare a apei format din 3 izvoare din localitatea Puiești nu "
        "este utilizat” (\"the old capture of 3 springs is not in use\").",
        DJMVN,
        f"{VS}/2025/08/A.M.nr_.33-din-03.06.2024-SERVICIUL-de-GOSPODARIRE-COMUNALA-PUIESTI-CAEN-3600-3700.pdf",
        "2024",
        "permit-level: the commune's public supply; the former spring capture is explicitly no "
        "longer used, so the boreholes are the source. Read by OCR (scan).",
        ""),
    "165817": (  # Roșiești
        "Groundwater", "low",
        "The screening decision for „Înființare sistem de alimentare cu apă” in Roșiești (no. 46, "
        "22.06.2026) states under „Foraje”: „Sursa de apă o constituie acviferul de adâncime captat "
        "prin intermediul a patru foraje” (\"the water source is the deep aquifer, captured through "
        "four boreholes\"), and that the water „va fi preluată din foraje cu ajutorul unei pompe "
        "submersibile” (\"will be taken from the boreholes with a submersible pump\").",
        DJMVN,
        f"{VS}/2026/01/decizia-etapie-de-incadrare-nr.-46-din-22.06.2026-COMUNA-ROSIESTI-Infiintare-sistem-de-alimentare-cu-apa.pdf",
        "2026",
        "project-level: the 2026 decision approves a new communal system whose designed source is "
        "the deep aquifer through four boreholes; the document does not say it is commissioned yet, "
        "and the commune's previous supply is not described. The PDF's font encoding garbles the "
        "diacritics („acviferut de addncime”); the quote is the same wording with normal spelling.",
        ""),
    "166529": (  # Tutova
        "Groundwater", "medium",
        "The commune's PUG environmental report states: „În prezent există rețea de alimentare cu apă "
        "funcțională cu o lungime totală de aproximativ 35 km în localitățile Tutova, Bădeana, "
        "Crivești, Coroiu, Vizureni și Ciortolom, alimentată cu apă extrasă din puțuri forate și "
        "tratată în cadrul stațiilor de tratare” (\"there is a working water network of about 35 km in "
        "Tutova, Bădeana, Crivești, Coroiu, Vizureni and Ciortolom, supplied with water extracted "
        "from drilled wells and treated in the treatment plants\").",
        "Primăria comunei Tutova, Plan urbanistic general — raport de mediu (published by DJM Vaslui)",
        f"{VS}/2025/10/Raport-de-Mediu-_PUG-Tutova_Rev-1.pdf",
        "2025",
        "commune-level: the report covers all six villages of the commune and names drilled wells as "
        "the supply of the whole network; no surface intake is mentioned. Source published in the "
        "county environment agency's library.",
        ""),
    # ---------------- Neamț ----------------
    "122864": (  # Grințieș
        "Groundwater", "high",
        "The commune's environmental permit for its water supply (AM 62/2025, UAT Comuna Grințieș, "
        "CAEN 3600) gives under „Surse”: „acviferul freatic, prin intermediul izvoarelor individuale "
        "și difuze de pe pantele versanților, curs de apă Bistricioara, mal stâng, hm 581” (\"the "
        "phreatic aquifer, through the individual and diffuse springs on the hillsides, Bistricioara "
        "watercourse, left bank\"), and the capture as „izvoare de coastă, în număr de 10 buc; 4 "
        "izvoare sunt captate cu conducte de drenuri” (\"10 hillside springs, 4 of them captured with "
        "drain pipes\").",
        DJMNT,
        f"{NT}/2025/10/AM-62-COMUNA-GRINTIES.pdf",
        "2025",
        "permit-level: the commune's supply is captured springs (counted as groundwater) on the "
        "Bistricioara; no surface intake. Read by OCR (scan).",
        ""),
    "125114": (  # Ghindăoani
        "Groundwater", "high",
        "The commune's environmental permit (AM 18/26.03.2026, UAT Ghindăoani, CAEN 3600) states "
        "under „Captarea”: „Sursa de apă este stratul freatic situat în intravilanul localității … "
        "Captarea s-a executat sub forma unui puț săpat” (\"the water source is the phreatic layer in "
        "the built-up area … the capture was built as a dug well\"), a reinforced-concrete well of "
        "3.00 m inner diameter.",
        DJMNT,
        f"{NT}/2026/04/AM-18-COMUNA-GHINDAOANI.pdf",
        "2026",
        "permit-level: a single dug well in the phreatic aquifer for the commune's supply. "
        "Read by OCR (scan).",
        ""),
    "124028": (  # Rediu — was needs check
        "Groundwater", "medium",
        "The commune's PUG memorandum (chapter 13.1 „Alimentarea cu apă potabilă”) states: "
        "„Alimentarea cu apă potabilă în comuna Rediu se realizează preponderent din surse "
        "subterane, utilizate prin fântâni individuale și, local, prin sisteme centralizate "
        "parțiale … Acestea includ captări subterane, stații de pompare și rețele de distribuție” "
        "(\"drinking-water supply in Rediu is mainly from underground sources, used through individual "
        "wells and, locally, through partial centralised systems … these include underground "
        "captures\").",
        "Primăria comunei Rediu (Neamț), Plan urbanistic general — memoriu general (published by DJM Neamț)",
        f"{NT}/2025/06/MEMORIU-GENERAL_PUG-REDIU-NT.pdf",
        "2026",
        "commune-level, „preponderent” (mainly) is read as a majority. It resolves the earlier "
        "`needs check`, which rested on the operator's statement that Rediu is fed from the Iași "
        "adduction (a Timișești/Prut blend): the PUG describes a commune whose coverage is "
        "incomplete and whose supply is mainly its own wells and small underground captures. The "
        "two statements conflict; this row follows the commune-level one.",
        ""),
    # ---------------- Bacău ----------------
    "21418": (  # Berzunți — was needs check
        "Surface water", "low",
        "The memorandum for the commune's new adduction (2026) states: „În prezent Comuna Berzunți "
        "nu dispune de alimentare cu apă provenită de la un sistem centralizat. Se impune realizarea "
        "unei conducte de aducțiune … cu interconectare în conducta de apă brută Poiana Uzului – "
        "Bacău DN 800” (\"at present Berzunți has no supply from a centralised system; an adduction "
        "is needed … interconnected with the Poiana Uzului – Bacău DN800 raw-water main\"), the "
        "water then being treated in a new plant.",
        "Primăria comunei Berzunți, memoriu de prezentare — conductă de aducțiune (published by DJM Bacău)",
        f"{BC}/2025/07/Memoriu-de-prezentare-mediu-aductiune-Berzunti.pdf",
        "2026",
        "project-level: the commune has no centralised system; the planned source is CRAB's raw "
        "water main from Poiana Uzului, the county's main surface source (Lake Poiana Uzului on the "
        "Uz). Not an operating intake yet — review first if only operating sources are wanted.",
        "Poiana Uzului (raw-water main from the Poiana Uzului reservoir on the Uz)"),
}

# Rows that stay as they are but whose note records what this pass checked.
NOTE_ADD = {
    "96254": ("Ciurea", "APAVITAL's environmental permit for the commune (no. 12/2026) states that "
              "„alimentarea cu apă a comunei Ciurea se realizează cu apă potabilizată în stațiile de "
              "tratare Chirița și Timișești, ce utilizează sursele de apă Prut și Timișești” and that "
              "water is also taken directly from the Iași network; still no share, so the row stays "
              "`needs check`"),
    "123371": ("Păstrăveni", "the commune's PUG risk study (2026) confirms „rețea de distribuție "
               "existentă … prin captarea de la Timișești”, i.e. the same Timișești blend, with no "
               "share; the row stays `needs check`"),
    "20466": ("Mărgineni", "the 2026 memorandum for the new adduction states that „obiectivul … îl "
              "reprezintă asigurarea alimentării cu apă … a comunei Mărgineni prin conectarea "
              "sistemului local la infrastructura regională operată de CRAB S.A.”; it names no "
              "source kind, so the row stays `needs check`"),
}


def main():
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    changed = 0
    for r in rows:
        if r["lau_id"] in ROWS:
            cat, conf, ev, name, url, year, notes, wb = ROWS[r["lau_id"]]
            if r["status"] == "found":
                raise SystemExit(f"refusing to overwrite {r['municipality']} (found)")
            r["found_category"] = cat
            r["confidence"] = conf
            r["evidence"] = ev
            r["source_name"] = name
            r["source_url"] = url
            r["year"] = year
            r["status"] = "found"
            r["notes"] = notes
            r["water_body"] = wb
            r["water_body_lat"] = r["water_body_lon"] = ""
            changed += 1
        elif r["lau_id"] in NOTE_ADD:
            muni, sentence = NOTE_ADD[r["lau_id"]]
            if r["status"] == "found":
                raise SystemExit(f"refusing to touch {muni} (found)")
            if sentence not in r["notes"]:
                r["notes"] = r["notes"].rstrip() + "; " + sentence
                changed += 1
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print("rows changed:", changed)


if __name__ == "__main__":
    main()
