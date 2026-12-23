"""Build data/search/PL_PL22.csv: Śląskie gminy that have no value on the map.

These gminy have no public-supply intake of their own (GUS BDL P3928 shows 0 withdrawal), so they are missing from
the GUS withdrawal layer. They buy their water; the county sanitary-state reports of the PSSE (Państwowa Powiatowa
Stacja Sanitarno-Epidemiologiczna) say from whom and of what kind.

    python data/search/PL_PL22/build_pl22.py <dir with mik.txt psz.txt ryb.txt zyw.txt>

The .txt files are pdftotext/pypdf text of the reports in SOURCES (not committed). Every quote is checked against
them (whitespace collapsed) before the CSV is written.
"""
import csv, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
TXT = Path(sys.argv[1])

SOURCES = {   # key: (source_name, url, year)
    "mik": ("PSSE Tychy, Ocena stanu bezpieczeństwa sanitarnego powiatu mikołowskiego w 2025 r.",
            "https://www.gov.pl/attachment/0d60623e-9d58-4ce8-87a3-4a049aa1f3d4", "2025"),
    "psz": ("PSSE Tychy, Ocena stanu bezpieczeństwa sanitarnego powiatu pszczyńskiego w 2025 r.",
            "https://www.gov.pl/attachment/c143e5fa-6903-4b85-9276-bc562659071a", "2025"),
    "ryb": ("PSSE Rybnik, Stan sanitarny na terenie Miasta Rybnika, Powiatu Rybnickiego i Miasta Żory w 2023 roku",
            "https://www.gov.pl/attachment/24a0bc74-ef4f-4228-bda3-d07fe7ee0870", "2023"),
    "zyw": ("PSSE Żywiec, Ocena stanu sanitarnego powiatu żywieckiego za 2025 r.",
            "https://www.gov.pl/attachment/f3481f05-1a8c-49c6-9b00-9c92354783a4", "2025"),
}

GPW_MIK = ("Łaziska Górne, Wyry i Orzesze- Rejonowe Przedsiębiorstwo Wodociągów i Kanalizacji S.A. z siedzibą przy "
           "ul. Sadowej 4 w Tychach. Mieszkańcy gmin zaopatrywani są w wodę pochodzenia powierzchniowego kupowaną od "
           "Górnośląskiego Przedsiębiorstwa Wodociągów w Katowicach")
GPW_PSZ = ("Mieszkańcy tych gmin zaopatrywani są w całości w wodę pochodzenia powierzchniowego kupowaną od "
           "Górnośląskiego Przedsiębiorstwa Wodociągów w Katowicach")
RYB = ("Jejkowice oraz Świerklany (w dwóch ostatnich całość wody dostarczanej w ramach zbiorowego zaopatrzenia "
       "pochodzi z ujęć powierzchniowych)")
ZYW = "W gminach Koszarawa i Ujsoły w roku 2025 brak było wodociągów zbiorowego zaopatrzenia w wodę."
RYBOWKA = "Mieszkańcy Orzesza-Rybówki zaopatrywani są w wodę pochodzenia podziemnego z ujęcia w Bełku."
PSZ_LIST = "Miedźna- Gminny Zakład Gospodarki Komunalnej Sp. z o.o. Gilowice, ul. Lompy 19; − Goczałkowice- Gmina Goczałkowice- Zdój, ul. Szkolna 13; − Kobiór- Rejonowe Przedsiębiorstwo Wodociągów i Kanalizacji S.A. Tychy, ul. Sadowa 4; − Suszec- Przedsiębiorstwo Gospodarki Komunalnej Sp. z o.o.; Suszec, ul. Ogrodowa 2."

GPW_NOTE = "Water bought from GPW Katowice (Górnośląskie Przedsiębiorstwo Wodociągów); the report does not name the intake."
ROWS = [   # lau_id, category, confidence, source key, quotes, note
    ("1001241510801", "Surface water", "high", "mik", [GPW_MIK], GPW_NOTE),
    ("1001241510805", "Surface water", "high", "mik", [GPW_MIK], GPW_NOTE),
    ("1001241510803", "Surface water", "medium", "mik", [GPW_MIK, RYBOWKA],
     GPW_NOTE + " The village of Orzesze-Rybówka is on groundwater (Bełk intake); no shares given."),
    ("1001241511003", "Surface water", "high", "psz", [PSZ_LIST, GPW_PSZ], GPW_NOTE),
    ("1001241511002", "Surface water", "high", "psz", [PSZ_LIST, GPW_PSZ], GPW_NOTE),
    ("1001241511006", "Surface water", "high", "psz", [PSZ_LIST, GPW_PSZ], GPW_NOTE),
    ("1001241491203", "Surface water", "high", "ryb", [RYB], "Report for 2023; the intakes are not named for the gmina."),
    ("1001241491205", "Surface water", "high", "ryb", [RYB], "Report for 2023; the intakes are not named for the gmina."),
    ("1001241441705", "Groundwater", "low", "zyw", [ZYW],
     "No public water supply in the gmina: households use their own wells or springs (counted as groundwater, as in "
     "CZ_README)."),
    ("1001241441714", "Groundwater", "low", "zyw", [ZYW],
     "No public water supply in the gmina: households use their own wells or springs (counted as groundwater, as in "
     "CZ_README)."),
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
    for lau_id, cat, conf, key, quotes, note in ROWS:
        for q in quotes:
            assert norm(q) in texts[key], f"quote not in {key}: {q[:60]}"
        name, url, year = SOURCES[key]
        out.append({"country": "PL", "lau_id": lau_id, "municipality": lau[lau_id]["LAU_NAME"],
                    "population": str(int(float(lau[lau_id]["POP_2021"]))), "current_category": "",
                    "current_value_type": "", "found_category": cat, "confidence": conf,
                    "evidence": " … ".join(f"“{q}”" for q in quotes), "source_name": name, "source_url": url,
                    "year": year, "status": "found", "notes": note,
                    "water_body": "", "water_body_lat": "", "water_body_lon": ""})
    with open(BASE / "PL_PL22.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, COLS)
        w.writeheader()
        w.writerows(out)
    print(f"PL_PL22.csv: {len(out)} rows")


if __name__ == "__main__":
    main()
