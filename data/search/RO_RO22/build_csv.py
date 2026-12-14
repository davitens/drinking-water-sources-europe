#!/usr/bin/env python3
"""Write data/search/RO_RO22.csv from the municipality list and the evidence gathered.

    python data/search/RO_RO22/build_csv.py

Evidence sources (all opened; see RO_RO22_README.md):
  * DSP Vrancea, county drinking-water report 2025 — one entry per non-compliance with the
    supply zone (ZAP) and its water source; read with parse_vrancea_zap.py -> vrancea_zap.csv
  * DSP Brăila, county drinking-water report 2024 — the source of the large supply zones
  * Compania de Apă Buzău — operator pages naming the source of Buzău city and of the
    Apeduct (Lipia) investment for Ulmeni / Săhăteni / Amaru

Every other LAU unit stays `no source found` / `not searched (time box)`.
"""
import csv
import difflib
import re
import unicodedata
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
OUT = BASE / "data/search/RO_RO22.csv"

COLS = ["country", "lau_id", "municipality", "population", "current_category",
        "current_value_type", "found_category", "confidence", "evidence",
        "source_name", "source_url", "year", "status", "notes"]

VN_SRC = "Direcția de Sănătate Publică Vrancea, Raport județean calitatea apei potabile 2025"
VN_URL = "https://www.dspvn.ro/wp-content/uploads/2026/03/Raport-judetean-apa-2025.pdf"
BR_SRC = "Direcția de Sănătate Publică Brăila, Raport județean calitatea apei potabile 2024"
BR_URL = "https://dspbr.ro/wp-content/uploads/2020/07/Raport-al-calitatii-apei-potabile-2024.pdf"
BZ_SRC = "Compania de Apă S.A. Buzău (county operator)"
BZ_URL_CITY = "https://www.cabuzau.ro/statiile-de-tratare-apa-potabila-din-buzau-in-centrul-activitatilor-din-saptamana-altfel/"
BZ_URL_APEDUCT = "https://www.cabuzau.ro/apeductul-sau-drumul-apei-in-zona-de-sud-vest-a-judetului-buzau/"

# ZAP index in vrancea_zap.csv -> (lau_id, level) ; level = "zap" (ZAP named after the
# commune) or "sat" (ZAP of one village inside the commune, commune only partly covered).
VN_MAP = {
    0: ("174860", "zap"),      # Adjud
    1: ("175126", "zap"),      # Andreiașu de Jos
    2: ("177986", "sat"),      # Bordeasca Veche (Tătăranu)
    3: ("175439", "zap"),      # Bordești
    4: ("175224", "zap"),      # Bârsești
    5: ("175224", "zap"),
    6: ("178180", "sat"),      # Bănești, village of Țifești
    7: ("175206", "zap"),      # Bălești
    8: ("175509", "zap"),      # Chiojdeni - surface
    9: ("175787", "zap"),      # Corbița
    10: ("177655", "zap"),     # Cornetu-Lieș-Valea Beciului, Slobozia Bradului
    11: ("177655", "sat"),     # Coroteni-Olăreni
    12: ("177655", "sat"),
    13: ("177655", "sat"),
    14: ("175885", "zap"),     # Cotești
    15: ("175670", "zap"),     # Câmpuri
    16: ("175732", "zap"),     # Cârligele
    17: ("175938", "sat"),     # Dragosloveni, Dumbrăveni
    18: ("175938", "sat"),
    19: ("175938", "sat"),
    20: ("175983", "zap"),     # Dumitrești - surface
    21: ("176150", "zap"),     # Fitionești
    22: ("174744", "zap"),     # Focșani
    23: ("176301", "zap"),     # Gugești
    24: ("176338", "zap"),     # Gura Caliței
    25: ("177003", "sat"),     # Herăstrău, Nistorești
    26: ("176445", "zap"),     # Homocea
    27: ("178377", "sat"),     # Ires și Serbe, Vidra
    28: ("176445", "sat"),     # Lespezi, Homocea
    29: ("178545", "sat"),     # Mesteacănu, Vizantea-Livezi
    30: ("176793", "zap"),     # Movilița
    31: ("177986", "sat"),     # Mărășești, village of Tătăranu
    32: ("177405", "sat"),     # Mărăști, Răcoasa
    33: ("178475", "sat"),     # Neculele, Vintileasca
    34: ("178885", "zap"),     # Negrilești - surface
    35: ("177003", "zap"),     # Nistorești - surface
    36: ("176891", "zap"),     # Năruja
    37: ("178947", "zap"),     # Obrejița
    38: ("176301", "sat"),     # Oreavu, Gugești
    39: ("177101", "zap"),     # Paltin
    40: ("175055", "zap"),     # Panciu
    41: ("178750", "sat"),     # Poiana, Vrâncioaia
    42: ("178910", "zap"),     # Păulești
    43: ("177469", "zap"),     # Reghiu
    44: ("177557", "zap"),     # Ruginești
    45: ("175126", "sat"),     # Răchitașu, Andreiașu de Jos
    46: ("177405", "zap"),     # Răcoasa
    49: ("176551", "sat"),     # satele Jitia și Cerbu, Jitia
    50: ("178377", "zap"),     # satele Vidra și Scafari
    51: ("176551", "sat"),     # Cerbu, Jitia
    52: ("176150", "sat"),     # Ciolănești, Fitionești
    53: ("178117", "sat"),     # Coza, Tulnici
    54: ("176551", "sat"),     # Dealu Sării, Jitia
    55: ("177405", "sat"),     # Gogoiu, Răcoasa
    56: ("177655", "sat"),     # satul Slobozia Bradului
    57: ("175126", "sat"),     # satul "Ti la", Andreiașu de Jos
    58: ("177726", "zap"),     # Slobozia Ciorăști
    59: ("178750", "sat"),     # Spinești-Bodești, Vrâncioaia
    62: ("178965", "zap"),     # Spulber
    63: ("177799", "zap"),     # Străoane
    64: ("177842", "zap"),     # Suraia-Biliești
    65: ("178377", "sat"),     # Tichiriș-Ruget, Vidra
    66: ("178117", "zap"),     # Tulnici
    67: ("178046", "zap"),     # Tâmboești
    68: ("178279", "zap"),     # Urechești
    69: ("177405", "sat"),     # Varnița, Răcoasa
    70: ("177405", "sat"),     # Verdea, Răcoasa
    71: ("178475", "zap"),     # Vintileasca și Tănăsari
    72: ("178545", "zap"),     # Vizantea Mănăsească
    73: ("178377", "sat"),     # Voloșcani, Vidra
    74: ("178750", "zap"),     # Vrâncioaia
    75: ("177986", "sat"),     # Vâjâitoarea, Tătăranu
    76: ("178689", "zap"),     # Vârteșcoiu
}
# ZAP Suraia-Biliești serves both communes (the report names the zone after both).
VN_EXTRA = {"178929": 64}


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return "".join(c for c in s if c.isalpha())


m = pd.read_csv(HERE / "municipalities.csv", dtype={"LAU_ID": str})
zap = pd.read_csv(HERE / "vrancea_zap.csv").fillna("")

rows = {}
# ---- Vrancea: DSP county report, one entry per supply zone -------------------
by_lau = {}
for idx, (lau, level) in VN_MAP.items():
    by_lau.setdefault(lau, []).append((idx, level))
for lau, j in VN_EXTRA.items():
    by_lau.setdefault(lau, []).append((j, "zap"))

for lau, entries in by_lau.items():
    # the PDF repeats the same ZAP with different spacing/diacritics: keep one entry per name
    uniq, seen = [], set()
    for i, level in entries:
        k = norm(zap.loc[i, "zap"])
        if k in seen:
            continue
        seen.add(k)
        uniq.append((i, level))
    cats = {zap.loc[i, "category"] for i, _ in uniq}
    if len(cats) != 1:
        continue
    cat = cats.pop()
    zaps = [zap.loc[i, "zap"] for i, _ in uniq]
    srcs = [zap.loc[i, "source_raw"] for i, _ in uniq]
    quoted = ", ".join(f'"{z}"' for z in zaps[:3])
    if len(zaps) > 3:
        quoted += f" and {len(zaps) - 3} more zone(s) of the same kind"
    if cat == "Groundwater":
        ev = (f"The county public-health report records the supply zone(s) {quoted} and gives "
              f'their water source as "Sursa de apă: profunzime" (deep groundwater).')
    else:
        streams = "; ".join(f'"{s}"' for s in sorted(set(srcs))[:2])
        ev = (f"The county public-health report records the supply zone(s) {quoted} and gives "
              f'their water source as "Sursa de apă: {srcs[0]}" ({streams} = surface water from '
              f"a named stream).")
    # a zone named after the commune itself (or its own namesake village) types the commune
    lau_name = re.sub(r"^(Municipiul|Ora[sşș]ul|Ora[sşș])\s+", "",
                      m.loc[m.LAU_ID == lau, "LAU_NAME"].iloc[0])
    heads = [re.sub(r"^\s*(satul|sat|satele)\s+", "", z.split("(")[0], flags=re.I)
             for z in zaps]
    # the PDF font drops ș/ț (they come out as spaces), so compare fuzzily
    a_name = norm(lau_name)
    def same_place(h):
        a = norm(h)
        if len(a) < 4:
            return False
        if a == a_name or a_name.startswith(a) or a.startswith(a_name):
            return True
        return difflib.SequenceMatcher(None, a, a_name).ratio() >= 0.8
    commune_level = any(same_place(h) for h in heads)
    # hand-checked: PDF mangling ("Pal n", "Fi oneș") and a ZAP named after two communes
    if lau in ("177101", "176150", "178929"):
        commune_level = True
    notes = (f"region-wide: DSP Vrancea ZAP register 2025; {len(zaps)} documented supply "
             f"zone(s) in the commune")
    if commune_level:
        conf = "medium"
        notes += "; ZAP-level source type from the county report"
    else:
        conf = "low"
        notes += ("; village-level ZAPs only – the other villages of the commune are not "
                  "documented here")
    rows[lau] = dict(found_category=cat, confidence=conf, evidence=ev, source_name=VN_SRC,
                     source_url=VN_URL, year="2025", status="found", notes=notes)

# The six large supply zones of the county are all deep groundwater (report §4).
_vn_big = ('The county report states "Sursa de apă ZAP Mari: apă de adâncime (foraje) 100%" '
           '(the main supply zones take 100% deep groundwater from boreholes) and names this '
           'zone among the six large ones.')
for lau, zone in [("175019", "Odobești"), ("174922", "Mărășești")]:
    rows[lau] = dict(
        found_category="Groundwater", confidence="medium", evidence=_vn_big,
        source_name=VN_SRC, source_url=VN_URL, year="2025", status="found",
        notes=f"region-wide: DSP Vrancea ZAP register 2025; ZAP {zone} is one of the six "
              '"ZAP Mari"; county-level statement on the large zones, not a per-zone table')

# ---- Brăila: DSP county report ---------------------------------------------
_br = ('The county drinking-water report gives the source of its large supply zones: '
       '"ZAP Braila - Apa de suprafata din fluviul Dunarea" (surface water from the Danube).')
rows["42682"] = dict(found_category="Surface water", confidence="medium", evidence=_br,
                     source_name=BR_SRC, source_url=BR_URL, year="2024", status="found",
                     notes="region-wide: DSP Brăila ZAP report 2024; ZAP named in the report")
_br2 = ('The county drinking-water report gives the source of its large supply zones: '
        '"ZAP Gropeni – Apa de suprafata din fluviul Dunarea" (surface water from the Danube).')
rows["43313"] = dict(found_category="Surface water", confidence="medium", evidence=_br2,
                     source_name=BR_SRC, source_url=BR_URL, year="2024", status="found",
                     notes="region-wide: DSP Brăila ZAP report 2024; ZAP named in the report")
_br3 = ('The county drinking-water report gives the source of its large supply zones: '
        '"ZAP Insuratei – Apa de profunzime (puturi forate)" (deep water from drilled wells).')
rows["43411"] = dict(found_category="Groundwater", confidence="medium", evidence=_br3,
                     source_name=BR_SRC, source_url=BR_URL, year="2024", status="found",
                     notes="region-wide: DSP Brăila ZAP report 2024; ZAP named in the report")

# ---- Buzău: operator pages -------------------------------------------------
_bz = ('The operator describes the Buzău treatment plant: "Apa distribuită prin această '
       'Stație de Tratare – Sursa Zahăr este captată prin 18 foraje de până la 140 de metri '
       'adâncime (din totalul de 64 din Municipiul Buzău)" – the city\'s water is captured '
       'from 18 of its 64 boreholes, up to 140 m deep.')
rows["44818"] = dict(found_category="Groundwater", confidence="medium", evidence=_bz,
                     source_name=BZ_SRC, source_url=BZ_URL_CITY, year="undated", status="found",
                     notes="Operator statement for Buzău city; the wells described feed the "
                           "Sursa Zahăr plant and the districts it lists")
_bz2 = ('The operator describes the "Apeduct" investment for the south-west of the county: it '
        'builds "frontul de captare Lipia (cu 4 foraje de adâncime noi)" (the Lipia capture '
        'front with 4 new deep boreholes) to supply UAT Ulmeni, UAT Săhăteni and UAT Amaru.')
for lau in ("49894", "49153", "44863"):
    rows[lau] = dict(found_category="Groundwater", confidence="low", evidence=_bz2,
                     source_name=BZ_SRC + ", Apeduct project", source_url=BZ_URL_APEDUCT,
                     year="undated", status="found",
                     notes="utility-level: the operator's new Lipia deep-well capture front is "
                           "described as supplying this UAT (project description, not an "
                           "operating report)")

# ---- write -----------------------------------------------------------------
out = []
for _, r in m.iterrows():
    row = {c: "" for c in COLS}
    row.update(country="RO", lau_id=r.LAU_ID, municipality=r.LAU_NAME,
               population="" if pd.isna(r.POP_2021) else str(int(r.POP_2021)))
    if r.LAU_ID in rows:
        row.update(rows[r.LAU_ID])
    else:
        row.update(status="no source found", notes="not searched (time box)")
    out.append(row)

with OUT.open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=COLS)
    w.writeheader()
    w.writerows(out)

d = pd.DataFrame(out)
print(f"wrote {OUT}: {len(d)} rows")
print(d.status.value_counts().to_string())
print(d[d.status == "found"].found_category.value_counts().to_string())
print(d[d.status == "found"].confidence.value_counts().to_string())
pop = pd.to_numeric(d.population, errors="coerce").fillna(0)
print(f"sourced population: {pop[d.status == 'found'].sum():,.0f} of {pop.sum():,.0f} "
      f"({pop[d.status == 'found'].sum() / pop.sum():.0%})")
print("by county:", d[d.status == "found"].merge(
    m[["LAU_ID", "county"]], left_on="lau_id", right_on="LAU_ID")
    .groupby("county").size().to_dict())
