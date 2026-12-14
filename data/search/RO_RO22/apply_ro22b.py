#!/usr/bin/env python3
"""Fill the RO22 follow-up pass (Constanța, Galați, Tulcea).

    python data/search/RO_RO22/apply_ro22b.py

Reads data/search/RO_RO22.csv, fills the rows listed in ROWS below and rewrites the
file.  Rows that already have status "found" are never touched (they are skipped and
counted), so an earlier pass cannot be overwritten or downgraded.

Every entry comes from a page that was opened in this session:

  CT  DSP Constanța, "Raport județean calitatea apei potabile 2025" (40 pp., text)
      https://dspct.ro/storage/uploads/articles/69faffed6e4ed.pdf
      - the 24 large zones with "Localități și comune din cadrul ZAP" and "Sursa";
      - 75 small zones with "Sursa de apă: adâncime …" in the non-compliance list;
      - an annex that ties each village ("SAT") to its commune ("COMUNA").
  CT  RAJA S.A. "Activități" (operator page: 129 deep sources/501 wells, 4 surface
      sources; "93% din apa furnizată beneficiarilor este extrasă din subteran")
      https://rajac.ro/activitati/
  CT  DJM Constanța, Raport privind starea mediului 2024, cap. II.1–II.2
      https://djmct.anmap.gov.ro/wp-content/uploads/sites/27/2025/08/2024-Capitolul-II.1-si-II.2-Apa.pdf
  GL  DSP Galați, "Raport județean calitate apă potabilă 2025"
      https://dsp-galati.ro/wp-content/uploads/2026/01/Raport-judetean-calitate-apa-potabila-Galati-2025-1.pdf
  GL  APA CANAL S.A. Galați, "Rețeaua de apă" (UAT Galați)
      https://www.apa-canal.ro/uat-galati/reteaua-de-apa
  GL  Primăria Galați, PUG, Memoriu general, rev. 05 / dec. 2025
      https://djmgl.anmap.gov.ro/wp-content/uploads/sites/35/2026/01/251207_Memoriu-PUG-Galati_AN-_REV05-semnat.pdf
  TL  DSP Tulcea, "Raport județean calitatea apei potabile 2025"
      https://dspjtulcea.ro/wp-content/uploads/2026/02/RAPORT-JUDETEAN-APA-POTABILA-2025_compressed.pdf
  TL  DSP Tulcea, "Raport județean calitatea apei potabile 2024"
      https://dspjtulcea.ro/wp-content/uploads/2025/03/RAPORT-JUDETEAN-CALITATEA-APEI-POTABILE-2024-24.03.2025.pdf

The village -> commune key used for the Tulcea and Constanța village-level zones is the
county locality list (ro.wikipedia, "Listă de localități din județul …"); it is only an
administrative key, every water statement is quoted from the DSP report itself.
"""
import csv
from pathlib import Path

CSV = Path(__file__).resolve().parents[1] / "RO_RO22.csv"

CT = ("Direcția de Sănătate Publică Constanța, Raport județean calitatea apei potabile 2025",
      "https://dspct.ro/storage/uploads/articles/69faffed6e4ed.pdf", "2025")
CTJ = ("Direcția de Sănătate Publică Constanța, Raport județean calitatea apei potabile 2024",
       "https://dspct.ro/storage/uploads/articles/67f4e1c8ae0f3.doc", "2024")
RAJA = ("RAJA S.A. Constanța, \"Activități\" (operator page)",
        "https://rajac.ro/activitati/", "undated")
DJM = ("Agenția pentru Protecția Mediului Constanța (DJM), Raport privind starea mediului 2024, cap. II.1–II.2",
       "https://djmct.anmap.gov.ro/wp-content/uploads/sites/27/2025/08/2024-Capitolul-II.1-si-II.2-Apa.pdf", "2024")
GL = ("Direcția de Sănătate Publică Galați, Raport județean calitate apă potabilă 2025",
      "https://dsp-galati.ro/wp-content/uploads/2026/01/Raport-judetean-calitate-apa-potabila-Galati-2025-1.pdf",
      "2025")
ACGL = ("APA CANAL S.A. Galați, \"Rețeaua de apă\" (UAT Galați)",
        "https://www.apa-canal.ro/uat-galati/reteaua-de-apa", "undated")
PUG = ("Primăria Municipiului Galați, PUG – Memoriu general, rev. 05 (decembrie 2025)",
       "https://djmgl.anmap.gov.ro/wp-content/uploads/sites/35/2026/01/251207_Memoriu-PUG-Galati_AN-_REV05-semnat.pdf",
       "2025")
TL5 = ("Direcția de Sănătate Publică Tulcea, Raport județean calitatea apei potabile 2025",
       "https://dspjtulcea.ro/wp-content/uploads/2026/02/RAPORT-JUDETEAN-APA-POTABILA-2025_compressed.pdf",
       "2025")
TL4 = ("Direcția de Sănătate Publică Tulcea, Raport județean calitatea apei potabile 2024",
       "https://dspjtulcea.ro/wp-content/uploads/2025/03/RAPORT-JUDETEAN-CALITATEA-APEI-POTABILE-2024-24.03.2025.pdf",
       "2024")

ROWS = {}


def row(lau, cat, conf, ev, src, notes, wb=""):
    ROWS[lau] = dict(cat=cat, conf=conf, ev=ev, src=src, notes=notes, wb=wb)


def ct_zap(lau, zname, srcfield, conf="medium", note=""):
    ev = ('The county drinking-water report gives the source of the "%s" supply zone as '
          '"Sursa de apă: %s" (deep groundwater).' % (zname, srcfield))
    n = "region-wide: DSP Constanța ZAP register 2025"
    if note:
        n += "; " + note
    row(lau, "Groundwater", conf, ev, CT, n)


def ct_multi(lau, zaps, note=""):
    """Several zones of the same commune, all deep groundwater."""
    ev = ('The county drinking-water report gives the source of the supply zones %s as '
          '"Sursa de apă: adâncime …" (deep groundwater from boreholes or drains).'
          % ", ".join('"%s"' % z for z in zaps))
    n = "region-wide: DSP Constanța ZAP register 2025; %d documented zone(s)" % len(zaps)
    if note:
        n += "; " + note
    row(lau, "Groundwater", "medium", ev, CT, n)


# ----------------------------------------------------------------- Constanța (70)
row("60419", "Mixed", "medium",
    'The county report\'s large-zone table gives the source of each Constanța city zone: zones 1 and 2 are '
    '"Sursa Galeșu - apă suprafață + Sursa Cișmea I - apă subteran" (surface water from the Galeșu canal plus '
    'Cișmea I boreholes), while zones 3, 4 and 5 are borehole-only ("Sursa Cișmea II + Sursa Caragea Dermen - apă '
    'subteran", "Sursa Constanța Nord + puț P0 - apă subteran", "Sursa Cișmea I (A,B,C) - apă subteran"), so no kind '
    'reaches half of the city.', CT,
    "region-wide: DSP Constanța ZAP register 2025; 5 city zones – 2 mixed (Galeșu surface + Cișmea I) and 3 "
    "borehole-only; the report gives no percentage split between the two kinds", "Canalul Galeșu")
row("60482", "Groundwater", "medium",
    'The large-zone table gives both Mangalia zones as borehole-fed: "ZAA NR.1 - MANGALIA 1 … Sursele Vârtop și '
    'Albești - apă subteran" and "ZAA NR.2 - TATLAGEAC (MANGALIA NORD, 23 AUGUST, OLIMP, NEPTUN, JUPITER, VENUS, '
    'SATURN, CAP AURORA) … Sursele Tatlageac, Dulcești, Pecineaga - apă subteran".', CT,
    "region-wide: DSP Constanța ZAP register 2025; both Mangalia zones are borehole-fed")
row("60507", "Mixed", "medium",
    'The large-zone table gives "NĂVODARI I" (Năvodari zona 1, Lumina, Ovidiu zona 2) the source "Sursa Galeșu - apă '
    'suprafață + Sursa Cișmea I - apă subteran", i.e. surface water from the Galeșu canal blended with Cișmea I '
    'boreholes.', CT,
    "region-wide: DSP Constanța ZAP register 2025; the town\'s other two zones (Năvodari II, III) are listed "
    "without a source; no percentage split is given", "Canalul Galeșu")
row("60847", "Groundwater", "medium",
    'The large-zone table gives all three Medgidia zones borehole sources: "Sursa Medgidia - puțurile P10, P11, P13, '
    'P14 - apă subteran", "Sursa Medgidia - puțurile P1, P3, P1 Gara - apă subteran" and "Sursa Medgidia - puțurile '
    'P4, P5 - apă subteran".', CT, "region-wide: DSP Constanța ZAP register 2025; 3 zones, all deep groundwater")
row("60776", "Mixed", "medium",
    'Two zones serve the town from different kinds: "ZAA NR.3 CERNAVODĂ … Sursa Medgidia Nord - apă subteran" and '
    'the small zone "CERNAVODĂ I", whose source the report gives as "suprafață, Sursa Dunărea, stație tratare și '
    'înmagazinare Dealu Viforu Cernavodă".', CT,
    "region-wide: DSP Constanța ZAP register 2025; one surface zone (Danube/Dealu Vifor) and one groundwater zone "
    "(Medgidia Nord); no volumes per zone in the report", "Dunărea")
row("63125", "Groundwater", "medium",
    'The large-zone table gives "ZONA 1 - VALU LUI TRAIAN 1" the source "Sursa Valu lui Traian - apă subteran".',
    CT, "region-wide: DSP Constanța ZAP register 2025; single documented zone, deep groundwater")
row("60687", "", "low", "", CT,
    "needs check: the town has two zones – \"OVIDIU I\" (Ovidiu zona 1, Palazu) on \"Sursa Caragea Dermen - apă "
    "subteran\" and \"Ovidiu zona 2\", which the report feeds from the mixed Năvodari I zone (\"Sursa Galeșu - apă "
    "suprafață + Sursa Cișmea I - apă subteran\"); the report gives no volume split, so no kind can be shown above "
    "half")
row("61620", "Mixed", "medium",
    'The report gives the zone "CUMPĂNA/LAZU/AGIGEA" the source "amestec, sursa Galeșu (suprafață) + Sursa Cișmea I '
    '(adâncime), înmagazinare intermediară Complex Constanța Sud" – a blend of surface and deep water.', CT,
    "region-wide: DSP Constanța ZAP register 2025; the report itself calls the zone \"amestec\"", "Canalul Galeșu")
row("63152", "Mixed", "medium",
    'Lumina is part of the "NĂVODARI I" zone, whose source the report gives as "Sursa Galeșu - apă suprafață + Sursa '
    'Cișmea I - apă subteran" (surface water from the Galeșu canal plus Cișmea I boreholes).', CT,
    "region-wide: DSP Constanța ZAP register 2025; utility-level for the village itself, which the table lists "
    "inside the Năvodari I zone; no percentage split", "Canalul Galeșu")
row("62360", "Groundwater", "medium",
    'The large-zone table gives the "MURFATLAR" zone – "MURFATLAR, POARTA ALBĂ, GALEȘU" – the source "Sursa '
    'Murfatlar - apă subteran".', CT, "region-wide: DSP Constanța ZAP register 2025; zone covers Murfatlar, Poarta Albă and Galeșu")
row("60455", "", "low", "", CT,
    "needs check: Eforie Nord is in the mixed zone \"Sursa Galeșu - apă suprafață + Sursa Cișmea I - apă subteran\" "
    "while Eforie Sud takes \"Sursa Biruința I - apă subteran\"; both towns form this LAU and the report gives no "
    "volumes per town, so no single kind can be shown above half")
row("60801", "Groundwater", "medium",
    'The report gives the zone "HÂRȘOVA/CIOBANU" the source "adâncime - sursa și înmagazinare rezervor Hârșova" '
    '(deep groundwater).', CT, "region-wide: DSP Constanța ZAP register 2025; zone covers Hârșova and Ciobanu")
row("62191", "Groundwater", "medium",
    'The large-zone table gives "MIHAIL KOGĂLNICEANU 1" the source "Sursa Caragea Dermen - apă subteran"; the small '
    'zones "PALAZU MIC" and "PIATRA" are given "adâncime - sursa și înmagazinare rezervor …".', CT,
    "region-wide: DSP Constanța ZAP register 2025; 3 documented zones, all deep groundwater")
row("61318", "Groundwater", "medium",
    'The large-zone table gives the "COBADIN" zone (Cobadin, Viișoara) the source "Sursele Ciobanița, Viișoara - apă '
    'subteran".', CT, "region-wide: DSP Constanța ZAP register 2025; zone covers Cobadin and Viișoara")
row("60570", "Mixed", "medium",
    'Agigea is part of the zone "CUMPĂNA/LAZU/AGIGEA", whose source the report gives as "amestec, sursa Galeșu '
    '(suprafață) + Sursa Cișmea I (adâncime)".', CT,
    "region-wide: DSP Constanța ZAP register 2025; village inside a mixed zone, report calls it \"amestec\"", "Canalul Galeșu")
row("60534", "Mixed", "medium",
    'The large-zone table gives "TECHIRGHIOL" (Techirghiol) the source "Sursa Galeșu - apă suprafață + Sursa Cișmea '
    'I - apă subteran".', CT, "region-wide: DSP Constanța ZAP register 2025; single zone, surface + deep blend; no "
    "percentage split", "Canalul Galeșu")
row("60721", "Groundwater", "medium",
    'Tuzla is part of the zone "EFORIE SUD" (Eforie Sud, Tuzla), whose source the report gives as "Sursa Biruința I - '
    'apă subteran".', CT, "region-wide: DSP Constanța ZAP register 2025; village inside a borehole-fed zone")
row("60632", "Groundwater", "medium",
    'The report gives the zone "LIMANU (LIMANU, 2 MAI, VAMA VECHE)" the source "adâncime - sursele Vârtop și '
    'Albești, înmagazinare rezervor Limanu" (deep groundwater).', CT,
    "region-wide: DSP Constanța ZAP register 2025; zone covers Limanu, 2 Mai and Vama Veche")
row("61513", "Mixed", "low",
    'The 2020 county report lists "Lumina, Năvodari zona 1, Ovidiu zona II, Corbu de Jos" among the localities fed '
    'with "Sursa Galeșu, CIȘMEA I ȘI II" (surface + deep blend), while the 2025 report gives the village zone "CORBU '
    'DE SUS" as "adâncime - sursa și înmagazinare rezervor Corbu de Sus"; the commune therefore draws on both.',
    CT, "the two villages are documented by different reports: mixed (2020, Corbu de Jos) and deep groundwater "
    "(2025, Corbu de Sus); no shares, so the majority kind is not established – the 2020 statement is at "
    "https://vechi.dspct.ro/wp-content/uploads/2021/08/RAPORT-JUDETEAN-APA-POTABILA-2020.pdf", "Canalul Galeșu")
row("63072", "Groundwater", "medium",
    'The report gives the zone "TOPRAISAR/BIRUINȚA" the source "adâncime - sursa și înmagazinare rezervor Biruința"; '
    'the same commune\'s zones "MOVILIȚA" and "POTÂRNICHEA" are likewise given "adâncime".', CT,
    "region-wide: DSP Constanța ZAP register 2025; 3 documented zones in the commune, all deep groundwater")
row("62761", "Groundwater", "medium",
    'Poarta Albă is listed inside the "MURFATLAR" zone ("MURFATLAR, POARTA ALBĂ, GALEȘU"), whose source the report '
    'gives as "Sursa Murfatlar - apă subteran".', CT,
    "region-wide: DSP Constanța ZAP register 2025; village inside the Murfatlar zone")
row("60598", "Groundwater", "medium",
    'The large-zone table puts "23 AUGUST" inside "ZAA NR.2 - TATLAGEAC", whose source is "Sursele Tatlageac, '
    'Dulcești, Pecineaga - apă subteran"; the commune\'s own village zone "DULCEȘTI" is also given as deep '
    'groundwater.', CT, "region-wide: DSP Constanța ZAP register 2025; large zone + the Dulcești village zone")
ct_zap("61069", "BĂNEASA", "adâncime - sursa și înmagazinare rezervor Băneasa",
       note="the zone also covers Agromec and Negureni")
row("62397", "Groundwater", "medium",
    'The report gives the zone "NEGRU VODĂ" the source "adâncime - sursa Cotu Văii și înmagazinare Complex Negru '
    'Vodă"; the commune\'s village zone "VÂLCELE" is also given "adâncime".', CT,
    "region-wide: DSP Constanța ZAP register 2025; 2 documented zones in the commune")
ct_zap("62440", "IAS BĂLCESCU", "adâncime - sursa și înmagazinare rezervor IAS Bălcescu",
       note="the commune's main zone 'NICOLAE BĂLCESCU' is given 'Sursa de apă: profunzime' in the 2024 county "
            "report (https://dspct.ro/storage/uploads/articles/67f4e1c8ae0f3.doc)")
row("62280", "Groundwater", "medium",
    'The report gives the commune\'s village zones as deep groundwater: "ȚIBRINU" – "adâncime - sursa și '
    'înmagazinare rezervor Țibrinu" – and "DOROBANȚU" – "adâncime - sursa și înmagazinare rezervor Dorobanțu".',
    CT, "region-wide: DSP Constanța ZAP register 2025; 2 documented village zones, both deep groundwater")
row("61372", "Groundwater", "medium",
    'The report gives the zone "COGEALAC" the source "adâncime - sursa și înmagazinare rezervor Cogealac" and the '
    'commune\'s "TARIVERDE" zone "adâncime - sursa și înmagazinare rezervor Tariverde".', CT,
    "region-wide: DSP Constanța ZAP register 2025; 2 documented zones, both deep groundwater")
row("62538", "Groundwater", "medium",
    'Every Ostrov zone in the report is deep groundwater: "ALMALĂU", "BUGEAC", "ESECHIOI" and "GÎRLIŢA" are each '
    'given "adâncime - sursa și înmagazinare rezervor …".', CT,
    "region-wide: DSP Constanța ZAP register 2025; 4 documented village zones, all deep groundwater")
row("60945", "Groundwater", "medium",
    'The report gives the commune\'s zones as deep groundwater: "ALBEȘTI" ("adâncime - sursa Vârtop și înmagazinare '
    'rezervor Albești"), "COROANA", "COTU VĂII" and "VÎRTOP" ("adâncime - sursa și înmagazinare rezervor …").', CT,
    "region-wide: DSP Constanța ZAP register 2025; 4 documented zones, all deep groundwater")
ct_zap("61737", "ȘIPOTE", "adâncime - sursa și înmagazinare rezervor Șipote",
       note="village zone of Dobromir commune in the report's annex")
ct_zap("62798", "RASOVA", "adâncime - sursa și înmagazinare rezervor Rasova",
       note="the commune's second zone (Cochirleni) is listed without a source")
ct_zap("62253", "MIHAI VITEAZU", "adâncime - sursa și înmagazinare rezervor Mihai Viteazu")
ct_multi("61256", ["HÂRȘOVA/CIOBANU"],
         note="Ciobanu is listed inside the Hârșova zone in the report's annex")
row("62707", "Groundwater", "medium",
    'The report gives the commune\'s zones "IVRINEZU MARE/IVRINEZU MIC" and "IZVORU MARE" as "adâncime - sursa și '
    'înmagazinare rezervor …" (deep groundwater).', CT,
    "region-wide: DSP Constanța ZAP register 2025; 2 documented zones in Peștera commune, both deep groundwater")
ct_zap("62672", "PECINEAGA/MOȘNENI/VÂNĂTORI", "adâncime - sursa și înmagazinare rezervor Pecineaga",
       note="zone covers Pecineaga, Moșneni and Vânători")
row("63286", "Groundwater", "medium",
    'The large-zone table gives "COSTINEŞTI" (Costinești, Schitu) the source "Sursa Costinești - apă subteran".',
    CT, "region-wide: DSP Constanța ZAP register 2025; zone covers Costinești and Schitu")
row("61559", "Groundwater", "medium",
    'The report gives the commune\'s zones "CRUCEA", "GĂLBIORI" and "CRIȘAN/ȘIRIU" the source "adâncime - sursa și '
    'înmagazinare rezervor …".', CT,
    "region-wide: DSP Constanța ZAP register 2025; 3 documented village zones, all deep groundwater")
ct_zap("62057", "CARVĂN", "adâncime - sursa și înmagazinare rezervor Carvăn",
       note="village zone of Lipnița commune; the other three zones (Lipnița, Canlia, Coslugea, Sibioara) are "
            "listed without a source")
ct_zap("63198", "AMZACEA", "adâncime - sursa și înmagazinare rezervor Amzacea",
       note="the commune's Casicea zone is listed without a source")
ct_zap("61826", "GHINDĂREȘTI", "adâncime - sursa și înmagazinare rezervor Ghindărești")
row("62486", "Groundwater", "medium",
    'The report gives the commune\'s zones as deep groundwater: "OLTINA" ("adâncime - sursa și înmagazinare rezervor '
    'Oltina"), "RĂZOARELE" and "SATU NOU".', CT,
    "region-wide: DSP Constanța ZAP register 2025; 3 documented zones, all deep groundwater")
ct_zap("62020", "NUNTAȘI", "adâncime - sursa și înmagazinare rezervor Nuntași",
       note="village zone of Istria commune")
ct_zap("62137", "MERENI", "adâncime - sursa și înmagazinare rezervor Mereni",
       note="the commune's Ciobănița and Miriștea zones are listed without a source")
ct_zap("61675", "PETROȘANI", "adâncime - sursa și înmagazinare rezervor Petroșani",
       note="village zone of Deleni commune; Deleni and Pietreni are listed without a source")
ct_zap("62878", "SĂCELE/TRAIANU", "adâncime - sursa și înmagazinare rezervor Săcele/Traianu")
ct_zap("60883", "ABRUD", "adâncime - sursa și înmagazinare rezervor Abrud",
       note="village zone of Adamclisi commune; Urluia and Zorile are listed without a source")
row("62903", "Groundwater", "medium",
    'The report gives both Seimeni zones as deep groundwater: "DUNĂREA" and "SEIMENII MICI" – "Sursa de apă: '
    'adâncime - sursa și înmagazinare rezervor …".', CT,
    "region-wide: DSP Constanța ZAP register 2025; 2 documented village zones, both deep groundwater")
row("61452", "Groundwater", "medium",
    'The report gives the commune\'s zones as deep groundwater: "COMANA" and "PELINU" ("adâncime - sursa și '
    'înmagazinare rezervor …").', CT,
    "region-wide: DSP Constanța ZAP register 2025; 2 documented zones, both deep groundwater")
ct_zap("61951", "BREBENI", "adâncime - sursa și înmagazinare rezervor Brebeni",
       note="village zone of Ion Corvin commune; Crângu, Rariștea and Viile are listed without a source")
row("62609", "Groundwater", "medium",
    'The report gives the commune\'s zones "PANTELIMONU DE SUS" and "PANTELIMONU DE JOS" the source "adâncime - '
    'sursa și înmagazinare rezervor …".', CT,
    "region-wide: DSP Constanța ZAP register 2025; 2 documented village zones, both deep groundwater")
ct_zap("63189", "TORTOMAN", "adâncime - sursa și înmagazinare rezervor Tortoman")
row("63045", "Groundwater", "medium",
    'The report gives the town zone "TOPALU" and the commune\'s "CAPIDAVA" zone as deep groundwater ("adâncime - '
    'sursa și înmagazinare rezervor …").', CT,
    "region-wide: DSP Constanța ZAP register 2025; 2 documented zones, both deep groundwater")
ct_zap("63334", "FÂNTÂNELE", "adâncime - sursa și înmagazinare Fântânele")
row("62985", "Groundwater", "medium",
    'The report gives the zone "TÂRGUȘOR" the source "adâncime - sursa și înmagazinare rezervor Târgușor" and the '
    'commune\'s "MIREASA" zone "adâncime".', CT,
    "region-wide: DSP Constanța ZAP register 2025; 2 documented zones, both deep groundwater")
ct_zap("61808", "GÂRLICIU", "adâncime - sursa și înmagazinare Gârliciu")
row("62949", "Groundwater", "medium",
    'The report gives the commune\'s zones as deep groundwater: "SILIȘTEA" ("adâncime - sursa și înmagazinare '
    'rezervor Siliștea") and "ȚEPEȘ VODĂ" ("adâncime - sursa și înmagazinare rezervor Țepeș Vodă").', CT,
    "region-wide: DSP Constanța ZAP register 2025; 2 documented zones, both deep groundwater")
ct_zap("63278", "TICHILEȘTI", "adâncime - sursa și înmagazinare rezervor Tichilești",
       note="village zone of Horia commune; Cloșca and Florești are listed without a source")
row("63326", "Groundwater", "medium",
    'The report gives the commune\'s zones "GRĂDINA" and "CHEIA" the source "adâncime - sursa și înmagazinare '
    'rezervor …".', CT, "region-wide: DSP Constanța ZAP register 2025; 2 documented zones, both deep groundwater")

# Constanța communes with no zone-level source statement: the operator's own inventory
# (365 boreholes + 2 surface sources for the whole county; 129 deep sources, 93% of the
# water supplied is extracted from underground) and the DSP list of the surface/mixed
# zones is all the evidence there is.
UTIL_CT = (
    'RAJA S.A., which serves this commune, states that "93% din apa furnizată beneficiarilor este extrasă din '
    'subteran" (93% of the water it supplies is extracted from underground) and that its system has "129 surse de '
    'adâncime cu un număr de 501 puţuri" and only four surface sources; the county environment report lists the same '
    'two surface sources for Constanța county (Galeșu and Dealu Vifor), and the county drinking-water report assigns '
    'them to specific zones, not to this commune.')
for lau, com in [("61121", "Castelu"), ("63300", "Cuza Vodă"), ("61210", "Chirnogeni"), ("61283", "Ciocârlia"),
                 ("61871", "Independența"), ("61005", "Aliman"), ("63318", "Saligny"), ("61167", "Cerchezu"),
                 ("63161", "Dumbrăveni")]:
    row(lau, "Groundwater", "low", UTIL_CT, RAJA,
        "utility-level: no zone-level source statement for this commune in the DSP Constanța reports; the operator's "
        "county-wide share and the small number of surface sources are the only evidence, so the category is not "
        "confirmed zone by zone")
    ROWS[lau]["src2"] = DJM

for lau, note in [("63294", "Bărăganu (own public service of the commune, \"PRIMĂRIA BĂRĂGANU\")"),
                  ("62823", "Saraiu (own public service, \"SERVICIUL PUBLIC APĂ SARAIU\")"),
                  ("63170", "Vulturu (own operator, \"SPAAC VULTURU\")")]:
    row(lau, "", "low", "", CT,
        "no source found: the commune has its own water service and neither the county drinking-water report (which "
        "lists the zone without a source) nor the county environment report states where its water comes from; "
        "checked " + note)

# -------------------------------------------------------------------- Galați (65)
row("75098", "Surface water", "medium",
    'The city\'s PUG states "Principala sursă de apa pentru municipiul Galaţi este fluviul Dunărea, furnizând '
    'aproximativ 73% din necesarul de apă" and that "necesarul de apă al municipiului este asigurat în procent de 70% '
    'din sursă de apă de suprafață și 30% din sursă de apă subterană"; the operator confirms the town "este alimentat '
    'din două surse de apă: sursa de suprafață şi sursa subterană".', PUG,
    "share above half (≈73% surface, 70/30 in the PUG's own table); the county health report classes the four large "
    "zones as \"Amestec (apă de suprafață - Dunăre + apă de profunzime - Vadu Roșca-Salcia)\", so the category rests "
    "on the city's own split; deep sources are the Vadu Roșca and Salcia-Liești well fields", "Dunărea (priza de apă Galați)")
row("75203", "Groundwater", "low",
    'The operator states: "În restul judeţului, în zona deservită de Apa Canal SA Galaţi alimentarea cu apă este '
    'furnizată exclusiv din surse de adâncime (foraje și drenuri)", and lists "municipiul Tecuci" among the areas '
    'served that way.', ACGL,
    "utility-level: county operator's statement, the town is named in the operator's own list; the county health "
    "report gives no zone source for Tecuci")
row("77224", "", "low", "", ACGL,
    "needs check: the operator lists Smârdan among the communes supplied \"exclusiv din surse de adâncime (foraje și "
    "drenuri)\", while the Galați PUG (rev. 05, §2.9.1) says \"Comuna Smardan este alimentata prin intermediul unei "
    "conducte Dn=140 mm din rețeaua de distribuție apa potabila a municipiului Galați\"; the two official statements "
    "contradict each other")

GL_COMMUNES = [("76674", "Lieşti"), ("76601", "Iveşti"), ("77402", "Umbrăreşti"), ("75515", "Barcea"),
               ("76969", "Pechea"), ("75114", "Şendreni"), ("76745", "Movileni"), ("76040", "Cosmeşti"),
               ("77180", "Slobozia Conachi"), ("75356", "Bereşti-Meria"), ("77313", "Tudor Vladimirescu"),
               ("75864", "Cavadineşti"), ("77595", "Cuza Voda"), ("75221", "Drăgăneşti"), ("76996", "Piscu"),
               ("75711", "Braniştea"), ("76353", "Fundeni"), ("76585", "Independenţa"), ("77561", "Rădesti"),
               ("76157", "Cudalbi"), ("77475", "Valea Mărului"), ("76139", "Cuca"), ("76807", "Nicoreşti"),
               ("75542", "Bălăbăneşti"), ("77509", "Vârlezi"), ("77536", "Vlădeşti"), ("76558", "Griviţa"),
               ("75668", "Băleni"), ("75150", "Vânatori"), ("77126", "Scânteieşti"), ("75686", "Băneasa"),
               ("77288", "Suceveni"), ("75613", "Bălăşeşti"), ("76317", "Frumuşiţa"), ("76497", "Gohor"),
               ("76638", "Jorăşti"), ("76718", "Măstăcani"), ("75472", "Oraş Târgu Bujor"), ("75338", "Oraş Bereşti")]
for lau, com in GL_COMMUNES:
    row(lau, "Groundwater", "low",
        'The county operator states: "În restul judeţului, în zona deservită de Apa Canal SA Galaţi alimentarea cu apă '
        'este furnizată exclusiv din surse de adâncime (foraje și drenuri)", and names this administrative unit in its '
        'list of the areas its network covers.', ACGL,
        "utility-level: the operator's sentence covers the whole area outside Galați city and this commune is named in "
        "the same paragraph; the county health report (2025) gives no zone-level source for it")

# ---------------------------------------------------------------- Tulcea (51)
row("159614", "Surface water", "medium",
    'The 2024 county report names the source of the three large zones: "TULCEA - apa de suprafață (fluviul Dunarea); '
    'MĂCIN - apa de profunzime; BABADAG - apa de profunzime".', TL4,
    "region-wide: DSP Tulcea ZAP register 2024/2025; the city zone is the county's only surface large zone "
    "(2025: \"2 ZAP MARI – apă de profunzime 1 ZAP MARE – apă de suprafață\")", "Fluviul Dunărea")
row("159650", "Groundwater", "medium",
    'The 2024 county report gives the large-zone sources: "BABADAG - apa de profunzime" (deep groundwater).', TL4,
    "region-wide: DSP Tulcea ZAP register 2024; one of the three large zones")
row("159730", "Groundwater", "medium",
    'The 2024 county report gives the large-zone sources: "MĂCIN - apa de profunzime" (deep groundwater); the '
    'town\'s water-safety plan also records the Danube branch intake at Măcin as "aflată în conservare" (kept in '
    'reserve) and "7 foraje funcţionale".', TL4,
    "region-wide: DSP Tulcea ZAP register 2024; the surface intake is in reserve, the 7 boreholes are in use "
    "(https://dspjtulcea.ro/wp-content/uploads/2024/11/PLAN-DE-SIGURANTA-A-APEI-PENTRU-SISTEMUL-DE-APROVIZIONARE-CU-APA-MACIN.pdf)")


def tl_zap(lau, zaps, conf="medium", note="", year5=True):
    ev = ('The county drinking-water report gives the source of the supply zone(s) %s as "Sursa de apă: '
          'profunzime …" (deep groundwater from boreholes, drains or captured springs).'
          % ", ".join('"%s"' % z for z in zaps))
    n = "region-wide: DSP Tulcea ZAP register %s; %d documented zone(s)" % ("2025" if year5 else "2024", len(zaps))
    if note:
        n += "; " + note
    row(lau, "Groundwater", conf, ev, TL5 if year5 else TL4, n)


tl_zap("161179", ["SARICHIOI", "ZEBIL", "ENISALA", "SABANGIA", "VISTERNA"],
       note="Sarichioi, Zebil, Enisala, Sabangia and Visterna are the commune's five villages")
tl_zap("160617", ["JIJILA", "GARVĂN"], note="Jijila and Garvăn are the commune's two villages")
tl_zap("161302", ["SOMOVA", "PARCHEȘ", "MINERI"], note="Somova, Parcheș and Mineri are the commune's villages")
tl_zap("160430", ["GRECI"])
tl_zap("159785", ["BAIA", "PANDURU", "CEAMURLIA DE SUS", "CAUGAGIA"],
       note="Baia, Panduru, Ceamurlia de Sus and Caugagia are villages of Baia commune")
tl_zap("161384", ["CALFA", "FĂGĂRAȘU NOU", "SÂMBĂTA NOUĂ"],
       note="Calfa, Făgărașu Nou and Sâmbăta Nouă are villages of Topolog commune")
row("160644", "Groundwater", "medium",
    'The county drinking-water report gives the source of the zone "SALCIOARA" as "Sursa de apă: profunzime" (deep '
    'groundwater).', TL4,
    "region-wide: DSP Tulcea ZAP register 2024; village zone of Jurilovca commune; the Jurilovca and Vișina zones "
    "are not described in the 2024/2025 reports")
tl_zap("160127", ["CERNA", "MIRCEA VODĂ – GENERAL PRAPORGESCU", "TRAIAN"],
       note="Cerna, Mircea Vodă, General Praporgescu and Traian are the commune's villages")
tl_zap("160387", ["FRECĂȚEI - POȘTA", "CATALOI", "TELIȚA"],
       note="Frecăței, Poșta, Cataloi and Telița are the commune's villages")
tl_zap("160911", ["MURIGHIOL", "DUNAVĂȚU DE JOS – DUNAVĂȚU DE SUS"],
       note="Murighiol, Dunavățu de Jos and Dunavățu de Sus are villages of Murighiol commune")
row("161482", "Groundwater", "medium",
    'The county drinking-water report gives the source of the zone "AGIGHIOL" as "Sursa de apă: profunzime" (deep '
    'groundwater).', TL4,
    "region-wide: DSP Tulcea ZAP register 2024; village zone of Valea Nucarilor commune; Iazurile and Valea "
    "Nucarilor itself are not described")
tl_zap("161464", ["TURCOAIA"])
tl_zap("160877", ["MIHAIL KOGĂLNICEANU+LĂSTUNI"],
       note="Lăstuni is the commune's second village")
tl_zap("159963", ["CORUGEA", "RĂZBOIENI"],
       note="Corugea and Războieni are villages of Casimcea commune; the other five villages are not described")
tl_zap("161053", ["NUFĂRU+MALCOCI+VICTORIA+ILGANII DE JOS"],
       note="the report names the four villages as one common system; all four are in Nufăru commune")
tl_zap("160993", ["NALBANT", "TRESTENIC", "NICOLAE BĂLCESCU"],
       note="Nalbant, Trestenic and Nicolae Bălcescu are the commune's three villages")
tl_zap("160831", ["MIHAI BRAVU", "TURDA"], note="Mihai Bravu, Satu Nou and Turda are the commune's villages")
tl_zap("161259", ["SLAVA CERCHEZĂ", "SLAVA RUSĂ"], note="Slava Cercheză and Slava Rusă are the commune's two villages")
tl_zap("161543", ["VĂCĂRENI"])
tl_zap("160225", ["CIUCUROVA", "FÂNTÂNA MARE", "ATMAGEA"],
       note="Ciucurova, Fântâna Mare and Atmagea are the commune's villages")
tl_zap("160564", ["IZVOARELE", "ALBA", "IULIA"], note="Izvoarele, Alba and Iulia are the commune's villages")
row("160305", "Surface water", "medium",
    'The county drinking-water report gives the zone "DĂENI" the source "suprafață - uzină de apă - Dunăre" (surface '
    'water, waterworks on the Danube).', TL5,
    "region-wide: DSP Tulcea ZAP register 2025; the report names the Danube as the water body", "Fluviul Dunărea")
tl_zap("161106", ["OSTROV"])
tl_zap("161552", ["BEȘTEPE", "BĂLTENII DE JOS"],
       note="Beștepe, Băltenii de Jos and Băltenii de Sus are the commune's villages")
tl_zap("161151", ["PECENEAGA"])
tl_zap("159847", ["SARIGHIOL DE DEAL", "NEATÂRNAREA"],
       note="Beidaud, Sarighiol de Deal and Neatârnarea are the commune's villages")
tl_zap("161348", ["STEJARU – VASILE ALECSANDRI", "MINA ALTÎN TEPE"],
       note="Stejaru, Vasile Alecsandri and Mina Altân Tepe are the commune's villages")
tl_zap("161561", ["VALEA TEILOR"])
tl_zap("160528", ["CLOȘCA", "FLOREȘTI"], note="Horia, Cloșca and Florești are the commune's villages")
tl_zap("160323", ["DOROBANȚU", "MEȘTERU", "CÂRJELARI"],
       note="Dorobanțu, Meșteru, Cârjelari, Ardealu and Fântâna Oilor are the commune's villages")
tl_zap("160476", ["HAMCEARCA", "BALABANCEA"], note="Hamcearca, Balabancea, Căprioara and Nifon are the commune's villages")
tl_zap("161525", ["I.C. BRĂTIANU"])
row("161286", "Surface water", "medium",
    'The county drinking-water report gives the zone "SMÂRDAN" the source "suprafață – uzină de apă" (surface water '
    'from a waterworks).', TL5,
    "region-wide: DSP Tulcea ZAP register 2025; the report does not name the river or lake the waterworks uses, so "
    "no water body is recorded")
row("161231", "Groundwater", "medium",
    'The county drinking-water report gives the zone "SF. GHEORGHE" the source "profunzime – foraje captate" (deep '
    'groundwater from boreholes).', TL5,
    "region-wide: DSP Tulcea ZAP register 2025; the 2024 report listed this zone as \"suprafata\", the 2025 report "
    "gives it as deep groundwater – the newer, more detailed entry is used")
row("160047", "Surface water", "low",
    'The county drinking-water report gives the zone "PĂTLĂGEANCA" the source "suprafață - uzina de apă – Dunăre" '
    '(surface water, waterworks on the Danube).', TL5,
    "region-wide: DSP Tulcea ZAP register 2025; village-level – only Pătlăgeanca is described, the other villages "
    "(Ceatalchioi, Plauru, Sălceni) are not", "Fluviul Dunărea")
row("161133", "Surface water", "medium",
    'The county drinking-water report gives the zone "PARDINA" the source "suprafață – uzina de apă – Dunăre" '
    '(surface water, waterworks on the Danube).', TL5,
    "region-wide: DSP Tulcea ZAP register 2025", "Fluviul Dunărea")

# -------------------------------------------------------------------- Buzău (18)
# The county strategy describes one water system after another, each with its sources and
# the UATs it supplies (cap. II.1).  Only the systems the document describes are used.
BZ = ("Consiliul Județean Buzău, Strategia județeană privind accelerarea dezvoltării serviciilor comunitare de "
      "utilități publice 2021-2027 (date la 31.12.2024)",
      "http://cjbuzau.ro/wp-content/uploads/2025/07/STRATEGIE-UTILITATI-PARTE-SCRISA-08.07.2025.pdf", "2025")

row("44845", "Groundwater", "medium",
    'The county strategy describes the Râmnicu Sărat system: it "este alimentat din sase fronturi de captare" – '
    'Voetin ("21 de foraje din care 14 sunt în operare"), Topliceni ("2 foraje P1 și P2"), Plevna ("3 foraje"), '
    'Valea Râmnicului ("5 foraje"), Crângul Ursului and Oreavu ("4 foraje în operare") – all borehole fields.', BZ,
    "region-wide: CJ Buzău utilities strategy, water-system description; every capture front named is a borehole field")
row("47916", "Surface water", "medium",
    'The strategy states: "Orașul Nehoiu este alimentat cu apă din lacul de acumulare Siriu (apa de suprafață)" and '
    '"Captarea apei brute se realizează la barajul Siriu, pe râul Buzău".', BZ,
    "region-wide: CJ Buzău utilities strategy, water-system description", "Lacul de acumulare Siriu (râul Buzău)")
row("49484", "Surface water", "medium",
    'The strategy states "Barajul Siriu reprezintă sursa de apă pentru Nehoiu și Siriu" and that the Siriu locality '
    '"este legata direct în magistrala Nehoiu", which carries water from the Siriu reservoir.', BZ,
    "region-wide: CJ Buzău utilities strategy, water-system description", "Lacul de acumulare Siriu (râul Buzău)")
row("48325", "Mixed", "medium",
    'The strategy gives the Pătârlagele system two kinds of source: "Sursa de suprafață Zagastrau (Pătârlagele), care '
    'preia apa din râul Buzău" and "Sursa de apă subterană compusă din: sursa Mărunțișu … și sursa Poieni … printr-o '
    'captare de izvoare prin drenuri".', BZ,
    "region-wide: CJ Buzău utilities strategy, water-system description; both kinds are used and the text gives no "
    "share", "Râul Buzău (captarea Zagastrau)")
row("48744", "Groundwater", "medium",
    'The strategy describes the Pogoanele system: "este alimentat în prezent de două foraje amplasate în imediata '
    'vecinătate o Gospodăriei de apă Pogoanele".', BZ,
    "region-wide: CJ Buzău utilities strategy, water-system description")
row("47453", "Groundwater", "medium",
    'The strategy describes the Merei system: "sursa de apă Popas Merei care cuprinde 5 foraje cu adâncime de 120 m '
    'fiecare" and "sursa de apaă Vladimir care cuprinde captarea izvorului Ciuhoiu și captarea izvorului Vladimir".',
    BZ, "region-wide: CJ Buzău utilities strategy, water-system description; boreholes and captured springs, both "
        "groundwater")
row("49206", "Groundwater", "medium",
    'The strategy describes the Săpoca system: "se realizează din sursa subterană Săpoca care este compusă din 8 '
    'foraje cu adâncimi cuprinse între 143 m și 150 m".', BZ,
    "region-wide: CJ Buzău utilities strategy, water-system description")
row("46180", "Surface water", "low",
    'The strategy states the Chiojdu system "se face dintr-o sursă de suprafață, constând în 3 praguri de captare '
    '(Izvor Dube, Izvor Preseaca, Izvor Ciucaleti)".', BZ,
    "region-wide: CJ Buzău utilities strategy, water-system description; the document calls the three intakes a "
    "surface source although they are named \"izvor\" (spring) – its own classification is used")
row("46313", "Groundwater", "medium",
    'The strategy describes the Cislău system: "se face cu ajutorul a 2 drenuri orizontale cuplate la un put '
    'colector" (two horizontal drains into a collecting well).', BZ,
    "region-wide: CJ Buzău utilities strategy, water-system description; drains count as groundwater")
row("50326", "Groundwater", "medium",
    'The strategy describes the Viperești system: "se realizează dintr-o sursă de apă subterană constând din 2 foraje '
    'de 80 m adâncime".', BZ, "region-wide: CJ Buzău utilities strategy, water-system description")
row("48487", "Groundwater", "medium",
    'The strategy describes the Pietroasele system: "se realizează din sursa subterană proprie constituită din 5 '
    'foraje de exploatare … precum și dintr-un număr de 4 captări de izvoare".', BZ,
    "region-wide: CJ Buzău utilities strategy, water-system description; boreholes plus captured springs")
row("45003", "Surface water", "medium",
    'The strategy describes the Beceni system: "se face dintr-o sursă de suprafață din localitatea Mânzălești și '
    'anume captarea de apă din lacul de acumulare creat prin bararea pârâului Cireșu (Jgheab)", and "Din stația de '
    'tratare Mânzălești se alimentează UAT de pe Valea Slănicului: Mânzălești, Vintilă Vodă, Beceni și localitatea '
    'Fulga, din UAT Cernatesti".', BZ,
    "region-wide: CJ Buzău utilities strategy, water-system description; the municipality is named among those fed "
    "by the Mânzălești plant", "Lacul de acumulare Mânzălești (pârâul Cireșu/Jgheab)")
for lau, com in [("47630", "Mânzălești"), ("50228", "Vintilă Vodă")]:
    row(lau, "Surface water", "medium",
        'The strategy states that "Din stația de tratare Mânzălești se alimentează UAT de pe Valea Slănicului: '
        'Mânzălești, Vintilă Vodă, Beceni și localitatea Fulga, din UAT Cernatesti", the plant treating water from the '
        'reservoir created by damming the Cireșu (Jgheab) brook.', BZ,
        "region-wide: CJ Buzău utilities strategy, water-system description; the municipality is named as served by "
        "the Mânzălești surface plant", "Lacul de acumulare Mânzălești (pârâul Cireșu/Jgheab)")
row("46019", "Surface water", "low",
    'The strategy states that "Din stația de tratare Mânzălești se alimentează UAT de pe Valea Slănicului: Mânzălești, '
    'Vintilă Vodă, Beceni și localitatea Fulga, din UAT Cernatesti" (the commune\'s Fulga is fed by that surface '
    'plant).', BZ,
    "region-wide: CJ Buzău utilities strategy; village-level – only Fulga is documented, the other villages of the "
    "commune are not", "Lacul de acumulare Mânzălești (pârâul Cireșu/Jgheab)")
row("46554", "Groundwater", "medium",
    'The strategy describes the Cozieni system: "se realizează din sursa subterană prin intermediul a 4 puțuri '
    'forate".', BZ, "region-wide: CJ Buzău utilities strategy, water-system description")
row("48842", "Groundwater", "medium",
    'The strategy describes the Puiești system: "se realizează din sursa Crângu Ursului din municipiul Râmnicu '
    'Sărat", one of the borehole capture fronts of the Râmnicu Sărat system.', BZ,
    "region-wide: CJ Buzău utilities strategy, water-system description")
row("48138", "Groundwater", "medium",
    'The strategy describes the Padina system: "este asigurat din sursa subterană, prin puțuri forate".', BZ,
    "region-wide: CJ Buzău utilities strategy, water-system description")

for lau, com in [("159687", "Isaccea"), ("161035", "Niculițel"), ("160680", "Luncavița"), ("159767", "Sulina"),
                 ("159945", "Carcaliu"), ("160724", "Mahmudia"), ("160092", "Ceamurlia de Jos"),
                 ("160172", "Chilia Veche"), ("160458", "Grindu"), ("160261", "Crișan"), ("160779", "Maliuc"),
                 ("159883", "C.A. Rosetti")]:
    row(lau, "", "low", "", TL5,
        "no source found: neither the 2024 nor the 2025 county drinking-water report describes a supply zone of this "
        "commune (its zones are either absent from the non-compliance lists or are named without a source); the ZAP "
        "list in the INSP national report has no entry for it either")


def main():
    with CSV.open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        fields = list(reader.fieldnames)
        rows = list(reader)
    # the file was first written before the water-body columns existed: add them now
    for col in ("water_body", "water_body_lat", "water_body_lon"):
        if col not in fields:
            fields.append(col)
            for r in rows:
                r[col] = ""

    kept = filled = 0
    for r in rows:
        entry = ROWS.get(r["lau_id"])
        if r["status"] == "found":
            kept += 1
            continue
        if not entry:
            continue
        r["found_category"] = entry["cat"]
        r["confidence"] = entry["conf"]
        r["evidence"] = entry["ev"]
        r["source_name"] = entry["src"][0]
        r["source_url"] = entry["src"][1]
        r["year"] = entry["src"][2]
        r["notes"] = entry["notes"]
        r["water_body"] = entry["wb"]
        r["water_body_lat"] = ""
        r["water_body_lon"] = ""
        r["status"] = "found" if entry["cat"] else (
            "needs check" if entry["notes"].startswith("needs check") else "no source found")
        filled += 1

    with CSV.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\r\n")
        w.writeheader()
        w.writerows(rows)
    print("kept %d existing found rows, filled %d rows" % (kept, filled))


if __name__ == "__main__":
    main()
