#!/usr/bin/env python3
"""Overlay Bistrița-Năsăud rows on data/search/RO_RO11.csv from the Aquabis county master plan.

Source: Aquabis S.A., "Actualizare Master Plan - Extinderea si reabilitarea infrastructurii de apa
si apa uzata in judetul Bistrita-Nasaud", chapter 2 "Analiza situatiei curente" (2022), file
"Cap 2 Situatia existenta_rev.pdf" inside the archive published on https://www.aquabis.ro/master-plan/.

    python data/search/RO_RO11/apply_bn_masterplan.py [path/to/Cap 2 Situatia existenta_rev.pdf]

With the PDF path given, every quote is checked against the PDF text before writing.
Run after build_csv.py and apply_anar_intakes.py (it only rewrites the rows listed below).
"""
import sys
from pathlib import Path

import pandas as pd

CSV = Path(__file__).resolve().parents[1] / "RO_RO11.csv"
URL = "https://www.aquabis.ro/wp-content/uploads/2023/03/master_plan.rar"
SRC = ("Aquabis, Actualizare Master Plan apă și apă uzată județul Bistrița-Năsăud, "
       "cap. 2 Analiza situației curente (2022)")
YEAR = "2022"

BIS = ("Alimentarea cu apa a Sistemul Zonal Bistrita se realizeaza din urmatoarele surse de apa bruta: "
       "I.1.Sursa de suprafata raul Bistrita I.2.Sursa Cusma")
BIS_N = ("Bistrița zonal system: surface intake on the Bistrița river (1,300 l/s) plus the small Cușma "
         "spring source (28–30 l/s), so almost all of the water is surface water.")
BEC = "Alimentarea cu apa a Sistemul Zonal Beclean se realizeaza din sursa de suprafata Sasarm situata pe raul Somesul Mare."
NAS = "Alimentarea cu apa a Sistemul Zonal Nasaud se realizeaza din sursa de suprafata Raul Rebra."
BAR = ("Alimentarea cu apa a SZA Bargau se realizeaza printr-o captare de suprafata, din bazinul "
       "compensator al centralei hidro-electrice Colibita.")
MR = ("Alimentarea cu apa in Sistemul Maieru-Rodna se realizeaza prin captare din raul Anies si din "
      "paraul Blidireasa printr-o priza tiroleza.")

S, G = "Surface water", "Groundwater"
# lau_id: (category, confidence, [quotes], note)
ROWS = {
    # --- Bistrița zonal system (Bistrița river) ---
    "33202": (S, "medium", ["Subsistemul de alimentare cu apa al localitatilor Dumitra, Cepari si Tarpiu este racordat la sistemul de alimentare cu apa Bistrita", BIS], BIS_N),
    "32704": (S, "low", ["Subsistemul de alimentare cu apa al localitatilor Budus si Budacu de Jos este racordat la sistemul de alimentare cu apa Bistrita", BIS], BIS_N + " Jelna village is on the Cușma line, hence low."),
    "34903": (S, "medium", ["Subsistemul de alimentare cu apa Sintereag este racordat la aductiunea zonala Bistrita-Lechinta", BIS], BIS_N),
    "34690": (S, "medium", ["Subsistemul de alimentare cu apa al localitatii Sieu - Magherus este racordat la sistemul zonal de alimentare cu apa Bistrita", BIS], BIS_N),
    "33275": (S, "medium", ["Subsistemul de alimentare cu apa al localitatilor Galatii Bistritei, Albestii Bistritei, Dipsa si Tonciu este racordat la sistemul de alimentare cu apa Bistrita", BIS], BIS_N),
    "34985": (S, "medium", ["Subsistemul de alimentare cu apa al localitatii Teaca este racordat la sistemul zonal de alimentare cu apa Bistrita", BIS], BIS_N),
    "34770": (S, "medium", ["Subsistemul de alimentare cu apa al localitatilor Agrisu de Sus si Agrisu de Jos este racordat la aductiunea zonala Bistrita-Lechinta", BIS], BIS_N + " Bretea and Coasta are on the same main."),
    "33989": (S, "medium", ["Subsistemul de alimentare cu apa al localitatilor Nimigea de Jos, Nimigea de Sus, Mocod, Floresti, Mintiu si Taure este racordat la subsistemul de alimentare cu apa Sintereag si deci la sistemul zonal Bistrita.", BIS], BIS_N),
    "34075": (S, "medium", ["Subsistemul de alimentare cu apa Nuseni este racordat la sistemul zonal Bistrita", BIS], BIS_N),
    "33435": (S, "medium", ["Subsistemul de alimentare Lechinta este racordat la sistemul zonal de alimentare cu apa Bistrita", BIS], BIS_N),
    "33658": (S, "medium", ["Subsistemul de alimentare Matei este racordat la sistemul zonal de alimentare cu apa Bistrita", BIS], BIS_N),
    "32884": (S, "low", ["Subsistemul de alimentare cu apa al localitatii Orheiu Bistritei este racordat la sistemul de alimentare cu apa Bistrita", BIS], BIS_N + " Satu Nou village is on the Cușma line, hence low."),
    "33541": (S, "low", ["Localitatea Livezile este deservita de sistemul zonal Bargau", BAR], "Livezile village is on the Bârgău system (Colibița, surface); Dorolea and Cușma villages are on the Cușma line (springs plus a stream intake), hence low."),
    # --- Beclean zonal system (Someșul Mare) ---
    "32660": (S, "medium", ["Subsistemul de apa care alimenteaza localitatile Branistea si Malut este racordat la sistemul de alimentare cu apa al orasului Beclean.", BEC], "Beclean zonal system, surface intake on the Someșul Mare."),
    "35269": (S, "medium", ["Subsistemul de apa care alimenteaza localitatile Uriu, Cristestii Ciceului si Ilisua este racordat la subsistemul de alimentare cu apa al orasului Beclean", BEC], "Beclean zonal system, surface intake on the Someșul Mare."),
    "34173": (S, "medium", ["Subsistemul de apa care alimenteaza localitatile Reteag, Bata si Ciceu Mihaiesti este racordat la subsistemul de alimentare cu apa Uriu (si implicit la subsistemul Beclean)", BEC], "Beclean zonal system, surface intake on the Someșul Mare."),
    "32955": (S, "medium", ["Subsistemul de apa care alimenteaza localitatile Ciceu Giurgesti si Negrilesti este racordat la subsistemul de alimentare cu apa Petru Rares si implicit la subsistemele Uriu si Beclean", BEC], "Beclean zonal system, surface intake on the Someșul Mare."),
    "32811": (S, "medium", ["Subsistemul de apa care alimenteaza localitatile Caianu Mic si Caianu Mare este racordat la subsistemul de alimentare cu apa Uriu si implicit la subsistemul Beclean", BEC], "Beclean zonal system, surface intake on the Someșul Mare."),
    "33122": (S, "medium", ["Subsistemul de apa care alimenteaza localitatile Chiuza, Sasarm si Piatra este racordat la subsistemul de alimentare cu apa al orasului Beclean", BEC], "Beclean zonal system, surface intake on the Someșul Mare."),
    # --- Năsăud zonal system (Rebra river) ---
    "34280": (S, "medium", ["sursa de apa pentru localitatea Rebrisoara este asigurata din captarea de suprafata aflata pe raul Rebra", NAS], "Năsăud zonal system, surface intake on the Rebra."),
    "33248": (S, "medium", ["Sursa de apa necesara pentru subsistemul Feldru s-a asigurat printr-un racord la statia de pompare din gospodaria de apa Rebrisoara (ST Rebra).", NAS], "Năsăud zonal system, surface intake on the Rebra."),
    "34397": (S, "medium", ["Subsistemul de apa care alimenteaza localitatea Salva este racordat la subsistemul de alimentare cu apa al orasului Nasaud.", NAS], "Năsăud zonal system, surface intake on the Rebra."),
    # --- Bârgău zonal system (Colibița) ---
    "34235": (S, "medium", ["Comuna este alcatuita din doua sate Prundu Bargaului si Susenii Bargaului. Sistemul zonal Bargau deserveste aceste doua localitati.", BAR], "Bârgău zonal system, fed from the Colibița hydro plant's compensation basin."),
    "33382": (S, "medium", ["In prezent, sistemul zonal Bargau deserveste localitatile Josenii Bargaului, Mijlocenii Bargaului si Rusu Bargaului.", BAR], "Bârgău zonal system, fed from the Colibița hydro plant's compensation basin."),
    "35090": (S, "medium", ["Localitatile Tiha Bargaului si Tureac sunt deservite de sistemul zonal Bargau.", BAR], "Bârgău zonal system, fed from the Colibița hydro plant's compensation basin."),
    # --- Maieru-Rodna (Anieș) ---
    "33621": (S, "medium", ["Sistemul de alimentare Maieru-Rodna deserveste localitatile Maieru si Anies din cadrul comunei Maieru si Rodna din cadrul comunei Rodna.", MR], "Surface intakes on the Anieș and the Blidireasa."),
    "34333": (S, "medium", ["Sistemul de alimentare Maieru-Rodna deserveste localitatile Maieru si Anies din cadrul comunei Maieru si Rodna din cadrul comunei Rodna.", MR], "Surface intakes on the Anieș and the Blidireasa."),
    # --- local systems ---
    "33603": (S, "medium", ["Alimentarea cu apa a sistemului Lunca Ilvei se realizeaza din paraul Pietrelor."], "Local surface intake."),
    "33337": (G, "medium", ["Alimentarea cu apa a sistemul local Ilva Mare se realizeaza din doua captari subterane de izvor"], "Two captured springs."),
    "33514": (G, "medium", ["Asigurarea cerintei de apa pentru sistemul Lesu se realizeaza prin intermediul sursei de apa subterana constituita dintr-un dren"], "Groundwater drain."),
    "34645": (G, "medium", ["Sursa de apa pentru localitatea Sieu este reprezentata de catre izvorul Cald"], "Captured springs; Șoimuș village has its own local system (source not stated)."),
    "33177": (G, "medium", ["Asigurarea cerintei de apa pentru sistemul Cosbuc se realizeaza prin intermediul a 3 izvoare ce sunt captate separat"], "Three captured springs; to be connected to the Năsăud zonal system."),
    "34262": (G, "medium", ["sursa de apa bruta: sursa subterana, prin dren, cu lungimea L = 80 m si o capacitate de 4,0 l/s"], "Groundwater drain."),
    "33729": (G, "medium", ["Captare sursa subterana: drenuri (L= 13.078 m)."], "Groundwater drains."),
    "34850": (G, "medium", ["Captare sursa subterana: captari izvoare de coasta"], "Hillside springs (Poiana Tomii, Călimani)."),
    "33881": (G, "medium", ["Captarea apei se realizeaza din subteran, din doua puturi de mica adancime"], "Two shallow wells."),
    "33845": (G, "medium", ["Apa necesara sistemului de alimentare cu apa pentru localitatea Micestii de Campie este asigurata din panza freatica"], "Phreatic wells; Visuia also from phreatic wells."),
    "34477": (G, "medium", ["Localitatea Salcuta: captarea apelor din panza freatica printr-un dren subteran"], "Phreatic drains in each village."),
    # correction: the town was typed Surface water at utility level; the plan describes its own wells
    "32599": (G, "medium", ["Alimentarea cu apa in Sistemul Sangeorz se realizeaza din sursa subterana – strat freatic raul Somesul Mare"], "14 wells (9 in use) in the Someșul Mare terrace fed by river infiltration; replaces the earlier utility-level Surface water attribution."),
}


def check(pdf):
    import pypdf
    text = " ".join(" ".join((p.extract_text() or "") for p in pypdf.PdfReader(pdf).pages).split())
    bad = [q for v in ROWS.values() for q in v[2] if " ".join(q.split()) not in text]
    assert not bad, f"quotes not found: {bad}"
    print("all quotes found in", pdf)


if len(sys.argv) > 1:
    check(sys.argv[1])

d = pd.read_csv(CSV, dtype=str, keep_default_na=False)
missing = set(ROWS) - set(d.lau_id)
assert not missing, missing
for lau, (cat, conf, quotes, note) in ROWS.items():
    i = d.index[d.lau_id == lau][0]
    d.loc[i, ["found_category", "confidence", "source_name", "source_url", "year", "status"]] = \
        [cat, conf, SRC, URL, YEAR, "found"]
    d.loc[i, "evidence"] = "The master plan states: " + " … ".join(f'"{q}"' for q in quotes)
    d.loc[i, "notes"] = note + " Source file: master_plan.rar > Cap 2 Situatia existenta_rev.pdf."
d.to_csv(CSV, index=False)
print(f"updated {len(ROWS)} rows; found now {(d.status == 'found').sum()} of {len(d)}")
