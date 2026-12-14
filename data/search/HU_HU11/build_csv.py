#!/usr/bin/env python3
"""Write data/search/HU_HU11.csv (Budapest, NUTS HU11) from the sources below.

Budapest is a single GISCO LAU 2021 unit (13578, 1,723,836 people), so the file has one row.

Inputs (not committed, download them yourself):
  * Fővárosi Vízművek Zrt., "A Fővárosi Vízművek Zrt. tevékenysége – 2025" (annual business report):
    https://www.vizmuvek.hu/files/public/new/fovarosi-vizmuvek/jelentesek/uzleti-tajekoztato-2025.pdf
    -> "Budapest ivóvízellátása teljes egészében a parti szűrésű horizontális, cső- és csápos kutakra
       épül." 756 production wells, 905,000 m3/day nominal capacity (Szentendre island, Csepel island,
       the left bank of the Danube, Ercsi, Dunabogdány); annual production 172,160 thousand m3.
  * Fővárosi Vízművek Zrt., Társaságunk: the same statement on the website
    https://vizmuvek.hu/hu/tarsasagunk/tarsasagunk
  * Fővárosi Vízművek Zrt., SAFEWAT news item (2023-08-07): "Budapest vízellátása 100 százalékban
    parti szűrésre épül."
    https://vizmuvek.hu/hu/tarsasagunk/sajto/informaciok/hirek/hir/6557
  * Fővárosi Vízművek Zrt., Környezetvédelem, vízbázisvédelem: "a fővárosi agglomeráció és a
    budapestiek ivóvízellátását biztosító parti szűrésű ivóvízbázis"; 156 monitoring wells on the
    Szentendre island, the left bank, Dunabogdány, Budaújlak, Csepel island and Ercsi-Százhalombatta.
    https://www.vizmuvek.hu/hu/tarsasagunk/tarsasagunk/tarsadalmi-szerepvallalas/kornyezetvedelem
  * VGT3 (3rd river basin management plan), Annex 2-1 "Ivóvízbázisok", OVF — sheets 2-1/b (groundwater
    bases; the four Budapest rows, all water-type code P = parti szűrés), 2-1/a (no Budapest row) and
    2-1/e (links those bases to the surface water body "Duna–Budapest", AOC752).
    https://vizeink.hu/wp-content/uploads/2022/10/VGT3/mellekletek/2_1_melleklet_ivovizbazisok.xlsx

Run:  python data/search/HU_HU11/build_csv.py [path/to/2_1_melleklet_ivovizbazisok.xlsx]
"""
import sys

import pandas as pd

XLSX = sys.argv[1] if len(sys.argv) > 1 else "/tmp/opencode/vgt3.xlsx"
OUT = "data/search/HU_HU11.csv"

FV_REPORT = ("https://www.vizmuvek.hu/files/public/new/fovarosi-vizmuvek/jelentesek/"
             "uzleti-tajekoztato-2025.pdf")
FV_ABOUT = "https://vizmuvek.hu/hu/tarsasagunk/tarsasagunk"
FV_NEWS = "https://vizmuvek.hu/hu/tarsasagunk/sajto/informaciok/hirek/hir/6557"
FV_ENV = ("https://www.vizmuvek.hu/hu/tarsasagunk/tarsasagunk/tarsadalmi-szerepvallalas/"
          "kornyezetvedelem")
VGT3_URL = ("https://vizeink.hu/wp-content/uploads/2022/10/VGT3/mellekletek/"
            "2_1_melleklet_ivovizbazisok.xlsx")

# --- read the register, only to state the capital's bases and their water-type code ---------------
b = pd.read_excel(XLSX, sheet_name="2-1-b FAV vízbázisok", header=1).dropna(how="all")
b.columns = [c.strip() for c in b.columns]
bud = b[b["Település"].astype(str).str.startswith("Budapest")].copy()
assert len(bud) == 4, bud[["Település", "Vízbázis név"]]

e = pd.read_excel(XLSX, sheet_name="2-1-e felszíni víz kapcsolat", header=1).dropna(how="all")
e.columns = [c.strip() for c in e.columns]
bud_e = e[e["Vízbázis település"].astype(str).str.startswith("Budapest")]
# only the watercourses ("vízfolyás víztest") the bases draw from; the rows typed "vízgyűjtő"
# (catchment) also list Szilas-patak and Rákos-patak, which are not the intake water body.
courses = set(bud_e.loc[bud_e["Felszíni víztest érintettség típusa"].str.strip() == "vízfolyás víztest",
                        "Felszíni víztest neve"].dropna())
assert courses == {"Duna–Budapest", "Duna Szob–Budapest között"}, courses
wb_names = ["Duna–Budapest", "Duna Szob–Budapest között"]   # Budapest reach first
water_body = "; ".join(wb_names)

operating = bud[bud["Vízbázis státusza"].str.strip() == "üzemelő"]
reserve = bud[bud["Vízbázis státusza"].str.strip() != "üzemelő"]
assert set(bud["Vízbázis típuskódja"].str.split().str[0]) == {"P"}, bud["Vízbázis típuskódja"].tolist()

bases = "; ".join(
    f"{r['Vízbázis név']} ({'operating' if r['Vízbázis státusza'].strip() == 'üzemelő' else 'reserve'}, "
    f"{int(r['Vízbázis védendő termelése (m3/nap)']):,} m3/day)"
    for _, r in bud.iterrows())

evidence = (
    "Fővárosi Vízművek Zrt. states for the capital: \u201eBudapest ivóvízellátása teljes egészében a parti "
    "szűrésű horizontális, cső- és csápos kutakra épül.\u201d (Budapest's drinking-water supply rests "
    "entirely on bank-filtered horizontal, pipe and radial collector wells), with 756 production wells of "
    "905,000 m3/day nominal capacity, spread over the Szentendre island, Csepel island, the left bank of the "
    "Danube, Ercsi and Dunabogdány. The same operator writes elsewhere \u201eBudapest vízellátása 100 százalékban "
    "parti szűrésre épül\u201d (Budapest's water supply is 100 percent based on bank filtration), and the "
    "VGT3 register lists the capital's four drinking-water bases ("
    + bases +
    ") with water-type code P = parti szűrés (bank filtration)."
)

notes = (
    "utility-level: the operator's own statement for Budapest (its home service area), no per-district "
    "metered split is published. The VGT3 register corroborates it: all four Budapest bases are type P "
    f"({len(operating)} operating, {len(reserve)} reserve), and sheet 2-1/a has no Budapest surface-water "
    "base. water_body name from VGT3 sheet 2-1/e, which links those bases to surface water body "
    f"\u201eDuna–Budapest\u201d (AOC752) and \u201eDuna Szob–Budapest között\u201d (AOC756): {VGT3_URL} ; no coordinates are published by OVF or FV, so none "
    "are used (the OVF conditions reported by mennyivizvan.hu exclude coordinates)."
)

row = {
    "country": "HU",
    "lau_id": "13578",
    "municipality": "Budapest",
    "population": 1723836,
    "current_category": "",
    "current_value_type": "",
    "found_category": "Bank filtration",
    "confidence": "low",
    "evidence": evidence,
    "source_name": "Fővárosi Vízművek Zrt.",
    "source_url": FV_REPORT,
    "year": 2025,
    "status": "found",
    "notes": notes,
    "water_body": water_body,
    "water_body_lat": "",
    "water_body_lon": "",
}

df = pd.DataFrame([row])
df.to_csv(OUT, index=False)

print(df.T.to_string())
print()
print("Budapest bases in VGT3 2-1/b (all type P):")
print(bud[["Vízbázis kódja", "Település", "Vízbázis név", "Vízbázis státusza",
           "Vízbázis típuskódja", "Vízbázis védendő termelése (m3/nap)"]].to_string(index=False))
print(f"\nwrote {OUT}")
print(f"cross-checks: {FV_ABOUT} ; {FV_NEWS} ; {FV_ENV}")
