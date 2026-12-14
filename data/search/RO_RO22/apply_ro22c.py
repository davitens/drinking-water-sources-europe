#!/usr/bin/env python3
"""Third pass on RO22 (Sud-Est): Brăila, Galați and Buzău gaps.

Sources (all opened during the pass, see data/search/RO/leads.md):

* Consiliul Județean Brăila, "Strategia judeţeană privind accelerarea dezvoltării
  serviciilor comunitare de utilităţi publice 2020-2026" — chapter 2.1.1.2 describes
  the Brăila zonal system and the Gropeni regional system (both Danube surface water)
  and the localities that have their own drilled-well systems (groundwater).
* Consiliul Județean Galați, water master plan, "Anexa capitol 2" — one sheet (fișă ZAA)
  per commune with a "Sursa: Tip" line ("Subterana" / "Suprafata", number and depth of
  boreholes).
* Consiliul Județean Buzău, same utilities strategy, edition updated in 2026,
  "Anexa 1 (1.1) Situația existentă privind alimentarea cu apă la data de 31.12.2025" —
  one row per UAT with a "Sursa" column.

Only rows that are not already `found` are written; the script asserts that.
"""
from pathlib import Path

import pandas as pd

CSV = Path(__file__).resolve().parents[1] / "RO_RO22.csv"

BRAILA_URL = ("https://www.cjbraila.ro/dm/portal.nsf/"
              "ABBCF4822E7DAE79C22589FE00417F81/$FILE/Strategie%20Braila%20SCUP%202020-2026.pdf")
BRAILA_NAME = ("Consiliul Județean Brăila, Strategia județeană privind accelerarea dezvoltării "
               "serviciilor comunitare de utilități publice 2020-2026")

GALATI_URL = "https://cjgalati.ro/images/stories/formulare/anexe-capitol-2.pdf"
GALATI_NAME = ("Consiliul Județean Galați, Master Planul apă-canal, Anexa capitolului 2 "
               "(fișele ZAA ale comunelor)")

BUZAU_URL = "https://cjbuzau.ro/wp-content/uploads/2026/11/Strategie-forma-actulizata.pdf"
BUZAU_NAME = ("Consiliul Județean Buzău, Strategia județeană privind accelerarea dezvoltării "
              "serviciilor comunitare de utilități publice, Anexa 1 (1.1), situația la 31.12.2025")

# ---------------------------------------------------------------- Brăila
DANUBE_EV = (
    "The county utilities strategy names it among the communes the Brăila zonal system "
    "supplies; it says the system's \"water source is the Danube, the water being taken "
    "through a bank intake at Chiscani\" [are ca sursa de apa fluviul Dunarea, captarea "
    "realizandu-se printr-o priza de mal ... Chiscani]."
)
DANUBE_EV_GROPENI = (
    "The county utilities strategy names it among the communes and the town the Gropeni "
    "regional system supplies; it says the system's \"water source is the Danube, the water being "
    "taken through a bank intake on the Calia arm near Gropeni\" [are ca sursa de apa "
    "fluviul Dunarea ... priza de mal pe bratul Calia in zona localitatii Gropeni]."
)
WELL_EV = (
    "The strategy's chapter \"localities that have their own water-supply systems – underground "
    "source\" [Localitati care dispun de sisteme proprii de alimentare cu apa – sursa subterana] "
    "states that \"for these systems the water source consists of underground intakes through "
    "drilled wells\" [sursa de apa consta in captari subterane prin puturi forate], and this "
    "commune's system is described in that chapter."
)
WELL_EV_NOSYS = (
    "The strategy says the commune's villages \"do not currently have centralised "
    "water-supply systems, the population being supplied from wells in household yards\" "
    "[alimentarea cu apa a populatiei realizandu-se din fantani ... din incintele "
    "gospodariilor]; household wells are groundwater."
)
BRAILA_NOTE_WL = ("region-wide: CJ Brăila utilities strategy 2020-2026; utility-level: the "
                  "commune is named as served by the zonal/regional system, not by a commune "
                  "statement. The strategy also plans the connection of the west, south-east and "
                  "south-west systems to the Danube-fed Gropeni regional system, so the category "
                  "is the situation described in 2020.")
BRAILA_NOTE_GW = ("region-wide: CJ Brăila utilities strategy 2020-2026; the commune is named in "
                  "the chapter on systems with their own source (drilled wells). The same "
                  "strategy plans the connection of these systems to the Danube-fed Gropeni "
                  "regional system, so the category is the situation described in 2020.")

BRAILA = {}
for lid in ["44560", "42708", "43992", "44257"]:          # Cazasu, Chiscani, Siliștea, Tudor Vladimirescu
    BRAILA[lid] = ("Surface water", "medium", DANUBE_EV, "Fluviul Dunărea")
for lid in ["43331", "44177", "44300", "44355", "44505", "43652", "43698", "43242",
            "44202", "43732", "43625", "44113", "42771", "43279", "44140", "42913"]:
    BRAILA[lid] = ("Surface water", "medium", DANUBE_EV_GROPENI, "Fluviul Dunărea")

BRAILA["44391"] = ("Groundwater", "medium",
                   "The strategy says the commune \"has its own supply system whose source is "
                   "the underground capture\" [dispose de un sistem propriu de alimentare, avand "
                   "ca sursa captarea din subteran], built in 1981 and serving about 87% of the "
                   "inhabitants.", "")
for lid in ["42842", "43117", "43180", "43466", "43563", "43787", "43812", "43867", "43929",
            "44060", "44328", "44435", "44462", "44532", "43019"]:
    BRAILA[lid] = ("Groundwater", "medium", WELL_EV, "")
for lid in ["42968", "43073"]:                            # Ciocile, Dudești
    BRAILA[lid] = ("Groundwater", "medium", WELL_EV_NOSYS, "")

BRAILA_STATUS = {"42753": "needs check"}                   # Făurei
BRAILA_NOTE_FAUREI = ("needs check: the strategy says Făurei \"has a centralised drinking-water "
                      "supply system dating from 1940\" [are un sistem centralizat de alimentare cu "
                      "apa potabila, datand din anul 1940] but does not say where its water comes "
                      "from; the same strategy shows a treated-water main Ianca–Făurei from the "
                      "Danube-fed Gropeni system and plans to supply Făurei from it, so the source "
                      "may have changed since 1940.")

# ---------------------------------------------------------------- Galați
GALATI = {}
GALATI_SHEETS = {
    # lau_id: (commune as printed on the sheet, source type and the row's borehole count/depth)
    "76692": ("Matca", "\"Subterana\" for the single village, with no borehole count on the sheet"),
    "75766": ("Brăhășești", "\"Subterana\" for both villages (Brahasesti 2 boreholes 120 m deep, Toflea 2 boreholes 150 m)"),
    "75258": ("Munteni", "\"Subterana\" for both village rows (Munteni 3 boreholes 130 m deep, Ungureni 2 boreholes 70 m)"),
    "77331": ("Tulucești", "\"Subterana\", 10 boreholes 125–150 m deep"),
    "75953": ("Corod", "\"Subterana\", 3 boreholes 80–100 m deep"),
    "76406": ("Ghidigeni", "\"Subterana\", 4 boreholes 100 m deep"),
    "77224": ("Smârdan", "\"Subterana\", 4 boreholes 150 m deep"),
    "76255": ("Fârțănești", "\"Subterana\", 3 boreholes 150 m deep"),
    "77153": ("Schela", "\"Subterana\" for the five borehole rows (60 m, 70 m and 100 m deep)"),
    "76282": ("Foltești", "\"Subterana\", 4 boreholes 180 m deep"),
    "77579": ("Negrilești", "\"Subterana\", 1 borehole (no depth given)"),
    "75819": ("Buciumeni", "\"Subterana\""),
    "77377": ("Țepu", "\"Subterana\", 2 boreholes 190 m deep"),
    "77028": ("Priponești", "\"Subterana\" for both village rows (3 boreholes 120 m deep each)"),
    "76004": ("Corni", "\"Subterana\" for both village rows (Maciseni 2 boreholes 160 m deep, Corni 2 boreholes 160 m)"),
    "76763": ("Nămoloasa", "\"Subterana\", 2 boreholes 100 m deep"),
    "77082": ("Rediu", "\"Subterana\", 4 boreholes 200 m deep"),
    "76932": ("Oancea", "\"Subterana\" on both borehole rows (1 borehole 45 m deep and 2 boreholes 150 m deep)"),
    "77260": ("Smulți", "\"Subterana\""),
}
for lid, (name, quote) in GALATI_SHEETS.items():
    GALATI[lid] = (
        "Groundwater", "medium",
        f"The county water master plan's sheet for \"Comuna {name}\" gives the source type "
        f"{quote} — underground water from drilled wells.",
        "",
    )
GALATI["75917"] = ("Surface water", "medium",
                   "The county water master plan's sheet for \"Comuna Cerțești\" lists three "
                   "sources, all with source type \"Suprafata\" and one drain each — \"Sipote - "
                   "Certesti\" (15 m deep), \"Jerdea - Cotoroaia\" (35 m) and \"Carlomanesti\" "
                   "(25 m): surface water collected through drains.", "")
GALATI["77587"] = ("Surface water", "medium",
                   "The county water master plan's sheet for \"Comuna Poiana\" gives the source type "
                   "\"Suprafata\" with two drains and a flow of 6 l/s — surface water collected "
                   "through drains.", "")
GALATI_NOTE = ("region-wide: Galați water master plan, ZAA sheets; the sheet gives the source "
               "of the commune's ZAA; sheet data are from 2012.")
GALATI_NOTE_SMARDAN = ("needs check resolved: the ZAA sheet of the county water master plan gives "
                       "\"Subterana\", 4 boreholes 150 m deep, for Smârdan, i.e. groundwater, which agrees "
                       "with the operator's list of deep-water communes; the 2025 Galați PUG "
                       "statement that the commune is fed from the city network was the conflicting "
                       "document.")

# ---------------------------------------------------------------- Buzău
BUZAU = {}
# lau_id: (quoted "Sursa" cell, kind, confidence)
BUZAU_WELL = {
    "49956": "\"foraj\"", "47373": "\"f.adâncime\"", "50102": "\"SB\"", "49545": "\"subter\"",
    "48771": "\"foraje\"", "50022": "\"SB\"", "47006": "\"SB\"", "48968": "\"foraje\"",
    "50415": "\"foraj\"", "46484": "\"SB\"", "45753": "\"SB\"", "49073": "\"subterana\"",
    "49643": "\"subter\"", "46769": "\"put forat\"", "49769": "\"SB\"", "46867": "\"foraj\"",
    "49046": "\"subt\"", "45815": "\"subterana\"", "46803": "\"foraj 3 buc.\"",
    "49625": "\"Subt, proprie, 2 foraje\"", "48682": "\"Panza freatica\"",
    "47300": "\"foraje\"", "45619": "\"8 foraje 3 izv\"", "47774": "\"SB\"",
    "44934": "\"foraj\"", "50549": "\"Foraj F1 Foraj F2\"", "46830": "\"Subterana\"",
    "47337": "\"SB\"", "47854": "\"SB\"", "44989": "\"SB\"", "47159": "\"Puturi forate\"",
    "50399": "\"subteran\"", "49233": "\"SB\"", "48922": "\"foraj\"", "50564": "\"SB\"",
    "49019": "\"4 foraje subterane\"", "45334": "\"foraj\"", "46439": "\"izvor\"",
    "47818": "\"SB\"", "45888": "\"izvor\"", "50068": "\"SB\"",
}
BUZAU["45959"] = "\"Izv supraf\" / \"foraj\" / \"Izv supra\""    # Cătina, village rows
for lid, cell in BUZAU_WELL.items():
    BUZAU[lid] = cell
BUZAU_SURFACE = {"46108": "\"SP\""}                              # Chiliile

# ---------------------------------------------------------------- Vrancea
VRANCEA_URL = ("https://cjvrancea.ro/serviciul-public-exploatarea-sistemelor-rurale-de-"
               "alimentare-cu-apa-vrancea/")
VRANCEA_NAME = ("Consiliul Județean Vrancea, Serviciul public de exploatare a sistemelor rurale "
                "de alimentare cu apă Vrancea")
VRANCEA_EV = (
    "The county's rural water service says it administers \"seventeen water-supply systems\" "
    "[şaptesprezece sisteme de alimentare cu apă], lists this commune's system among them, and "
    "says the systems consist of \"boreholes – 39\" [foraje – 39], i.e. groundwater."
)
VRANCEA_NOTE = ("utility-level: the county service names this system, not a commune statement; "
                "the page counts 35 localities and 58,440 inhabitants on the 17 systems and lists "
                "39 boreholes and 24 treatment plants, no surface intake.")
VRANCEA = {
    "178821": "Vulturu", "176855": "Nănești", "175590": "Ciorăști", "174824": "Golești",
    "176506": "Jariștea", "176613": "Măicănești", "175368": "Bolotești",
}

# ---------------------------------------------------------------- write


def main():
    df = pd.read_csv(CSV, dtype={"lau_id": str}, keep_default_na=False)
    before = df.copy()

    def setrow(lid, category, confidence, evidence, source_name, url, year, notes, water_body):
        idx = df.index[df.lau_id == lid]
        assert len(idx) == 1, lid
        i = idx[0]
        assert df.at[i, "status"] != "found", f"{lid} is already found"
        df.at[i, "found_category"] = category
        df.at[i, "confidence"] = confidence
        df.at[i, "evidence"] = evidence
        df.at[i, "source_name"] = source_name
        df.at[i, "source_url"] = url
        df.at[i, "year"] = year
        df.at[i, "status"] = "found"
        df.at[i, "notes"] = notes
        df.at[i, "water_body"] = water_body
        df.at[i, "water_body_lat"] = ""
        df.at[i, "water_body_lon"] = ""

    for lid, (cat, conf, ev, wb) in BRAILA.items():
        note = BRAILA_NOTE_GW if cat == "Groundwater" else BRAILA_NOTE_WL
        setrow(lid, cat, conf, ev, BRAILA_NAME, BRAILA_URL, "2020", note, wb)
    lid = "42753"
    i = df.index[df.lau_id == lid][0]
    df.at[i, "status"] = "needs check"
    df.at[i, "notes"] = BRAILA_NOTE_FAUREI

    for lid, (cat, conf, ev, wb) in GALATI.items():
        note = GALATI_NOTE_SMARDAN if lid == "77224" else GALATI_NOTE
        setrow(lid, cat, conf, ev, GALATI_NAME, GALATI_URL, "2012", note, wb)

    for lid, cell in BUZAU.items():
        conf = "medium" if cell.strip('"') not in ("SB", "SP") else "low"
        if cell.strip('"') == "SB":
            ev = ("The county's water-supply situation table (31.12.2025) gives \"SB\" in the "
                  "\"Sursa\" (source) column of this UAT's row, the code the table uses for the "
                  "county's underground (borehole) systems — groundwater.")
        else:
            ev = (f"The county's water-supply situation table (31.12.2025) gives {cell} in the "
                  f"\"Sursa\" (source) column of this UAT's row: drilled wells or springs, "
                  f"i.e. groundwater.")
        note = ("region-wide: CJ Buzău utilities strategy, Anexa 1.1 (31.12.2025); the "
                "\"Sursa\" column gives the UAT's own water source")
        if conf == "low":
            note += ("; \"SB\" is the table's code for the underground systems (Buzău city, "
                     "Râmnicu Sărat, Pogoanele) and \"SP\" for the surface ones (Nehoiu, Siriu — "
                     "the Siriu reservoir), as the strategy's text describes them")
        setrow(lid, "Groundwater", conf, ev, BUZAU_NAME, BUZAU_URL, "2025", note, "")

    for lid, cell in BUZAU_SURFACE.items():
        ev = (f"The county's water-supply situation table (31.12.2025) gives {cell} in the "
              f"\"Sursa\" (source) column of this UAT's row; the same code marks the county's "
              f"surface-water systems (Nehoiu and Siriu, fed from the Siriu reservoir).")
        note = ("region-wide: CJ Buzău utilities strategy, Anexa 1.1 (31.12.2025); \"SP\" = "
                "surface source, the code the table uses for the systems the text describes as "
                "fed from the Siriu reservoir (Nehoiu, Siriu); no water body named for this UAT")
        setrow(lid, "Surface water", "low", ev, BUZAU_NAME, BUZAU_URL, "2025", note, "")

    for lid, name in VRANCEA.items():
        ev = VRANCEA_EV.replace("this commune's system", f"the {name} system")
        setrow(lid, "Groundwater", "low", ev, VRANCEA_NAME, VRANCEA_URL, "undated",
               VRANCEA_NOTE, "")

    # no row may lose a value it already had
    for col in ["status", "found_category", "evidence", "source_url", "notes"]:
        old = before.loc[before.status == "found", col]
        new = df.loc[before.status == "found", col]
        assert (old == new).all(), f"a found row changed in {col}"

    df.to_csv(CSV, index=False, lineterminator="\r\n")
    print("written", CSV)
    print(df.status.value_counts().to_dict())


if __name__ == "__main__":
    main()
