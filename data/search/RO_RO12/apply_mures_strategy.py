#!/usr/bin/env python3
"""Overlay Mureș county rows (RO_RO12.csv, plus two Bistrița-Năsăud communes in RO_RO11.csv that the
Târgu Mureș zonal system supplies) from the ADI "Aqua Invest Mureș" water strategy 2024-2030.

    python data/search/RO_RO12/apply_mures_strategy.py [path/to/strategy.pdf]

With the PDF path given, every quote is checked against the PDF text before writing. The strategy lists,
for each Aquaserv zonal system, the UATs the treated water is distributed to (operated by Aquaserv or
sold at the property limit) and names the raw-water source of the Reghin, Luduș and Sighișoara plants.
For the Târgu Mureș and Târnăveni plants it gives no source, so those rows rely on the operator's
company-wide statement (https://aquaserv.ro/apa) and stay `low`, like the rows already typed from it.
"""
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parents[1]
URL = ("https://www.primariaungheni.ro/wp-content/uploads/2024/11/"
       "Strategia-servicii-apa-canal-ADI-Aquainvest-Mures-NOI.pdf")
SRC = "ADI Aqua Invest Mureș, Strategia privind serviciul de alimentare cu apă și de canalizare 2024-2030"
YEAR = "2024"
AQ = ('The operator COMPANIA AQUASERV S.A. states for all its production: "Pentru producerea apei potabile '
      'se utilizează apă brută – sursă naturală de suprafață" (https://aquaserv.ro/apa).')

TM = ("Sistemul zonal de alimentare cu apa Targu Mures este operat de catre Compania Aquaserv SA Targu Mures "
      "si are ca sursa de apa potabila statia de tratare din Targu Mures. Apa tratata se distribuie catre "
      "urmatoarele Unitati Administrative Teritoriale:")
RG = "se alimenteaza din statia de tratare Reghin, avand ca sursa raul Gurghiu."
RG_LIST = ("Sistemul zonal de alimentare cu apa Reghin este operat de catre Compania Aquaserv SA Targu Mures "
           "si are ca sursa de apa potabila statia de tratare din Reghin. Apa tratata se distribuie catre "
           "urmatoarele Unitati Administrative Teritoriale:")
LU = "Se propune extinderea statiei de tratare a apei brute Ludus captate din raul Mures."
LU_LIST = ("Sistemul zonal de alimentare cu apa Ludus este operat de catre Compania Aquaserv SA Targu Mures "
           "si are ca sursa de apa potabila statia de tratare din Ludus. Apa tratata se distribuie catre "
           "urmatoarele Unitati Administrative Teritoriale:")
NEG = ("Localitatile apartinatoare UAT-urilor Mica, Bahnea, Zagar (Seleus), Coroisanmartin, nu dispun de "
       "sisteme centralizate de alimentare cu apa.")

S = "Surface water"
TM_NOTE = ("utility-level: the UAT is listed among those supplied by the Târgu Mureș zonal system; the "
           "strategy does not name that plant's raw-water source, so the operator's company-wide "
           "surface-water statement is used.")
RG_NOTE = "Reghin zonal system (Reghin plant, Gurghiu river); the UAT is listed among those it supplies."
LU_NOTE = "Luduș zonal system (Luduș plant, Mureș river); the UAT is listed among those it supplies."

# file stem -> lau_id -> (category, confidence, quotes, note, status)
ROWS = {"RO_RO12": {}, "RO_RO11": {}}
for lau, uat in [("119242", "UAT Sarmasu – orasul Sarmasu"), ("115389", "UAT Band – localitatile Band"),
                 ("118995", "UAT Raciu – localitatile Raciu"),
                 ("119527", "UAT Sanpetru de Campie – localitatile Sanpetru de Campie"),
                 ("118824", "UAT Pogaceaua – localitatile Pogaceaua"), ("119803", "UAT Sincai – localitatile Sincai"),
                 ("116340", "UAT Craiesti – localitatile Craiesti"), ("120502", "UAT Madaras – localitatea Madaras")]:
    ROWS["RO_RO12"][lau] = (S, "low", [TM, uat], TM_NOTE, "found")
for lau, uat in [("35312", "UAT Urmenis – localitatile Urmenis"),
                 ("34422", "UAT Silivasu de Campie – localitatile Silivasu de Campie")]:
    ROWS["RO_RO11"][lau] = (S, "low", [TM, uat], TM_NOTE + " The commune lies in Bistrița-Năsăud county "
                            "but is supplied from Mureș.", "found")
for lau, uat in [("119723", "UAT Suseni – localitatile Suseni si Luieriu"),
                 ("117783", "UAT Ideciu de Jos – localitatile Ideciu de Jos, Ideciu de Sus si Deleni"),
                 ("115708", "UAT Beica de Jos – localitatea Beica"),
                 ("120316", "UAT Voievodeni – Localitatile Voievodeni si Todal"),
                 ("115600", "UAT Bala – localitatile Bala si Ercea"),
                 ("115520", "UAT Batos – localitatile Batos, Goreni, Dedrad, Uila"),
                 ("115851", "UAT Breaza – localitatile Breaza, Filipisu Mare si Filipisu Mic")]:
    ROWS["RO_RO12"][lau] = (S, "medium", [RG_LIST, uat, RG], RG_NOTE, "found")
ROWS["RO_RO12"]["117998"] = (S, "low", [RG_LIST, "UAT Lunca – localitatile Lunca",
                                        "Localitatile Logig, Santu, Baita si Frunzeni din UAT Lunca nu dispun de sisteme de alimentare cu apa in prezent.", RG],
                             RG_NOTE + " Only Lunca village is supplied; the other villages have no system.", "found")
ROWS["RO_RO12"]["117319"] = (S, "low", ["Compania Aquaserv S.A. furnizeaza apa potabila la limita de proprietate in UAT Gurghiu", RG],
                             "Aquaserv sells water at the UAT boundary from the Reghin system (Gurghiu river); the "
                             "commune's own network and any local sources are not described.", "found")
for lau, uat in [("119386", "UAT Sanger – localitatile Sanger, Cipaieri si Barza"),
                 ("117275", "UAT Grebenisu de Campie – localitatile Grebenisu de Campie, Valea Sanpetrului"),
                 ("119750", "UAT Saulia – localitatile Saulia, Macicasesti"),
                 ("118370", "UAT Mihesu de Campie – localitatile Mihesu de Campie, Bujor"),
                 ("115824", "UAT Bogata – localitatile Bogata si Ranta"),
                 ("115236", "UAT Atintis – localitatile Atintis, Cecalaca, Botez, Istihaza"),
                 ("115771", "UAT Bichis – localitatile Bichis, Ozd, Ghimbut, Nandra"),
                 ("116046", "UAT Chetani – loalitatile Chetani, Hadareni, Grindeni")]:
    ROWS["RO_RO12"][lau] = (S, "medium", [LU_LIST, uat, LU], LU_NOTE, "found")
ROWS["RO_RO12"]["114603"] = (S, "medium", [
    "localitatile Albesti, Boiu si Topa (UAT Albesti) dispun de sistem de alimentare cu apa, cu sursa si "
    "tratare comuna. Sursa de apa bruta este raul Tarnava Mare"],
    "Sighișoara zonal system; the intake and plant are in Albești commune.", "found")
ROWS["RO_RO12"]["115076"] = (S, "low", ["Sursa de apa potabila este statia de tratare din Tarnaveni, iar apa potabila este prelevata din sistemul centralizat de alimentare cu apa potabila a Municipiului Tarnaveni."],
                             "utility-level: supplied from the Târnăveni plant; source kind from the operator's company-wide statement.", "found")
ROWS["RO_RO12"]["115575"] = (S, "low", ["Comuna Bagaciu se alimenteaza din sistemul centralizat de alimentare cu apa potabila a Municipiului Tarnaveni."],
                             "utility-level: supplied from the Târnăveni plant; source kind from the operator's company-wide statement.", "found")
# corrections: typed Surface water at company level, but the strategy says there is no central system
for lau in ["118209", "115307", "116171"]:
    ROWS["RO_RO12"][lau] = ("", "", [NEG],
                            "Documented negative: no centralised public supply; households use individual dug "
                            "wells. Replaces an earlier company-level Surface water row.", "no source found")


def check(pdf):
    import pypdf
    text = " ".join(" ".join((p.extract_text() or "") for p in pypdf.PdfReader(pdf).pages).split())
    bad = [q for f in ROWS.values() for v in f.values() for q in v[2] if " ".join(q.split()) not in text]
    assert not bad, f"quotes not found: {bad}"
    print("all quotes found in", pdf)


if len(sys.argv) > 1:
    check(sys.argv[1])

for stem, rows in ROWS.items():
    path = HERE / f"{stem}.csv"
    d = pd.read_csv(path, dtype=str, keep_default_na=False)
    assert not set(rows) - set(d.lau_id), set(rows) - set(d.lau_id)
    for lau, (cat, conf, quotes, note, status) in rows.items():
        i = d.index[d.lau_id == lau][0]
        ev = "The strategy states: " + " … ".join(f'"{q}"' for q in quotes)
        if conf == "low" and cat:
            ev += " " + AQ
        d.loc[i, ["found_category", "confidence", "evidence", "source_name", "source_url", "year",
                  "status", "notes"]] = [cat, conf, ev, SRC, URL, YEAR, status, note]
    d.to_csv(path, index=False)
    print(stem, f"updated {len(rows)} rows; found now {(d.status == 'found').sum()} of {len(d)}")
