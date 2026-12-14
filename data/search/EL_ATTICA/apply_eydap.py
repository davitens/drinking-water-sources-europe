"""One row per Attica municipality, from EYDAP's 'mainly surface water' statement and the areas in its connection data."""
from pathlib import Path
import pandas as pd

HERE = Path(__file__).parent
# unit_id: area names exactly as listed in EYDAP open data, new connections 01/2025-12/2025 (postcode)
AREAS = {
 "EL-4501": "ΑΘΗΝΑ (11527), ΚΥΨΕΛΗ (11363)", "EL-4502": "ΒΥΡΩΝΑΣ (16232)", "EL-4503": "ΓΑΛΑΤΣΙ (11146)",
 "EL-4504": "ΔΑΦΝΗ (17235), ΥΜΗΤΤΟΣ (17237)", "EL-4505": "ΖΩΓΡΑΦΟΥ (15771)", "EL-4506": "ΗΛΙΟΥΠΟΛΗ (16342)",
 "EL-4507": "ΚΑΙΣΑΡΙΑΝΗ (16122)", "EL-4508": "ΝΕΑ ΦΙΛΑΔΕΛΦΕΙΑ (14341), ΝΕΑ ΧΑΛΚΗΔΟΝΑ (14343)",
 "EL-4601": "ΜΑΡΟΥΣΙ (15124)", "EL-4602": "ΑΓ. ΠΑΡΑΣΚΕΥΗ (15341)", "EL-4604": "ΗΡΑΚΛΕΙΟ (14121)",
 "EL-4605": "ΚΗΦΙΣΙΑ (14561)", "EL-4606": "ΠΕΥΚΗ (15121), ΛΥΚΟΒΡΥΣΗ (14123)", "EL-4607": "ΜΕΤΑΜΟΡΦΩΣΗ (14451)",
 "EL-4608": "ΝΕΑ ΙΩΝΙΑ (14231)", "EL-4609": "ΠΑΠΑΓΟΣ (15669), ΧΟΛΑΡΓΟΣ (15561)", "EL-4610": "ΠΕΝΤΕΛΗ (15236)",
 "EL-4611": "ΦΙΛΟΘΕΗ (15237), ΨΥΧΙΚΟ (15452)", "EL-4612": "ΧΑΛΑΝΔΡΙ (15231)",
 "EL-4701": "ΠΕΡΙΣΤΕΡΙ (12131)", "EL-4703": "ΑΓ. ΑΝΑΡΓΥΡΟΙ (13561), ΚΑΜΑΤΕΡΟ (13451)", "EL-4704": "ΑΙΓΑΛΕΩ (12241)",
 "EL-4705": "ΙΛΙΟΝ (13121)", "EL-4706": "ΠΕΤΡΟΥΠΟΛΗ (13231)", "EL-4707": "ΧΑΙΔΑΡΙ (12461)",
 "EL-4801": "ΚΑΛΛΙΘΕΑ (17673)", "EL-4802": "ΑΓ. ΔΗΜΗΤΡΙΟΣ (17341)", "EL-4803": "ΑΛΙΜΟΣ (17455)",
 "EL-4804": "ΓΛΥΦΑΔΑ (16561)", "EL-4805": "ΕΛΛΗΝΙΚΟ (16777), ΑΡΓΥΡΟΥΠΟΛΗ (16451)",
 "EL-4806": "ΜΟΣΧΑΤΟ (18344), ΤΑΥΡΟΣ (17778)", "EL-4807": "ΝΕΑ ΣΜΥΡΝΗ (17121)", "EL-4808": "ΠΑΛΑΙΟ ΦΑΛΗΡΟ (17562)",
 "EL-4901": "ΑΧΑΡΝΕΣ (13672)", "EL-4902": "ΒΑΡΗ (16672), ΒΟΥΛΑ (16673), ΒΟΥΛΙΑΓΜΕΝΗ (16671)",
 "EL-5001": "ΕΛΕΥΣΙΝΑ (19200)", "EL-5002": "ΑΣΠΡΟΠΥΡΓΟΣ (19300)",
 "EL-5004": "ΜΕΓΑΡΑ ΔΥΤΙΚΗΣ ΑΤΤΙΚΗΣ (19100), ΝΕΑ ΠΕΡΑΜΟΣ (19006)",
 "EL-5101": "ΠΕΙΡΑΙΑΣ (18546)", "EL-5102": "ΚΕΡΑΤΣΙΝΙ (18756), ΔΡΑΠΕΤΣΩΝΑ (18648)", "EL-5103": "ΚΟΡΥΔΑΛΛΟΣ (18120)",
 "EL-5104": "ΝΙΚΑΙΑ (18450), ΑΓ. Ι. ΡΕΝΤΗΣ (18233)", "EL-5105": "ΠΕΡΑΜΑ (18863)", "EL-5201": "ΣΑΛΑΜΙΝΑ (18900)",
}
# own municipal network, water bought wholesale from EYDAP (news article): share of own sources unknown
WHOLESALE = ["EL-4603", "EL-4903", "EL-4904", "EL-4905", "EL-4906", "EL-4907", "EL-4908", "EL-4909", "EL-4910",
             "EL-4911", "EL-4912", "EL-4913", "EL-5005"]
QUOTE = ('EYDAP: "Η ΕΥΔΑΠ προμηθεύεται ακατέργαστο νερό, κυρίως από επιφανειακούς υδατικούς πόρους (Μαραθώνας, '
         'Υλίκη, Μόρνος, Εύηνος)." [EYDAP takes raw water mainly from surface resources.]')
NEWS = "https://www.ethnos.gr/greece/article/400666/opolemostoyneroygiati13dhmoithsattikhsodhgoyntaisthnkatastrofhapotisayxhseis326525thseydap"

units = pd.read_csv(HERE.parent / "units" / "EL.csv", dtype=str)
units = units[units.unit_id.str[3:5].isin([str(i) for i in range(45, 53)])]
units[["lau_id", "lau_name", "pop_2021"]].assign(CNTR_CODE="EL").rename(
    columns={"lau_id": "LAU_ID", "lau_name": "LAU_NAME", "pop_2021": "POP_2021"}
)[["CNTR_CODE", "LAU_ID", "LAU_NAME", "POP_2021"]].to_csv(HERE / "municipalities.csv", index=False)

cols = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type", "found_category",
        "confidence", "evidence", "source_name", "source_url", "year", "status", "notes", "water_body",
        "water_body_lat", "water_body_lon"]
rows = []
for u in units.drop_duplicates("unit_id").itertuples():
    r = dict.fromkeys(cols, "") | {"country": "EL", "lau_id": u.unit_id, "municipality": u.unit_name,
                                   "population": u.unit_pop, "status": "no source found",
                                   "notes": "Not in the EYDAP area list for 2025 and no other source searched."}
    if u.unit_id in AREAS:
        r |= {"found_category": "Surface water", "confidence": "low", "status": "found", "year": "2025",
              "evidence": f"{QUOTE} EYDAP's connection data for 2025 lists {AREAS[u.unit_id]}.",
              "source_name": "EYDAP, water sources page",
              "source_url": "https://www.eydap.gr/TheCompany/Water/WaterSources/",
              "water_body": "Μαραθώνας; Υλίκη; Μόρνος; Εύηνος",
              "notes": "Utility-level. Served areas: EYDAP open data (CC BY 4.0), "
                       "https://opendata.eydap.gr/new_connections.php?lang=EN, new connections 01/2025-12/2025."}
    elif u.unit_id in WHOLESALE:
        r |= {"confidence": "low", "status": "needs check", "year": "2026",
              "evidence": "Article names this municipality among 13 that own their network and buy water wholesale from EYDAP.",
              "source_name": "Ethnos, article on EYDAP wholesale prices (9 March 2026)", "source_url": NEWS,
              "notes": "Needs check: share of EYDAP water against the municipality's own sources not stated."}
    rows.append(r)
pd.DataFrame(rows, columns=cols).to_csv(HERE / "units_result.csv", index=False)
