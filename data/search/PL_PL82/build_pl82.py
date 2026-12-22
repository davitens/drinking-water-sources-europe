"""Build data/search/PL_PL82.csv: Podkarpackie gminy that have no value on the map.

These gminy have no public-supply intake of their own (GUS BDL P3928 shows 0 withdrawal), so they are missing from
the GUS withdrawal layer. They buy their water; the county sanitary-state reports of the PSSE (Państwowa Powiatowa
Stacja Sanitarno-Epidemiologiczna) say from whom and of what kind.

    python data/search/PL_PL22/build_pl82.py <dir with kro.txt w2010.txt san.txt kol.txt>

The .txt files are pdftotext/pypdf text of the reports in SOURCES (not committed). Every quote is checked against
them (whitespace collapsed) before the CSV is written.
"""
import csv, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
TXT = Path(sys.argv[1])

SOURCES = {   # key: (source_name, url, year)
    "kro": ("PSSE Krosno, Stan sanitarny miasta Krosna i powiatu krośnieńskiego za 2025 rok",
            "https://www.gov.pl/attachment/bce9a8fe-06d6-4c9f-883d-1ba0b10a9658", "2025"),
    "w2010": ("Tchórzewska-Cieślak & Pietrucha, The analysis of the exploitation of the water network on the example of the Krosno water network (WODA 2010)",
              "https://water.put.poznan.pl/images/fullpapers/2010/DYSTRYBUCJA_WODY/119_WODA2010_T2_WODA_2010_T2.pdf", "2010"),
    "san": ("PSSE Sanok, Stan sanitarno-higieniczny powiatu sanockiego za rok 2023",
            "https://www.gov.pl/attachment/0dfe5cc3-f91d-493a-9c11-c3ebf40c9a4b", "2023"),
    "kol": ("PSSE Kolbuszowa, Ocena stanu sanitarnego powiatu kolbuszowskiego za 2025 r.",
            "https://www.gov.pl/attachment/a009756b-54ac-4021-bfd0-8b956f762408", "2025"),
}

KRO = ("z Wodociągu sieciowego Krosno dostarczana jest do 9 gmin powiatu. Są to gminy: Rymanów, Chorkówka, Jedlicze, "
       "Miejsce Piastowe, Wojaszówka, Krościenko Wyżne, Korczyna, Iwonicz-Zdrój oraz miasto/gmina Krosno")
KRO_ZUW = ("Woda produkowana jest w 3 zakładach: ZUW „Wisłok” w Sieniawie, ZUW „Wisłok” Iskrzynia w Krościenku Wyżnym "
           "i ZUW „Jasiołka” w Szczepańcowej")
W2010 = ("is supplied with water from three surface water intakes. Intakes in Sieniawa and Iskrzynia take water from the "
         "river Wisłok, whereas intake in Szczepańcowa from the river Jasiołka")
KRO_NOTE = ("Kind of water from a second source: " + "https://water.put.poznan.pl/images/fullpapers/2010/DYSTRYBUCJA_WODY/"
            "119_WODA2010_T2_WODA_2010_T2.pdf (2010): the Krosno network “" + W2010 + "”.")
KOL = ("Na terenie powiatu kolbuszowskiego funkcjonuje sześć wodociągów, które zaopatrują w wodę wszystkie miejscowości "
       "powiatu. Źródłem zaopatrzenia ludności w wodę przeznaczoną do spożycia są ujęcia podziemne")
ROWS = [   # lau_id, category, confidence, source key, quotes, note, water body
    ("1006181336101", "Surface water", "high", "kro", [KRO, KRO_ZUW], KRO_NOTE, "Wisłok; Jasiołka"),
    ("1006181330704", "Surface water", "medium", "kro", [KRO, KRO_ZUW],
     KRO_NOTE + " Jedlicze: distribution by Jedlickie PGKiM; other local supplies in the gmina not quantified.",
     "Wisłok; Jasiołka"),
    ("1006181330707", "Surface water", "medium", "kro", [KRO, KRO_ZUW],
     KRO_NOTE + " Other local supplies in the gmina not quantified.", "Wisłok; Jasiołka"),
    ("1006181330706", "Surface water", "medium", "kro", [KRO, KRO_ZUW],
     KRO_NOTE + " Other local supplies in the gmina not quantified.", "Wisłok; Jasiołka"),
    ("1006181331702", "Surface water", "medium", "san",
     ["Zakład Gospodarki Komunalnej w Besku, ul. Starowiejska 99 38-524 Besko Sieć rozdzielcza Besko 3200 101-1000 "
      "Woda powierzchniowa"],
     "3,200 of the gmina's about 4,500 people are on this network (water from the Krosno system, supervised by PSSE "
     "Krosno); the rest not stated.", ""),
    ("1006181350601", "Groundwater", "high", "kol", [KOL], "", ""),
    ("1006181350606", "Groundwater", "high", "kol", [KOL], "", ""),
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
    assert norm(W2010) in texts["w2010"]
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
    with open(BASE / "PL_PL82.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, COLS)
        w.writeheader()
        w.writerows(out)
    print(f"PL_PL82.csv: {len(out)} rows")


if __name__ == "__main__":
    main()
