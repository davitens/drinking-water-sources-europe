"""Overwrite EL_ATTICA/units_result.csv rows with the river basin plans' per-provider tables.

Run after apply_eydap.py, from the repository root.
"""
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
EL06 = ("https://wfdver.ypeka.gr/wp-content/uploads/2026/02/EL06_2REV_P6.8_Oikonomiki_Analysi.pdf",
        "Ministry of Environment and Energy, RBMP EL06 2nd revision, economic analysis (Tables 4.3-2, 4.3-3)")
EL03 = ("https://wfdver.ypeka.gr/wp-content/uploads/2023/10/EL03_2REV_P4.8_Oikonomiki-Analisi.pdf",
        "Ministry of Environment and Energy, RBMP EL03 2nd revision, economic analysis (Table 4-4)")
T433 = ('RBMP EL06 (Attica) 2nd revision, Table 4.3-3 "Απολήψεις, κατανάλωση και απώλειες ανά χρήση και πάροχο '
        '... (χιλ. m3), 2021" [first column Ύδρευση, drinking water, thousand m3]: ')
T432 = ('Table 4.3-2 "απολήψεις ανά ΥΣ, πάροχο και χρήση (χιλ. m3), 2021" [abstractions per water body; first column '
        "drinking water]: ")
EL03_TABLE = ('RBMP EL03 2nd revision, Table 4-4 "Απολήψεις ανά πάροχο και χρήση, 2020 (χιλ. m3)" '
              "[abstractions per provider and use, thousand m3]: ")
EYDAP = ('EYDAP: "Η ΕΥΔΑΠ προμηθεύεται ακατέργαστο νερό, κυρίως από επιφανειακούς υδατικούς πόρους (Μαραθώνας, '
         'Υλίκη, Μόρνος, Εύηνος)." [EYDAP takes raw water mainly from surface resources] '
         "(https://www.eydap.gr/TheCompany/Water/WaterSources/).")


def t433(name, total, own, eydap, page):
    q = f'"{name} Κατανάλωση ... Συνολική προμηθευθείσα ποσότητα {total} ... Απολήψεις παρόχου {own}'
    q += f' ... Προμήθεια από ΕΥΔΑΠ ΑΕ {eydap}"' if eydap else '"'
    eng = f"[drinking water supplied {total}: own abstractions {own}" + (f", bought from EYDAP {eydap}]" if eydap else "]")
    return f"{T433}{q} {eng} ({page} of the PDF; printed page in brackets)."


# unit_id: (name in Table 4.3-3, total supplied, own abstractions, bought from EYDAP, page)
ALL_EYDAP = {
    "EL-4603": ("Δήμος Βριλησσίων", "3.081", "0", "3.081", "p.49 (p.40)"),
    "EL-4903": ("Δήμος Διονύσου", "4.023", "0", "4.023", "p.49 (p.40)"),
    "EL-4905": ("ΔΕΥΑ Λαυρεωτικής", "3.752", "0", "3.752", "p.49 (p.40)"),
    "EL-4906": ("Δήμος Μαραθώνος", "3.680", "0", "3.680", "p.49-50 (p.40-41)"),
    "EL-4907": ("Δήμος Μαρκοπούλου Μεσογαίας", "3.613", "0", "3.613", "p.50 (p.41)"),
    "EL-4908": ("Δήμος Παιανίας", "2.707", "0", "2.707", "p.50 (p.41)"),
    "EL-4909": ("Δήμος Παλλήνης", "5.777", "0", "5.777", "p.50 (p.41)"),
    "EL-4910": ("Δήμος Ραφήνας- Πικερμίου", "3.043", "0", "3.043", "p.50 (p.41)"),
    "EL-4911": ("Δήμος Σαρωνικού", "3.581", "0", "3.581", "p.50-51 (p.41-42)"),
    "EL-4912": ("Δήμος Σπάτων- Αρτέμιδος", "5.135", "0", "5.135", "p.50 (p.41)"),
    "EL-5003": ("Δήμος Μάνδρας- Ειδυλλίας", "1.695", "0", "1.695", "p.50 (p.41)"),
    "EL-5005": ("Δήμος Φυλής", "3.994", "0", "3.994", "p.50 (p.41)"),
    "EL-5203": ("Δήμος Αγκιστρίου", "138", "0", "138", "p.49 (p.40)"),
    "EL-5204": ("Δήμος Αίγινας", "1.662", "0", "1.662", "p.49 (p.40)"),
}
# unit_id: (quoted EL03 row, page); groundwater only
EL03_ROWS = {
    "EL-5205": ('"ΔΗΜΟΣ ΚΥΘΗΡΩΝ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 0,00 ... ΥΠΟΓΕΙΑ ΥΣ 422,41" [surface 0; groundwater 422]', "p.41 (p.33)"),
    "EL-5206": ('"ΔΗΜΟΣ ΠΟΡΟΥ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 0,00 ... ΥΠΟΓΕΙΑ ΥΣ 450,00 65,12 515,12" '
                "[surface 0; groundwater 450 for drinking water, 65 for another use]", "p.41 (p.33)"),
    "EL-5207": ('"ΔΗΜΟΣ ΣΠΕΤΣΩΝ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 0,00 ... ΥΠΟΓΕΙΑ ΥΣ 560,00" [surface 0; groundwater 560]', "p.41 (p.33)"),
    "EL-5208": ('"ΔΗΜΟΣ ΤΡΟΙΖΗΝΙΑΣ - ΜΕΘΑΝΩΝ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 0,00 ... ΥΠΟΓΕΙΑ ΥΣ 1.600,00" '
                "[surface 0; groundwater 1,600]", "p.41 (p.33)"),
}

df = pd.read_csv(HERE / "units_result.csv", dtype=str, keep_default_na=False).set_index("lau_id")


def put(uid, src, **kw):
    df.loc[uid, ["source_url", "source_name"]] = src
    for k, v in kw.items():
        df.loc[uid, k] = v


for uid, (name, total, own, eydap, page) in ALL_EYDAP.items():
    share = "all" if own == "0" else "most"
    put(uid, EL06, found_category="Surface water", confidence="low", status="found", year="2021",
        evidence=f"{t433(name, total, own, eydap, page)} {EYDAP}", water_body="Μαραθώνας; Υλίκη; Μόρνος; Εύηνος",
        notes=f"Utility-level: {share} of the drinking water is bought from EYDAP (2021 figures).")

put("EL-4904", EL06, found_category="Surface water", confidence="low", status="found", year="2021",
    evidence=f"{t433('Δήμος Κρωπίας', '3.014', '819', '2.195', 'p.49 (p.40)')} {T432}"
             '"Δήμος Κρωπίας EL0600152 819,2 ... Σύνολο - Υπόγεια ΥΣ 819,2" [own abstraction is groundwater] '
             f"(p.47, printed p.38). {EYDAP}",
    water_body="Μαραθώνας; Υλίκη; Μόρνος; Εύηνος",
    notes="Utility-level: 73% of the drinking water is bought from EYDAP, 27% own groundwater (2021 figures).")

put("EL-4913", EL06, found_category="Groundwater", confidence="medium", status="found", year="2021",
    evidence=f"{t433('Δήμος Ωρωπού', '4.539', '2.629', '1.910', 'p.50 (p.41)')} {T432}"
             '"Δήμος Ωρωπού EL0600081 2.628,9 ... Σύνολο - Υπόγεια ΥΣ 2.628,9" [own abstraction is groundwater] '
             "(p.47, printed p.38).",
    water_body="", notes="58% own groundwater, 42% bought from EYDAP (2021 figures).")

put("EL-4605", EL06, found_category="", confidence="", status="needs check", year="2021", water_body="",
    evidence=f"{t433('Δήμος Κηφισιάς', '2.720', '2.720', None, 'p.49 (p.40)')} {T432}"
             '"Δήμος Κηφισιάς EL0600110 ... EL0600140 2.719,6 ... Σύνολο - Υπόγεια ΥΣ 2.719,6" '
             "[the municipality's own network: groundwater] (p.47, printed p.38).",
    notes="Mixed supply, shares unknown: the municipality's own network takes groundwater, and EYDAP's 2025 "
          "connection data also lists ΚΗΦΙΣΙΑ (14561), supplied directly by EYDAP (mainly surface water). Was set "
          "to Surface water from EYDAP alone.")

for uid, (quote, page) in EL03_ROWS.items():
    put(uid, EL03, found_category="Groundwater", confidence="medium", status="found", year="2020", water_body="",
        evidence=f"{EL03_TABLE}{quote} ({page} of the PDF; printed page in brackets).",
        notes="2020 figures; no surface abstraction. The table lists abstractions only (water shipped in or "
              "desalinated is not shown).")

put("EL-5202", EL03, found_category="", confidence="", status="needs check", year="2020", water_body="",
    evidence=f'{EL03_TABLE}"ΔΗΜΟΣ ΥΔΡΑΣ ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ 554,70 554,70 EL0331C0002N 554,70 ... ΥΠΟΓΕΙΑ ΥΣ 0,00" '
             "[all from water body EL0331C0002N, groundwater 0] (p.41 of the PDF; printed p.33).",
    notes="The only abstraction is from a coastal water body (code with C), which suggests desalinated seawater, "
          "but the source does not say so.")

df.reset_index()[list(pd.read_csv(HERE / "units_result.csv", nrows=0).columns)].to_csv(
    HERE / "units_result.csv", index=False)
