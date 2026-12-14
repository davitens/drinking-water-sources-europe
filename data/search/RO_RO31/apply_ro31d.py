#!/usr/bin/env python3
"""Fourth pass (search/ro-ro31d): add sourced rows for Sud-Muntenia.

Never overwrites a row whose status is already `found`; every other row it
touches is replaced. Run from the repository root:

    python data/search/RO_RO31/apply_ro31d.py

Sources (all opened by hand, see data/search/RO/leads.md):
  TRMP = Consiliul Judetean Teleorman, "Master Plan actualizat - Reabilitarea si
         extinderea sistemelor de alimentare cu apa si canalizare in judetul
         Teleorman", capitolul 2 "Analiza situatiei existente" (2010). One
         section per agglomeration with a "Surse de apa" subsection that names
         the wells, drains or springs of that agglomeration.
"""
import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
CSV = BASE / "RO_RO31.csv"

TRMP = ("Consiliul Județean Teleorman, «Master Plan actualizat — Reabilitarea și "
        "extinderea sistemelor de alimentare cu apă și canalizare în județul "
        "Teleorman», cap. 2 «Analiza situației existente» (2010)")
TRMP_URL = "http://www.alexandria.ro/wp-content/uploads/MP_TR_Final_Capitolul_2.pdf"

ROWS = {}


def add(lau, cat, conf, ev, src, url, year, notes, wb="", lat="", lon="",
        status="found"):
    assert lau not in ROWS, lau
    ROWS[lau] = dict(category=cat, confidence=conf, evidence=ev, source_name=src,
                     source_url=url, year=year, notes=notes, water_body=wb,
                     water_body_lat=lat, water_body_lon=lon, status=status)


def tr(lau, section, ev, note="", conf="medium", cat="Groundwater"):
    add(lau, cat, conf, ev, TRMP, TRMP_URL, "2010",
        f"System-level: the county master plan's section 2.10.1.{section} "
        f"«Surse de apa» for this agglomeration, which is the commune's public "
        f"supply system." + (f" {note}" if note else ""))


# ------------------------------------------- Teleorman master plan (2010)
tr("151996", 7,
   "«Sursa de alimentare cu apa o constituie subteranul de adancime exploatat "
   "prin intermediul a doua foraje amplasate in extremitatea vestica a satului "
   "Balaci» and «Instalatii de captare: 2 foraje … H=149,5m» (two 149.5 m "
   "boreholes for Balaci, Tecuci and Burdeni).")

tr("155083", 8,
   "«Comuna Beciu este alimentata cu apa din sursa de la Plopii Slavitesti»; the "
   "plan's Plopii-Slăvitești section gives that system's source as «Subteran, 5 "
   "puturi forate de medie adancime» (five medium-depth boreholes).",
   "utility-level: the commune is supplied from the neighbouring Plopii-Slăvitești "
   "system, not from an installation of its own.", conf="low")

tr("155092", 9,
   "«Sursa de alimentare cu apa a comunei o constituie acviferul de adancime "
   "medie. Captarea apei se face din 2 foraje … (Q=4,5 l/s, H=65 m)» (the "
   "commune's supply comes from the medium-depth aquifer through two boreholes).")

tr("152083", 10,
   "«Sursa de apa o constituie subteranul de mare adancime … Captarea apei este "
   "asigurata prin intermediul a 3 foraje» in Blejești, Baciu and Sericu (three "
   "100 m boreholes).")

tr("152127", 11,
   "«Sursa de apa o constituie acviferul cantonat in Stratele de Fratesti. "
   "Captarea apei se realiza prin 4 foraje cu adancimea de aproximativ 40 m» "
   "(four boreholes in the Frătești aquifer).")

tr("152234", 12,
   "«Sursa de apa o constitui subteranul cantonat in Stratele de Fratesti. S-a "
   "forat un put de mare adancime» (the commune's source is a deep borehole in "
   "the Frătești aquifer).")

tr("152252", 13,
   "«Sursa de alimentare cu apa o constituie subteranul de mica si medie adancime "
   "exploatat prin intermediul a 2 fronturi de captare» with «Cele 6 foraje» "
   "(two well fields, six boreholes).")

tr("152350", 14,
   "«Captarea apei se asigura cu ajutorul unui foraj F1 (Dn=250 mm, H=80 m, Q=4 "
   "l/s)» for Călinești, «un foraj F2 … H=80 m» for Copăceanca and Mărița and «un "
   "foraj F3 … H=95 m» for Licuriciu and Antonești (one borehole per system).")

tr("152528", 15,
   "«Sursa de alimentare cu apa o constituie subteranul de adancime exploatat "
   "prin intermediul a trei foraje» of 150 m (three deep boreholes at "
   "Ciolăneștii din Deal).")

tr("152582", 16,
   "«Sursa de apa o constituie acviferul de mare adancime cantonat in Stratele de "
   "Fratesti … Captarea apei se asigura prin intermediul a doua foraje de mare "
   "adancime» of 150 m (two boreholes).")

tr("151932", 17,
   "«Captarea apei se asigura prin intermediul a doua foraje» of 80 and 95 m "
   "(the commune's two boreholes).")

tr("152760", 19,
   "«Sursa de alimentare cu apa o constituie subteranul de adancime exploatat "
   "prin intermediul a 3 foraje … (H=150 m)» (three 150 m boreholes at "
   "Dobrotești).",
   "The plan describes the system of the village Dobrotești only; the commune's "
   "second village, Merișani, is not covered.")

tr("152902", 20,
   "«Sursa de apa reprezinta acviferul interceptat la adincimi cuprinse intre 25 "
   "– 55 m. Frontul de captare … este compus din trei puturi» (three 50 m "
   "boreholes at Drăgănești-Vlașca, plus two at Comoara).")

tr("155118", 21,
   "«Sursa de apa: acviferul de medie adancime … Captarea apei se asigura prin "
   "intermediul a patru foraje de medie adancime» of 65 m (four boreholes).")

tr("155127", 22,
   "«Acviferul cantonat in stratele de Fratesti … Captarea apei pentru "
   "localitatile Clanita si Frasinet se asigura prin intermediul a doua foraje de "
   "medie adancime» of 70 m (two boreholes).")

tr("152948", 23,
   "«Captarea apei subterane se face din stratul de medie adancime prin drenuri» "
   "— a new 200 m horizontal drain and the rehabilitated existing drains "
   "(groundwater collected by drains).")

tr("153062", 24,
   "«Sursa de alimentare cu apa o constituie un campul de puturi (doue foraje) "
   "amplasat in extremitatea sudica a satului Ciurari-Deal» (two 100 m "
   "boreholes).",
   "The plan says the system serves 1,200 of the commune's inhabitants; the "
   "other villages' supply is not described.")

tr("151736", 25,
   "«Satul Islaz: 4 foraje de exploatare de 40 m de adancime fiecare» and «Satul "
   "Moldoveni: 2 foraje de exploatare de 40 m adancime» (six shallow boreholes "
   "for the commune's two villages).")

tr("153124", 26,
   "«Izvoare de creasta … Captarea apei este asigurata prin intermediul a trei "
   "drenuri» — two drains at Lisa and one at Vânători capture crest springs "
   "(springs count as groundwater).")

tr("153151", 28,
   "«Sursa: Subteran, 6 puturi forate de medie adancime, paraul Siu, mal stang» "
   "(six medium-depth boreholes).",
   "The plan states «Comuna Saelele este alimentata cu apa din Lunca» and counts "
   "that commune in the same system.")

tr("153277", 29,
   "«Sursa de apa o constituie acviferul de adancime cantonat in Stratele de "
   "Fratesti … Captarea apei se asigura prin intermediul a doua foraje» of 90 m "
   "(two boreholes).")

tr("153204", 30,
   "«Sursa de apa o constituie subteranul de media adancime cantonat in "
   "complexul acvifer Stratele de Fratesti, exploatat prin intermdiul a 3 "
   "foraje» (three boreholes).")

tr("153339", 31,
   "«Sursa de alimentare cu apa a comunei o constituie subteranul de adancime "
   "exploatat prin intermediul unui front de captare alcatuit din 7 foraje» of "
   "60 m, three of them in service (seven boreholes).")

tr("153543", 32,
   "«Sursa de apa o constituie subteranul de adancime cantonat in Stratele de "
   "Fratesti. Captarea apei este asigurata prin intermediul a patru foraje de "
   "adancime» of 85 m (four boreholes).")

tr("153561", 33,
   "«Sursa de apa (izvor) este amplasata in partea estica a comunei … Captarea "
   "apei se asigura prin 6 drenuri (L=60 m) interceptoare» of the springs Stângă "
   "Mare and Stângă Mică (captured springs count as groundwater).")

tr("153623", 35,
   "«Subteran, 5 puturi forate de medie adancime la malul stang al paraului Siu» "
   "and «un front de captare format din 5 puturi de medie adancime … H=125 m» "
   "(five 125 m boreholes).")

tr("151834", 37,
   "«Frontul de captare este amplasat in partea de vest a satului Calomfiresti si "
   "este format din 6 puturi» (six boreholes at Calomfirești).")

tr("155145", 38,
   "«Comuna Saelele este alimentata cu apa din sistemul comunei Lunca»; the Lunca "
   "system's source is «Subteran, 6 puturi forate de medie adancime» (six "
   "medium-depth boreholes).",
   "utility-level: the commune is supplied from the Lunca system, not from an "
   "installation of its own.", conf="low")

tr("154228", 40,
   "«Sursa de apa o constituie subteranul de adancime, acviferul captat fiind "
   "„Stratele de Fratesti” … Captarea apei se asigura prin intermediul a doua "
   "foraje de adancime» of 65 m (two boreholes).")

tr("154344", 41,
   "«Sursa: subteran, 5 puturi forate de medie adancime, paraul Siu, mal stang» "
   "(five boreholes of 70 and 110 m).")

tr("154415", 42,
   "«Sursa de alimentare cu apa o constituie subteranul de medie adancime "
   "exploatat prin intermediul a doua foraje (F1 si F2)» at Socetu and «un foraj "
   "F3» at Bratcovu (three boreholes for the commune's villages).")

tr("154460", 43,
   "«Captarea apei se asigura printr-un sistem de captare prin dren … Un dren "
   "orizontal (Q=22 l/s, Ø=600 mm, L=26 m)» about 1.5 km from Lake Suhaia "
   "(groundwater collected by a horizontal drain).")

tr("154521", 44,
   "«Sursa de alimentare cu apa o constituie subteranul de adancime exploatat "
   "prin intermediul a doua foraje … (H=120m)» (two 120 m boreholes).")

tr("154585", 45,
   "«Sursa de alimentare cu apa o constituie acviferul de mare adancime din "
   "Pleistocenul inferior … Captarea apei se realizeaza prin intermediul a 2 "
   "foraje (H=150m)» (two 150 m boreholes).")

tr("154834", 46,
   "«Sursa de apa o constituie subteranul de mica adancime, acviferul captat "
   "fiind „Stratele de Fratesti” … Captarea apei se asigura prin intermediul a "
   "opt foraje de mica adancime» of 30–40 m (eight shallow boreholes).")

tr("154852", 48,
   "«Sursa de apa o constituie acviferul de adancime cantonat in Stratele de "
   "Fratesti … Captarea apei este asigurata prin intermediul a 3 foraje de "
   "adancime (P1, P2, P3)» (three boreholes).")

tr("154914", 49,
   "«Acviferul de medie adancime cantonat in stratele Fretesti prin captarea "
   "printr-un dren a grupului de izvoare „Fantane Mare”» (a drain capturing the "
   "Fântâna Mare springs; springs count as groundwater).")

tr("154978", 50,
   "«Sursa de alimentare cu apa o constituie acviferul de adancime medie. "
   "Captarea apei se face din 3 puturi (Q=2,5-3,0 l/s, H=150 m)» (three 150 m "
   "boreholes).")

tr("152038", 6,
   "«Acviferul cantonat in stratele de Fratesti … Captarea apei se asigura prin "
   "intermediul a trei foraje de medie adancime» of 70 m, two at Băbăița and one "
   "at Merișani (three boreholes).")


# ------------------------- Teleorman, documented negatives from the same plan
NEG = ("no source found", "no centralised public water system documented: ")
for lau, text in (
    ("152662", "«Comuna Crangu nu a pus la dispozitie Consultantului date despre "
               "situatia existenta»; the county council told the consultants that a "
               "system had been built but was not working (2010)."),
    ("153589", "«Comuna Pietrosani a cooperat cu Consultantul dar nu au putut sa "
               "puna la dispozitie date» (2010)."),
    ("153696", "«Proiectul de alimentare cu apa potabila pentru comuna Poeni este "
               "in faza de aprobare» (2010) — no system and no source yet."),
):
    add(lau, "", "", text, TRMP, TRMP_URL, "2010",
        "Documented negative: the county master plan has no source for this "
        "commune (no data supplied / system only proposed).",
        status="no source found")


# --------------------------------- Prahova: DSP 2019 supply-zone table
PHZ = ("Direcția de Sănătate Publică Prahova, «Raport județean privind calitatea "
       "apei potabile 2019», tabelul 1 «Zonele de aprovizionare cu apă potabilă "
       "(ZAA)» (population and «tip sursă» of every supply zone)")
PHZ_URL = "https://www.dspph.ro/wp-content/uploads/2015/12/RAPORT-JUDETEAN-APA-2019.pdf"

PHZ_NOTE = ("region-wide: DSP Prahova 2019 ZAA table (table 1: population and "
            "«tip sursă» of each supply zone, legend «p=profunzime; s=suprafata; "
            "m=mixta»); zone-level, majority of the zone population.")


def ph(lau, ev, note, cat, conf="medium"):
    add(lau, cat, conf, ev, PHZ, PHZ_URL, "2019", PHZ_NOTE + " " + note)


ph("131336",
   "The county report's zone table types all eight supply zones of the town: "
   "«Comarnic … VALCON … 1654 S 525», «Comarnic … 2 … 181 S 4», «POVH1 … 22 S 4» "
   "and «POVH2 … 106 S 15» on surface water, and «Secariei/ ZAA-SECARI … 4452 M "
   "299», «Comarnic 1 … 1063 M 35», «GHIOSE 1 … 1361 M 204» and «GHIOSE 2 … "
   "1682 M 167» as «m» (mixtă); 8,558 of the 10,521 residents in zones are on "
   "mixed zones, so no single kind is above 50%.",
   "8,558 of 10,521 residents in listed zones (89% of the town's 11,790) are on "
   "zones the report types mixed; the remaining 1,963 on surface zones. The "
   "report's own summary also lists Comarnic among the 15 units «au surse "
   "mixte».", "Mixed")

ph("130552",
   "The town's single supply zone is surface water: «Barcanesti/ ZAA-BAR … 4070 "
   "S 516» with «s=suprafata» in the legend, and the report's summary counts "
   "Bărcănești among the 22 units that «au surse de suprafata».",
   "Zone-level: the zone covers 4,070 of the town's 9,435 residents (43%).",
   "Surface water")

ph("131210",
   "The town's zones are typed «Silva/ ZAA-SILVA … 2192 P 378» and «DC … 2249 P "
   "420» (p = profunzime, 4,441 residents), «Zamora/ ZAA-ZAMORA … 982 M», "
   "«DIHAM … 1472 M», «VALEB 1 … 1228 M» and «PIATRA … 34 M» (mixed, 3,716) and "
   "two zones with no type letter («Clabucet … 614», «Valea Alba … 123»). "
   "Deep groundwater is 4,441 of 8,894 residents, i.e. half.",
   "Borderline: 4,441 of 8,894 residents (49.9%) on deep-groundwater zones and "
   "4,453 (50.1%) on mixed or untyped zones, so no kind is above 50%. The "
   "report's summary lists Bușteni among the 15 units «au surse mixte». A 2008 "
   "county plan still called the town's supply the Valea Azugii surface system, "
   "which the 2019 zone table no longer shows.", "Mixed")

ph("130678",
   "The commune's three zones are «Blejoi/ ZAA-BLE … 1758 P 440», «Calotesti/ "
   "ZAA-CALO … 1283 P 210» (deep groundwater, 3,041 residents), «Cartier Albert/ "
   "ZAA-ALB … 446 S 300» (surface) and «Tantareni, Ploiestiori … ZAA-PLOT … 3893 "
   "M 450» (mixed); the mixed zone holds 3,893 of the 7,380 residents in zones.",
   "Mixed: 53% of the zone population is on a zone the report itself types «m»; "
   "the 2019 table therefore gives the shares the earlier search lacked.",
   "Mixed")

ph("132404",
   "All three zones of the commune are surface water: «Brebu/ ZAA-BREBU 1 … 3182 "
   "S 380», «Brebu/ ZAA-BREBU 2 … 2889 S 287» and «Brebu/ ZAA-PODU … 208 S 50» "
   "(6,279 residents), and the report's summary counts Brebu among the 22 units "
   "that «au surse de suprafata».",
   "6,279 of 8,153 residents in zones (90% of the commune's 6,946).",
   "Surface water")

ph("130847",
   "Both zones of the commune are surface water: «Paulesti/ ZAA-PAU … 4018 S "
   "310.8» and «Gageni/ ZAA-GAG … 2800 S 207.2» (6,818 residents), and the "
   "report's summary counts Păulești among the 22 units that «au surse de "
   "suprafata».",
   "6,818 of 7,075 residents in zones (99% of the commune's 6,918).",
   "Surface water")

ph("133795",
   "Two of the commune's four zones are surface water and hold the majority: "
   "«Izvoarele-Schiulesti … ZAA-IZV-SCHI … 3800 S 188» and «Cernesti … CERN … 300 "
   "S 29», against «Homoraciu/ ZAA-HOM … 1915 P 455» (deep) and «Malul Vanat/ "
   "ZAA-MAVA … 820 M 191» (mixed) — 4,100 of 6,835 residents in zones on surface "
   "water; the summary counts Izvoarele among the 15 units «au surse mixte».",
   "Resolves the previous `needs check`: 60% of the zone population is on surface "
   "zones, so surface water is the majority kind.", "Surface water")

ph("132315",
   "The commune's two zones are «Banesti/ ZAA-BAN … 3219 S 633» (surface) and "
   "«Urleta/ ZAA-URL … 2425 P 169» (deep groundwater); surface water holds 3,219 "
   "of 5,644 residents in zones (57%).",
   "57% of the zone population is on the surface zone; the summary lists Bănești "
   "among the 15 units «au surse mixte», which is why the row rests on the "
   "shares, not on that label.", "Surface water")

ph("133964",
   "The commune's only listed zone is deep groundwater: «Lipanesti/ ZAA-LIP … "
   "3665 P 370» with «p=profunzime» in the legend, and the summary counts "
   "Lipănești among the units with «surse subterane de profunzime».",
   "3,665 of 5,248 residents (70%).", "Groundwater")

ph("133722",
   "All three of the commune's zones are deep groundwater: «Iordacheanu/ ZAA-IORD "
   "… 1500 P 110», «Valea Cucului … VCUC … 700 P 80» and «Varbila/ ZAA-VARB … 700 "
   "P 80» (2,900 residents), and the summary counts Iordăcheanu among the units "
   "with «surse subterane de profunzime».",
   "2,900 of 5,206 residents (56%).", "Groundwater")

ph("131274",
   "The commune's two zones are «Ragman/ ZAA-POCV … 3050 S 400» (surface) and "
   "«Bobolia/ ZAA-BOB … 900 P 37» (deep groundwater); surface water holds 3,050 of "
   "3,950 residents in zones (77%).",
   "The summary again lists Poiana Câmpina among the 15 units «au surse mixte»; "
   "the row follows the zone shares.", "Surface water")

ph("134014",
   "Both zones of the commune are surface water: «Coada Malului … COM … 3111 S "
   "266.6» and «Magurele/ ZAA-MAG … 1677 S 216», and the summary counts Măgurele "
   "among the 22 units that «au surse de suprafata».",
   "4,788 residents in zones against a 2021 population of 4,566 (the report's "
   "zone populations are older).", "Surface water")

ph("135896",
   "The only listed zone of the commune is «Tomsani/ ZAA-TOM … 465 P 41» (deep "
   "groundwater), and the report's summary counts Tomșani among the units with "
   "«surse subterane de profunzime».",
   "Only 465 of 4,261 residents are in the listed zone (11%); the row rests on "
   "the report's unit-level classification, not on the zone population.",
   "Groundwater")

ph("132164",
   "All three listed zones of the commune are deep groundwater: «Baba Ana/ "
   "ZAA-BABA … 1136 P 61», «Conduratu/ ZAA-COND … 974 P 46» and «Ciresanu/ "
   "ZAA-CIRE … 786 P 33» (2,896 residents), and the summary counts Baba Ana among "
   "the units with «surse subterane de profunzime».",
   "2,896 of 4,068 residents (71%).", "Groundwater")

ph("136198",
   "The commune's only listed zone is surface water: «Valcanesti/ ZAA-VALC … 3306 "
   "S 189», and the summary counts Vâlcănești among the 22 units that «au surse "
   "de suprafata».",
   "3,306 of 3,654 residents (90%).", "Surface water")

ph("135725",
   "The commune's zones are «Teisani/ ZAA-TEI … 2578 P 182» (deep groundwater) and "
   "«Teisani-Valea Stalpului … ZAA-VAST … 240 S 300» (surface); deep groundwater "
   "holds 2,578 of 2,818 residents in zones (91%).",
   "The summary counts Teișani among the units with «surse subterane de "
   "profunzime».", "Groundwater")

ph("134755",
   "The commune's zone is surface water: «Predeal Sarari … PREDS 1223 S», and the "
   "summary counts Predeal-Sărari among the 22 units that «au surse de "
   "suprafata».",
   "1,223 of 2,200 residents (56%).", "Surface water")

ph("133615",
   "The report's summary counts Gornet-Cricov among the units whose «surse "
   "subterane de profunzime» supply the population, and the zone table's typed "
   "zone is «Gornet-Cricov … GORN 330 P 24»; the commune's other five zones "
   "(Cosarele 350, Dobrota 162, Tărculesti 512, Priseaca 240, Valea Seacă 155) "
   "carry no type letter in the table.",
   "1,749 residents in zones against 2,118 inhabitants; only the 330 of the typed "
   "zone are explicit in the table, the rest rests on the report's unit-level "
   "statement.", "Groundwater")

ph("133688",
   "The commune's two zones are deep groundwater — «Gura-Vadului, Tohani … GVAD … "
   "1505 P» and «Blocuri Tohani … TOHA … 90 P» — and the summary counts Gura "
   "Vadului among the units with «surse subterane de profunzime».",
   "1,595 of 2,077 residents (77%).", "Groundwater")

ph("132011",
   "The commune's only listed zone is deep groundwater: «Apostolache/ ZAA-APOS … "
   "1597 P 86», and the summary counts Apostolache among the units with «surse "
   "subterane de profunzime».",
   "1,597 of 2,005 residents (80%).", "Groundwater")

ph("134336",
   "Both zones of the commune are deep groundwater: «Pacureti/ ZAA-PAC … 1020 P "
   "60» and «Matita/ ZAA-MAT … 510 P 40», and the summary counts Păcureți among "
   "the units with «surse subterane de profunzime».",
   "1,530 of 1,955 residents (78%).", "Groundwater")

ph("132645",
   "The commune's only listed zone is deep groundwater: «Chiojdeanca/ ZAA-CHIO … "
   "1202 P 84.4», and the summary counts Chiojdeanca among the units with «surse "
   "subterane de profunzime».",
   "1,202 of 1,522 residents (79%).", "Groundwater")

ph("135226",
   "The commune's only zone is surface water: «Secaria/ ZAA-SEC … 1200 S 200», and "
   "the summary counts Secăria among the units with «surse subterane de "
   "profunzime» — the two statements of the same report contradict each other.",
   "Resolves the previous `needs check` in favour of the zone table (1,200 of "
   "1,174 residents, i.e. the whole commune is on the surface zone); the "
   "contradiction with the summary list is recorded here.", "Surface water")

ph("135654",
   "The commune's only listed zone is deep groundwater: «Talea/ ZAA-TAL … 1110 P "
   "133», and the summary counts Talea among the units with «surse subterane de "
   "profunzime».",
   "1,110 residents in zones against 975 inhabitants (2019 zone figures are "
   "older).", "Groundwater")

ph("135681",
   "Both listed zones of the commune are deep groundwater: «Tataru, Podgoria, "
   "Silistea … 969 P 810» and «Tataru/ZAA-TATA … 680 P 19.5», and the summary "
   "counts Tătaru among the units with «surse subterane de profunzime».",
   "Zone populations overlap (1,649 in zones against 803 inhabitants); both "
   "listed zones are deep groundwater.", "Groundwater")

ph("133866",
   "The commune's only zone is deep groundwater: «Jugureni/ ZAA-JUGU … 380 P 21», "
   "and the summary counts Jugureni among the units with «surse subterane de "
   "profunzime».",
   "380 of 468 residents (81%).", "Groundwater")

# Prahova: documented negatives from the same report
PHZ_NEG = ("report: the town/commune has no centralised supply in the county "
           "health report, only local sources. ")
for lau, name in (("136134", "Vărbilău"), ("135020", "Râfov"), ("133919", "Lapoș"),
                  ("135128", "Salcia"), ("134853", "Provița de Jos"),
                  ("134899", "Provița de Sus")):
    add(lau, "", "", f"{name} is one of the 12 units the report says are supplied "
        "exclusively from local sources: «Unitatile administrativ teritoriale "
        "aprovizionate exclusiv din surse locale (12) sunt urmatoarele: Colceag, "
        "Lapos, Posesti, Provita de Jos, Provita de Sus, Rafov, Salcia, Sangeru, "
        "Soimari, Starchiojd, Varbilau, Batrani» (no centralised system, therefore "
        "no supply source).",
        PHZ, PHZ_URL, "2019",
        "Documented negative: the 2019 county report lists the unit among those "
        "with no centralised water supply (local wells and springs only). Systems "
        "may have been built since 2019.",
        status="no source found")

# Prahova: two communes the same report cannot settle
add("131899", "", "", "The commune's only listed zone is «Adunati/ ZAA-ADU … 550 P "
    "55» (deep groundwater), but the same report's summary counts Adunați among "
    "the 22 units that «au surse de suprafata».", PHZ, PHZ_URL, "2019",
    "needs check: the zone table says deep groundwater and the summary list says "
    "surface water — the report contradicts itself, and the zone covers only 550 "
    "of 1,969 residents.",
    status="needs check")

add("135547", "", "", "The report's summary counts Șotrile among the 15 units «au "
    "surse mixte»; the zone table has «Sotriile/ ZAA-SOT … 150 S 15» (surface) and "
    "«Sotriile … Lunca Mare ZAA-LUNCA … 197 S 20», i.e. only 347 of 3,326 "
    "residents in listed zones.", PHZ, PHZ_URL, "2019",
    "needs check: the unit is labelled mixed, the two listed zones are surface and "
    "they cover 10% of the commune, so no share can be computed.",
    status="needs check")

# Prahova: keep Măneciu `needs check` but record the 2019 shares
add("134096", "", "", "The 2019 zone table gives «Maneciu/ ZAA-MAU … 9800 S 1100» "
    "(surface) for 9,800 residents and «Cheia/ ZAA-CHS … 820 P 200» plus «Complex "
    "Muntele Rosu … ZAA-CMR … 50 P 13» for 870, while the 2025 county report calls "
    "the Măneciu stations «mixtă (stația Măneciu amestec cu izvor captat)».",
    PHZ, PHZ_URL, "2019",
    "needs check: the 2019 table puts 92% of the zone population on the Măneciu "
    "lake zone (surface), but the 2025 county report describes those stations as "
    "mixing lake water with a captured spring, so the kind is not settled.",
    status="needs check")


# ------------------------------------ Călărași: ECOAQUA feasibility study
ECO = ("Primăria Oltenița, «Studiu de fezabilitate pentru Proiectul regional de "
       "dezvoltare a infrastructurii de apă și apă uzată pentru aria de operare a "
       "Operatorului Regional» (2022), cap. 4.2")
ECO_URL = ("https://primariaoltenita.ro/storage/2022/03/4Proiect-de-hotarare-"
           "privind-aprobarea-Studiului-de-Fezabilitate-pentru-Proiectul-regional-"
           "de-dezvoltare-a-infrastructurii-de-apa-si-apa-uzata-pentru-aria-de-"
           "operare-a-Operatorului-Reg.pdf")

add("105829", "Groundwater", "medium",
    "«Infiintare sistem de alimentare si canalizare in comuna Vasilati, judetul "
    "Calarasi … Investitii: captare 3 foraje (Q1foraj=3,3 l/s, H=63 mCA)» — the "
    "commune's new system is fed from three boreholes; the study adds that «La "
    "momentul redactării acestui document niciuna dintre localitățile componente "
    "ale comunei Vasilați nu dispunea de un sistem de distribuție a apei».",
    ECO, ECO_URL, "2022",
    "System-level: the AFIR-funded project's boreholes are the only source named "
    "for the commune; the study describes the system as about to become "
    "operational, so the row rests on the project design, not on an operating "
    "statement.")

add("104635", "Groundwater", "medium",
    "«Reabilitarea şi extinderea reţelei de alimentare cu apă în comuna "
    "Plătărești … Investitii: captare 2 foraje (Q1foraj=2,78 l/s, Hp=62.5 mCA) … "
    "Reabilitarea si extinderea sistemului este operationala» — two boreholes "
    "supply the commune's four villages.",
    ECO, ECO_URL, "2022",
    "System-level: the PNDL project (executed 2013–2014) that the study describes "
    "as operational.")


def main():
    with CSV.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
        fields = list(rows[0].keys())
    seen = set()
    touched = 0
    for r in rows:
        new = ROWS.get(r["lau_id"])
        if not new:
            continue
        seen.add(r["lau_id"])
        if r["status"] == "found":
            print("SKIP (already found):", r["lau_id"], r["municipality"])
            continue
        r["found_category"] = new["category"]
        r["confidence"] = new["confidence"]
        r["evidence"] = new["evidence"]
        r["source_name"] = new["source_name"]
        r["source_url"] = new["source_url"]
        r["year"] = new["year"]
        r["status"] = new["status"]
        r["notes"] = new["notes"]
        r["water_body"] = new["water_body"]
        r["water_body_lat"] = new["water_body_lat"]
        r["water_body_lon"] = new["water_body_lon"]
        touched += 1
    missing = set(ROWS) - seen
    if missing:
        raise SystemExit(f"LAU ids not in CSV: {sorted(missing)}")
    with CSV.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print(f"rows updated: {touched}; rows offered: {len(ROWS)}")


if __name__ == "__main__":
    main()
