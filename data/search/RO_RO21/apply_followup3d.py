#!/usr/bin/env python3
"""Fourth pass of the Nord-Est (RO21) search: Bacau, Botosani, Vaslui and Neamt.

Only rows that are still `no source found` are touched; every `found` or
`needs check` row of the earlier passes is left exactly as it was.

    python data/search/RO_RO21/apply_followup3d.py
"""
import csv
from pathlib import Path

CSV = Path(__file__).resolve().parents[1] / "RO_RO21.csv"
FIELDS = list(csv.DictReader(open(CSV)).fieldnames)

BAC_MP = "https://adibacau.ro/wp-content/uploads/bsk-pdf-manager/2022/03/Cap_2_Rev1.pdf"
BAC_DSP = "https://aspjbacau.ro/images/stories/file/aprovizionarea%20cu%20apa%20in%20jud%20bacau%202011.pdf"
BAC_NAME = "Direcția de Sănătate Publică Bacău; Actualizare Master Plan județul Bacău"
BT_MP = "https://www.apabotosani.ro/documente/masterplan/Cap%202%20-%20Analiza%20situatiei%20existente_febr%202016.pdf"
BT_NAME = "Actualizare Master Plan, județul Botoșani, cap. 2"
VS_AN10 = ("https://anmap.gov.ro/documents/29689/71289772/"
           "AQUAVAS%20SA%20-%20Anexa%2010_Descrierea%20detaliata%20a%20proiectului.pdf")
VS_NAME = ("Studiu de fezabilitate, Proiectul regional de dezvoltare a infrastructurii de apă "
           "și apă uzată din județul Vaslui (anexa 10, descrierea detaliată a proiectului)")
NT_NAME = ("Compania Județeană APA SERV S.A. (Neamț regional water operator), public systems page")
NT_URL = "https://www.apaserv.eu/sistemele-publice-de-alimentare-cu-apa-si-de-canalizare/"

ROWS = {}

# --- Bacau: communes with no public system (master plan ch. 2) ----------------------
# the plan's own list of the 21 communes without a water system, and the county
# public-health report's statement of how the rural population is supplied.
NO_SYSTEM_EV = (
    "The county master plan lists this commune among the 21 that have no public drinking-water "
    "system (source text: \"În prezent 21 comune nu deţin sisteme de alimentare cu apă potabilă, "
    "acestea fiind Agăș, Bârsănești, Berești-Tazlău, Blăgești, Bogdănești, Damienești, Filipeni, "
    "Gârleni, Glăvănești, Horgești, Odobeşti, Onceşti, Parincea, Plopana, Racova, Roşiori, "
    "Secuieni, Solonţ, Stăniseşti, Strugari, Vultureni\"), and the county public-health report "
    "describes rural supply as central plants on deep sources or \"fantani individuale, fantani "
    "publice si izvoare captate\" (individual wells, public wells and captured springs)."
)
NO_SYSTEM_NOTE = (
    "two-step reading: the master plan gives no system and no capture front for the commune "
    "(data year 2012), and the county public-health report describes rural supply as deep wells "
    "and individual wells/springs. Not a per-commune intake; the commune may have been connected "
    "since 2012. Reverse to `no source found` if only supply evidence is wanted."
)
for lid in ("21007", "21454", "21338", "21506", "21560", "22488", "22781", "22941", "26353",
            "23868", "24089", "24427", "24711", "24999", "25362", "25488", "25521", "25629",
            "26118"):
    ROWS[lid] = dict(
        found_category="Groundwater", confidence="low", evidence=NO_SYSTEM_EV,
        source_name=BAC_NAME, source_url=BAC_MP, year="2012", status="found",
        notes=NO_SYSTEM_NOTE)

ROWS["21196"] = dict(  # Balcani
    found_category="Groundwater", confidence="low",
    evidence=("The county master plan's system sheet for Balcani records that the commune's water "
              "is abstracted through drilled wells, now out of use (source text: \"Apa este captată "
              "prin intermediul puţurilor forate, care în prezent sunt abandonate\"), and the system "
              "does not work (\"Sistemul de alimentare Balcani ... nu funcţionează\")."),
    source_name=BAC_NAME, source_url=BAC_MP, year="2012", status="found",
    notes=("the communal system is abandoned, so the population draws on its own wells; the source "
           "type is the drilled wells named for the commune. Two-step reading, not a per-commune "
           "operating intake."))

ROWS["24338"] = dict(  # Parjol
    found_category="Groundwater", confidence="low",
    evidence=("The county master plan records that Parjol has no drinking-water system and that the "
              "boreholes drilled under HG 577 were stopped in 2003 (source text: \"Comuna Pârjol nu "
              "deţine sistem de alimentare cu apă potabilă ... În prezent forajele sunt colmatate\"), "
              "and the county public-health report describes rural supply as deep wells and "
              "individual wells/springs."),
    source_name=BAC_NAME, source_url=BAC_MP, year="2012", status="found",
    notes=("two-step reading: no working public system; the commune's own boreholes are silted up "
           "and rural households use wells. Not a per-commune operating intake."))

ROWS["26289"] = dict(  # Zemes
    found_category="Surface water", confidence="medium",
    evidence=("The county master plan's sheet for the Zemeș system names only surface captures "
              "(source text: \"Apa este captată prin intermediul următoarelor captări de suprafaţă: "
              "Baraj Holmu, Izvoare Geamăna, Sursa Scurtu\"), treated at the Bolătău plant."),
    source_name="Actualizare Master Plan, județul Bacău, cap. 2", source_url=BAC_MP,
    year="2012", status="found", water_body="Holmu reservoir (Baraj Holmu)",
    notes=("the plan itself classes all three captures as surface; the two springs (Geamăna, "
           "Scurtu) are captured springs, but the reservoir is listed first and the plan calls the "
           "set surface. Coordinates not given in the plan."))

ROWS["20359"] = dict(  # Letea Veche
    found_category="Surface water", confidence="low",
    evidence=("The master plan lists Letea Veche among the localities connected to the Bacău "
              "regional system (source text: \"Localităţile legate la reţeaua centrală de "
              "distribuţie a apei potabile ... erau: ... Letea Veche\"), and that system takes 800 l/s "
              "from the Barați surface plant against 234 l/s from the Gherăiești, Mărgineni and "
              "Hemeiuș well fields (table 2.10.1.1-1)."),
    source_name="Actualizare Master Plan, județul Bacău, cap. 2", source_url=BAC_MP,
    year="2012", status="found", water_body="Barați (Siret)",
    notes=("system-level: the commune has no sheet of its own; it is on the list of localities fed "
           "from the Bacău system, whose capacities are 77% surface (800 of 1,034 l/s). The Siret "
           "is not named in the table (the plant is called Barați); water body left as the plant's "
           "name only."))

ROWS["20466"] = dict(  # Margineni
    found_category="", confidence="",
    evidence=("The master plan lists Mărgineni among the localities connected to the Bacău regional "
              "system, while the Mărgineni I and II well fields (44 boreholes, 62 l/s) lie in the "
              "commune and feed Bacău city. The sheet gives no capture of the commune's own network."),
    source_name="Actualizare Master Plan, județul Bacău, cap. 2", source_url=BAC_MP,
    year="2012", status="needs check",
    notes=("the commune both hosts well fields that supply Bacău and appears on the list of "
           "localities connected to the Bacău system; the plan does not say which of the two feeds "
           "the commune, so no category is written."))

ROWS["23449"] = dict(  # Manastirea Casin
    found_category="", confidence="",
    evidence=("The master plan records that the Mănăstirea Cașin system was still under construction "
              "(source text: \"În prezent, este în execuţie proiectul de realizarea a sistemului de "
              "alimentare cu apă ... Captarea apei brute se realizează prin intermediul a două "
              "captări (râul Cașin şi pârâul Ghioina)\")."),
    source_name="Actualizare Master Plan, județul Bacău, cap. 2", source_url=BAC_MP,
    year="2012", status="needs check",
    notes=("the planned source is surface (Cașin river, Ghioina stream), but the plan describes the "
           "system as under construction, so it is not recorded as an operating source. Check the "
           "commune's own site for the commissioning."))

ROWS["21418"] = dict(  # Berzunti
    found_category="", confidence="",
    evidence=("The master plan states that Berzunți has no water system and that works under way "
              "provide a drainage capture (source text: \"Comuna Berzunți nu deţine sistem de "
              "alimentare cu apa ... Realizarea sistemului de alimentare cu apă în localităţile "
              "Berzunti şi Dragomir (dren Q=0.4l/s)\")."),
    source_name="Actualizare Master Plan, județul Bacău, cap. 2", source_url=BAC_MP,
    year="2012", status="needs check",
    notes=("no operating system in 2012; a 0.4 l/s drain was being built, which would be "
           "groundwater if commissioned. not enough for a category."))

ROWS["26029"] = dict(  # Urechesti
    found_category="", confidence="",
    evidence=("The master plan's Urechești sheet says the system serves all villages of the commune "
              "but names no capture (source text: \"Sistemul de alimentare cu apă deserveşte toate "
              "satele comunei şi cuprinde două gospodării de apă\")."),
    source_name="Actualizare Master Plan, județul Bacău, cap. 2", source_url=BAC_MP,
    year="2012", status="needs check",
    notes="a public system exists but its source is not stated in the plan.")

# documented negatives in the same chapter
for lid, extra in (("21597", "Brusturoasa"), ("20607", "Gura Văii"), ("25692", "Tamași")):
    ROWS[lid] = dict(
        found_category="", confidence="",
        evidence=(f"The county master plan's chapter on the existing water systems (55 systems, one "
                  f"section each) has no system sheet and no capture front for {extra}, and the "
                  f"county public-health report names no plant there."),
        source_name="Actualizare Master Plan, județul Bacău, cap. 2", source_url=BAC_MP,
        year="2012", status="no source found",
        notes=("searched the master plan's per-system sheets and the 2011/2025 county reports; the "
               "commune is not among the 68 UATs served by a public system in 2012 and no later "
               "document read here names its source."))

# --- Botosani ---------------------------------------------------------------------
ROWS["36453"] = dict(  # Bucecea town
    found_category="Surface water", confidence="medium",
    evidence=("The county master plan states that the Bucecea reservoir supplies the Bucecea water "
              "treatment plant (source text: \"Lacul Bucecea furnizeaza apa bruta statiei de tratare "
              "Bucecea si apoi statiei de tratare Catamarasti\") and that the town has a centralised "
              "supply serving about 70% of its population."),
    source_name=BT_NAME, source_url=BT_MP, year="2016", status="found",
    water_body="Bucecea reservoir (Siret)",
    notes="the reservoir is on the Siret; the town is served from its treatment plant.")

BT_EV = (
    "The county master plan's chapter for this commune states that it has no centralised drinking-"
    "water system (source text: \"Localităţile componente ale comunei ... nu dispun în prezent de "
    "sisteme centralizate de alimentare cu apă potabilă\") and the same chapter says that most of "
    "the rural population uses wells drawing on the phreatic aquifer (\"Mare parte din populatia "
    "rurala folosesc apa dinb fantani ... exploateaza acviferul freatic\")."
)
for lid in ("40035", "37672", "39612"):
    ROWS[lid] = dict(
        found_category="Groundwater", confidence="low", evidence=BT_EV,
        source_name=BT_NAME, source_url=BT_MP, year="2016", status="found",
        notes=("two-step reading: the master plan gives no system and no intake for the commune "
               "(2016 data), and the county statement says rural households use wells in the "
               "phreatic aquifer. Not a per-commune intake; the commune may have been connected "
               "since."))

# --- Vaslui: supply zones of the regional project (annex 10) ----------------------
VS_EV = (
    "The feasibility study's existing-situation table gives the source of every supply zone of the "
    "project area; for this zone it records a groundwater capture (source text: \"{cap}\"). The same "
    "table proposes to abandon the small source in favour of the zonal Vaslui system."
)
VS_NOTE = ("zone-level: the study's table for {zone}; boreholes and drainage galleries are "
           "groundwater. The 2014 study plans to replace the source with the Vaslui surface system, "
           "so the connection may since have been made.")
for lid, zone, cap in (
        ("167071", "Zăpodeni", "captare subterana: dren si 1 foraj, debitul total disponibil este de Q=1,8 l/s"),
        ("162452", "Bălteni", "captare subterana: 4 foraje; captare subterana: 1 foraj"),
        ("163379", "Delești", "captare subterana: 2 foraje"),
        ("166057", "Ștefan cel Mare", "captare subterana: 2 foraje"),
        ("164393", "Ivănești", "captare subterana: 3 foraje, debit total disponibil este de 3,6 l/s"),
        ("165611", "Pungești", "captare subterana: 2 foraje, debitul total disponibil este de 2,0 l/s"),
        ("165130", "Oșești", "captare subterana: 2 foraje, debitul total disponibil este de 1,8 l/s")):
    ROWS[lid] = dict(
        found_category="Groundwater", confidence="medium",
        evidence=VS_EV.format(cap=cap), source_name=VS_NAME, source_url=VS_AN10,
        year="2014", status="found", notes=VS_NOTE.format(zone=zone))

ROWS["167277"] = dict(  # Cozmesti
    found_category="", confidence="",
    evidence=("The feasibility study's table for ZAA Cozmești records no source of its own "
              "(source text: \"nu există\") and only plans to supply the zone from the Vaslui "
              "system (\"asigurarea debitului necesar zonei din sursa sistemului Vaslui\")."),
    source_name=VS_NAME, source_url=VS_AN10, year="2014", status="needs check",
    notes=("no source is recorded for the commune; the plan only proposes connecting it to the "
           "Vaslui system, whose sources are surface. Not enough for a category."))

# --- Neamt ------------------------------------------------------------------------
ROWS["121876"] = dict(  # Bozieni
    found_category="Groundwater", confidence="medium",
    evidence=("The Neamț operator describes its Ruginoasa local system as three drilled wells whose "
              "water supplies Ruginoasa and Bozieni (source text: \"Captarea Ruginoasa (sistem local-"
              "captare proprie) – are în componență 3 puţuri forate ... de unde sunt alimentaţi "
              "consumatorii din localităţile Ruginoasa şi Bozieni\")."),
    source_name=NT_NAME, source_url=NT_URL, year="undated", status="found",
    notes="the commune is supplied from the Ruginoasa well field; drilled wells are groundwater.")


def main():
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    changed = 0
    for r in rows:
        new = ROWS.get(r["lau_id"])
        if new is None:
            continue
        if r["status"] not in ("no source found",):
            raise SystemExit(f"refusing to overwrite {r['municipality']} ({r['status']})")
        if r["notes"] != "not searched (time box)":
            print("note: replacing notes on", r["municipality"], "->", r["notes"][:40])
        for k, v in new.items():
            r[k] = v
        if "water_body" not in new:
            r["water_body"] = r["water_body_lat"] = r["water_body_lon"] = ""
        changed += 1
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print("rows changed:", changed)


if __name__ == "__main__":
    main()
