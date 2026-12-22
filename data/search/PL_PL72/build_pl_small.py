"""Build data/search/PL_PL72.csv (Świętokrzyskie) and data/search/PL_PL51.csv (Dolnośląskie): gminy without a value.

Same method as PL_PL22 (see PL_PL22_README.md): gminy with no public-supply intake of their own, typed from the
sanitary inspectorate's reports (and, for Starachowice, the NIK audit). Every quote is checked against the text.

    python data/search/PL_PL72/build_pl_small.py <dir with nik.txt sta.txt leg.txt lgc.txt>
"""
import csv, sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
TXT = Path(sys.argv[1])

SOURCES = {   # key: (source_name, url, year)
    "nik": ("NIK, Delegatura w Kielcach, wystąpienie pokontrolne: Przedsiębiorstwo Wodociągów i Kanalizacji w Starachowicach (I/24/005)",
            "https://www.nik.gov.pl/kontrole/wyniki-kontroli-nik/pobierz,lki~i_24_005_202410040946191728027979~id1~01,typ,k.pdf", "2024"),
    "sta": ("PSSE Staszów, Stan sanitarny powiatu staszowskiego 2025",
            "https://www.gov.pl/attachment/ebcca355-992f-49a5-8e06-8c74fa437d8d", "2025"),
    "leg": ("PSSE Legnica, Informacja o stanie bezpieczeństwa sanitarnego powiatu legnickiego w roku 2025",
            "https://www.gov.pl/attachment/b05b0094-3898-414b-a7b9-88331827796e", "2025"),
    "lgc": ("PSSE Legnica, Ocena stanu sanitarnego miasta Legnicy za 2025 rok",
            "https://www.gov.pl/attachment/71117070-bb91-42a4-bb49-3f0fa1d7d745", "2025"),
}

STA_GW = ("Na terenie powiatu staszowskiego zewidencjonowanych jest 13 ujęć wody przeznaczonej do spożycia przez ludzi, "
          "opartych na wodach podziemnych")
STA_ZONES = ("z dotychczas funkcjonującego wodociągu Wiązownica wydzielona została strefa zaopatrzenia w wodę "
             "Połaniec-Wiązownica oraz Osiek-Wiązownica, na terenie gminy Osiek wydzielono również strefę "
             "Osiek-Sulisławice (ujęcie wody z powiatu sandomierskiego)")
LEG = ("Wodociąg sieciowy Legnickiego Przedsiębiorstwa Wodociągów i Kanalizacji S.A. w Legnicy zaopatrujący miejscowości "
       "w gminach Miłkowice, Kunice, Krotoszyce i Legnickie Pole")
LGC = ("Wodociąg Legnickiego Przedsiębiorstwa Wodociągów i Kanalizacji S.A. w Legnicy zasilany jest z ujęcia "
       "powierzchniowego na rzece Kaczawie")
LGC_NOTE = ("Kind of water from the city report " + SOURCES["lgc"][1] + ": “" + LGC + "”.")

ROWS = {   # file: [(lau_id, category, confidence, source key, quotes, note, water body)]
    "PL_PL72": [
        ("1005261521101", "Groundwater", "high", "nik",
         ["Do zaopatrzenia mieszkańców miasta Starachowic w wodę wykorzystywano ujęcie głębinowe wody „Trębowiec” "
          "położone w województwie mazowieckim",
          "Ujęcie Trębowiec składa się z siedmiu studni głębinowych"],
         "The intake lies in Mazowieckie, so the gmina shows no withdrawal of its own in GUS BDL.", ""),
        ("1005261531205", "Groundwater", "high", "sta", [STA_GW, STA_ZONES],
         "Połaniec buys water from the Wiązownica waterworks (powiat staszowski, groundwater).", ""),
        ("1005261531204", "Groundwater", "medium", "sta", [STA_GW, STA_ZONES],
         "Osiek: Wiązownica (groundwater) plus a zone on an intake in Sandomierz county, kind not stated; no shares.",
         ""),
    ],
    "PL_PL51": [
        ("1003021020905", "Surface water", "medium", "leg", [LEG], LGC_NOTE, "Kaczawa"),
        ("1003021020906", "Surface water", "medium", "leg",
         [LEG, "oraz do 4 wsi w gminie Miłkowice"],
         LGC_NOTE + " Four villages are on the Okmiany waterworks of gmina Chojnów (kind not stated).", "Kaczawa"),
    ],
}

COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
        "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status", "notes",
        "water_body", "water_body_lat", "water_body_lon"]


def norm(s):
    return " ".join(s.split())


def main():
    texts = {k: norm((TXT / f"{k}.txt").read_text(encoding="utf-8")) for k in SOURCES}
    assert norm(LGC) in texts["lgc"]
    lau = {r["LAU_ID"]: r for r in csv.DictReader(open(BASE / "lau_2021_list.csv", encoding="utf-8"))
           if r["CNTR_CODE"] == "PL"}
    for stem, rows in ROWS.items():
        out = []
        for lau_id, cat, conf, key, quotes, note, wb in rows:
            for q in quotes:
                assert norm(q) in texts[key], f"quote not in {key}: {q[:60]}"
            name, url, year = SOURCES[key]
            out.append({"country": "PL", "lau_id": lau_id, "municipality": lau[lau_id]["LAU_NAME"],
                        "population": str(int(float(lau[lau_id]["POP_2021"]))), "current_category": "",
                        "current_value_type": "", "found_category": cat, "confidence": conf,
                        "evidence": " … ".join(f"“{q}”" for q in quotes), "source_name": name, "source_url": url,
                        "year": year, "status": "found", "notes": note,
                        "water_body": wb, "water_body_lat": "", "water_body_lon": ""})
        with open(BASE / f"{stem}.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, COLS)
            w.writeheader()
            w.writerows(out)
        print(f"{stem}.csv: {len(out)} rows")


if __name__ == "__main__":
    main()
