"""Build data/search/PL_PL21.csv: Małopolskie gminy that have no value on the map.

These gminy have no public-supply intake of their own (GUS BDL P3928 shows 0 withdrawal), so they are missing from
the GUS withdrawal layer. They buy their water; the county sanitary-state reports of the PSSE (Państwowa Powiatowa
Stacja Sanitarno-Epidemiologiczna) say from whom and of what kind.

    python data/search/PL_PL22/build_pl21.py <dir with tar.txt boc.txt mys.txt bz.txt>

The .txt files are pdftotext/pypdf text of the reports in SOURCES (not committed). Every quote is checked against
them (whitespace collapsed) before the CSV is written.
"""
import csv, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
TXT = Path(sys.argv[1])

SOURCES = {   # key: (source_name, url, year)
    "tar": ("PSSE Tarnów, Ocena obszarowa jakości wody przeznaczonej do spożycia przez ludzi za 2025 (gminy of powiat tarnowski)",
            "https://www.gov.pl/attachment/c3d0b6d0-7c37-4d51-aac6-164c5227c74f", "2025"),
    "boc": ("PSSE Bochnia, Stan sanitarny powiatu bocheńskiego w 2024 r.",
            "https://www.gov.pl/attachment/cfc94e32-0adc-451d-b9a4-9136a7c6a4f8", "2024"),
    "mys": ("PSSE Myślenice, Raport z działań Państwowej Inspekcji Sanitarnej w zakresie zdrowia publicznego powiatu myślenickiego za rok 2025",
            "https://www.gov.pl/attachment/4ad377f0-1882-4937-a1c0-78c8afea3d78", "2025"),
    "bz": ("Gmina Brzesko, Komunikat nr 4 PPIS w Brzesku w sprawie jakości wody z wodociągu Brzesko-Łukanowice (2017)",
           "https://www.brzesko.pl/aktualnosc/pdf/48357", "2017"),
}

LUK = ("Wodociąg Łukanowice – Brzesko (ujęcie powierzchniowe) – woda ujmowana jest z rzeki Dunajec za pomocą ujęcia "
       "brzegowego")
LUK_URL = "https://www.gov.pl/attachment/c3d0b6d0-7c37-4d51-aac6-164c5227c74f"
BZ = ("pobranej na sieci wodociągowej w miejscowościach Jasień, Brzesko, Dębno, Jadowniki, Łysa Góra i Sufczyn")
BOC_SW = "Wody powierzchniowe wykorzystywane są dla: - wodociągu zbiorowego zaopatrzenia Bochnia z rzeki Raby"
BOC_ZONES = ("Stację Uzdatniania Miejskiego Przedsiębiorstwa Wodociągów i Kanalizacji Sp. z o.o., ul. Majora Bacy 15, "
             "32-700 Bochnia. Do tych stref należą na trenie gminy Bochnia")
BOC_RD = ("Na terenie gminy Rzezawa: - Strefa zbiorowego zaopatrzenia Gmina Rzezawa. Na terenie gminy Drwinia: -Strefa "
          "zbiorowego zaopatrzenia Gmina Drwinia.")
TUCH = "Wodociąg Tuchów (ujęcie powierzchniowe) – woda ujmowana jest z rzeki Biała"

BZ_NOTE = ("Two sources: the gmina's 2017 notice of the county inspector names the gmina's villages on the "
           "Brzesko-Łukanowice waterworks; PSSE Tarnów 2025 (" + LUK_URL + ") types that waterworks: “" + LUK + "”.")
ROWS = [   # lau_id, category, confidence, source key, quotes, note, water body
    ("1001121241603", "Groundwater", "high", "tar",
     ["W gminie Lisia Góra ludność zaopatrywana jest z 1 wodociągu zbiorowego zaopatrzenia w wodę",
      "Wodociąg Łęg Tarnowski (ujęcie podziemne) – woda ujmowana jest z 9 studni wierconych"], "", ""),
    ("1001121241607", "Surface water", "high", "tar",
     ["W gminie Rzepiennik Strzyżewski ludność zaopatrywana jest z 1 wodociągu zbiorowego zaopatrzenia", TUCH], "",
     "Biała"),
    ("1001121241606", "Surface water", "high", "tar",
     ["W gminie Ryglice ludność zaopatrywana jest w wodę z 2 wodociągów zbiorowego zaopatrzenia: 1. wodociąg Tuchów",
      "(z wody korzysta ok. 1560 mieszkańców miejscowości Zalasowa)", TUCH],
     "About 1,560 people in Zalasowa get water from the Tarnów waterworks; the rest from Tuchów (river Biała).",
     "Biała"),
    ("1001121241614", "Surface water", "high", "tar",
     ["W gminie Zakliczyn ludność zaopatrywana jest z 1 wodociągu zbiorowego zaopatrzenia w wodę Łukanowice – Brzesko",
      LUK], "", "Dunajec"),
    ("1001121240202", "Surface water", "medium", "bz", [BZ], BZ_NOTE, "Dunajec"),
    ("1001121240204", "Surface water", "medium", "bz", [BZ], BZ_NOTE, "Dunajec"),
    ("1001121200102", "Surface water", "high", "boc", [BOC_SW, BOC_ZONES],
     "Bochnia rural gmina: zones supplied by the MPWiK Bochnia treatment station (river Raba).", "Raba"),
    ("1001121200107", "Surface water", "high", "boc", [BOC_SW, BOC_ZONES, BOC_RD],
     "Supplied by the MPWiK Bochnia treatment station (river Raba).", "Raba"),
    ("1001121200103", "Surface water", "high", "boc", [BOC_SW, BOC_ZONES, BOC_RD],
     "Supplied by the MPWiK Bochnia treatment station (river Raba).", "Raba"),
    ("1001121200908", "Groundwater", "low", "mys", ["Tokarnia 8799 0 0,00%"],
     "Table 2: nobody in the gmina is on a waterworks supervised by the inspector; households use their own wells "
     "or springs (counted as groundwater, as in CZ_README).", ""),
]

COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
        "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status", "notes",
        "water_body", "water_body_lat", "water_body_lon"]


def norm(s):
    return " ".join(s.split())


def main():
    texts = {k: norm((TXT / f"{k}.txt").read_text(encoding="utf-8")) for k in SOURCES}
    lau = {r["LAU_ID"]: r for r in csv.DictReader(open(BASE / "lau_2021_list.csv", encoding="utf-8"))
           if r["CNTR_CODE"] == "PL"}
    out = []
    assert norm(LUK) in texts["tar"]
    for lau_id, cat, conf, key, quotes, note, wb in ROWS:
        for q in quotes:
            assert norm(q) in texts[key], f"quote not in {key}: {q[:60]}"
        name, url, year = SOURCES[key]
        out.append({"country": "PL", "lau_id": lau_id, "municipality": lau[lau_id]["LAU_NAME"],
                    "population": str(int(float(lau[lau_id]["POP_2021"]))), "current_category": "",
                    "current_value_type": "", "found_category": cat, "confidence": conf,
                    "evidence": " … ".join(f"“{q}”" for q in quotes), "source_name": name, "source_url": url,
                    "year": year, "status": "found", "notes": note,
                    "water_body": wb, "water_body_lat": "", "water_body_lon": ""})
    with open(BASE / "PL_PL21.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, COLS)
        w.writeheader()
        w.writerows(out)
    print(f"PL_PL21.csv: {len(out)} rows")


if __name__ == "__main__":
    main()
