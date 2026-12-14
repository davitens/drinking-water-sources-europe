#!/usr/bin/env python3
"""Build data/search/IT_ITH1.csv (Autonome Provinz Bozen / Provincia Autonoma di Bolzano, NUTS-2 ITH1).

Two kinds of evidence are used, both opened on 2026-12-10:

1. Per-comune: the provincial drinking-water protection plan ("Trinkwasserschutzplan") of one of
   the public drinking-water supplies of the comune. Each plan is a PDF from the Landesagentur fuer
   Umwelt that names the abstraction points (Trinkwasserbezugsquellen) of that supply and marks each
   as Quelle/Sorgente (spring) or Tiefbrunnen/Pozzo (deep well). The plans were linked to the comuni
   through the provincial protection-area register (WFS p_bz-Hydrology:DrinkingWaterSafeZones, CC0),
   whose zone polygons were intersected with the 116 municipal polygons.
2. Province-wide: the Gesamtplan fuer die Nutzung der oeffentlichen Gewaesser (D.P.R. 22.06.2017),
   which names Bozen and Leifers as well-supplied and Meran, Bruneck and Brixen as spring-supplied,
   and says the remaining localities are supplied almost exclusively from springs. Used for the five
   comuni it names and for the twelve comuni whose plans could not be read.

Output: data/search/IT_ITH1.csv. Inputs (not committed): the PDFs cited in EV below.
"""
import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent
OUT = BASE.parent / "IT_ITH1.csv"

PLAN_URL = ("https://assets-eu-01.kc-usercontent.com/71daab00-137f-01d0-946b-d82e951fb8f4/"
            "577783b5-85be-436d-bccd-a4cddecfa30a/04_WNP_BZ_Teil_1_Aktuelle_Situation_22.06.2017.pdf")
PLAN_NAME = ("Autonome Provinz Bozen - Suedtirol: Gesamtplan fuer die Nutzung der oeffentlichen "
             "Gewaesser, Teil 1 (D.P.R. 22.06.2017), Kap. 7.1 Trinkwassernutzung")

PLAN_NOTE = ("province-wide statement: the Gesamtplan (2017) says the localities other than Bozen, "
             "Leifers, Meran, Bruneck and Brixen are supplied almost exclusively from springs; it is "
             "not a measurement for this comune.")

# Per-comune protection plans: lau_id -> (label, sources, kind, year, url)
EV = {
 "021001": {
  "code": "WSG/822",
  "label": "WSG/822 „JOCHGRIMM“",
  "plain": "JOCHGRIMM",
  "srcs": [
   "Tiefbrunnen Skipiste",
   "Neuer Tiefbrunnen"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wg_822.pdf",
  "what": "deep wells (Tiefbrunnen/Pozzo)",
  "year": "undated"
 },
 "021002": {
  "code": "WSGA/44",
  "label": "WSGA/44 „TIEFBRUNNEN ANDRIAN“",
  "plain": "TIEFBRUNNEN ANDRIAN",
  "srcs": [
   "Tiefbrunnen Andrian"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_44.pdf",
  "what": "deep wells (Tiefbrunnen/Pozzo)",
  "year": "2009"
 },
 "021004": {
  "code": "WSGA/30",
  "label": "WSGA/30 „EPPAN BERG“",
  "plain": "EPPAN BERG",
  "srcs": [
   "Quelle Fuglau 1",
   "Quelle Furglau 2",
   "Quelle Furglau 3",
   "Quelle Furglau 4",
   "Quelle Matschatsch 1",
   "Quelle Matschatsch 2",
   "Tiefbrunnen Schulthaus 1",
   "Tiefbrunnen Schulthaus 2",
   "Tiefbrunnen Schulthaus 3",
   "Tiefbrunnen Stroblhof Nord",
   "Tiefbrunnen Stroblhof Süd",
   "Quelle Turmbach"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_30.pdf",
  "what": "springs and deep wells",
  "year": "2011"
 },
 "021005": {
  "code": "WSGA/49",
  "label": "WSGA/49 „ST. OSWALD“",
  "plain": "ST. OSWALD",
  "srcs": [
   "St. Oswaldquellen",
   "Pitschalmquellen"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_49.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2007"
 },
 "021006": {
  "code": "WSGA/51",
  "label": "WSGA/51 „GARDENACCIA“",
  "plain": "GARDENACCIA",
  "srcs": [
   "Quelle Gardenaccia A",
   "Quelle Gardenaccia B",
   "Quelle Gardenaccia C",
   "Quelle Gardenaccia D",
   "Quelle Gradenaccia F",
   "Quelle Gardenaccia E"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_51.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2010"
 },
 "021007": {
  "code": "WSGA/635",
  "label": "WSGA/635 „QUELLEN PENNLEGER UND WEYRER“",
  "plain": "QUELLEN PENNLEGER UND WEYRER",
  "srcs": [
   "Quelle Weyrer",
   "Quelle Pennleger 1",
   "Quelle Pennleger 2",
   "Quelle Pennleger 3"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_635.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2010"
 },
 "021008": {
  "code": "WSGA/482",
  "label": "WSGA/482 „QUELLE GRIFO“",
  "plain": "QUELLE GRIFO",
  "srcs": [
   "Quelle Grifo"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_482.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2009"
 },
 "021009": {
  "code": "WSGA/566",
  "label": "WSGA/566 „ST. VEIT“",
  "plain": "ST. VEIT",
  "srcs": [
   "Quelle St. Veit 1 (rechte)",
   "Quelle St. Veit 2 (linke)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_566.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2012"
 },
 "021010": {
  "code": "WSGA/731",
  "label": "WSGA/731 „Brennerbad“",
  "plain": "Brennerbad",
  "srcs": [
   "Lueggeralm untere (Quelle)",
   "Ralser (Quelle)",
   "Lueggeralm mittlere (Quelle)",
   "Lueggeralm obere (Quelle)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_731.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2012"
 },
 "021011": {
  "code": "WSGA/700",
  "label": "WSGA/700 „OBERKARNOL“",
  "plain": "OBERKARNOL",
  "srcs": [
   "Karnol (Q1) (Quelle)",
   "Karnol (Q2) (Quelle)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_700.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2012"
 },
 "021012": {
  "code": "WSG/636",
  "label": "WSG/636 „TIEFBRUNNEN PIZZINI“",
  "plain": "TIEFBRUNNEN PIZZINI",
  "srcs": [
   "Pizzini (Tiefbrunnen)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wg_636.pdf",
  "what": "deep wells (Tiefbrunnen/Pozzo)",
  "year": "undated"
 },
 "021013": {
  "code": "WSGA/431",
  "label": "WSGA/431 „HOCHWALD“",
  "plain": "HOCHWALD",
  "srcs": [
   "Tiefequelle",
   "Quelle Brüggele 1/5, 1/6, 1/7, 1/8a, 1/8"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_431.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2021"
 },
 "021014": {
  "code": "WSGA/233",
  "label": "WSGA/233 „Tiefbrunnen Sportplatz Schenna“",
  "plain": "Tiefbrunnen Sportplatz Schenna",
  "srcs": [
   "Tiefbrunnen Sportplatz Schenna"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_233.pdf",
  "what": "deep wells (Tiefbrunnen/Pozzo)",
  "year": "undated"
 },
 "021015": {
  "code": "WSGA/754",
  "label": "WSGA/754 „KALTERN BERG“",
  "plain": "KALTERN BERG",
  "srcs": [
   "Quelle Frauenbrünnl",
   "Hundskofel I - II (Drainagebohrung)",
   "Hundskofel III - IV (Drainagebohrung)",
   "Hundskofel V - VI (Drainagebohrung)",
   "Pfusser (Stollen)",
   "Schloßwiese (Stollen)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_754.pdf",
  "what": "springs and deep wells",
  "year": "2010"
 },
 "021016": {
  "code": "WSGA/70",
  "label": "WSGA/70 „TRENS“",
  "plain": "TRENS",
  "srcs": [
   "Freienfeld 1 (Quelle)",
   "Freienfeld 2 (Quelle)",
   "Freienfeld 3 (Quelle)",
   "Freienfeld 4 (Quelle)",
   "Freienfeld 5 (Quelle)",
   "Halswiesebrugge 1 (Quelle)",
   "Halswiesebrugge 2 (Quelle)",
   "Longwiese 1 (Quelle)",
   "Longwiese 2 (Quelle)",
   "Longwiese 3 (Quelle)",
   "Longwiese 4 (Quelle)",
   "Prantner Wasser 1-4 (Quelle)",
   "Prantner Wasser 5 (Quelle)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_70.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2012"
 },
 "021017": {
  "code": "WSGA/384",
  "label": "WSGA/384 „GISSEN“",
  "plain": "GISSEN",
  "srcs": [
   "Gissen (rechte) (Quelle)",
   "Gissen (linke) (Quelle)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_384.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2013"
 },
 "021018": {
  "code": "WSGA/475",
  "label": "WSGA/475 „TOMBERG“",
  "plain": "TOMBERG",
  "srcs": [
   "Quelle Tomberg",
   "Tombergquelle (neu)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_475.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2009"
 },
 "021020": {
  "code": "WSG/580",
  "label": "WSG/580 „TSCHEMS DORF“",
  "plain": "TSCHEMS DORF",
  "srcs": [
   "Tiefbrunnen Tscherms"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wg_580.pdf",
  "what": "deep wells (Tiefbrunnen/Pozzo)",
  "year": "undated"
 },
 "021021": {
  "code": "WSGA/572",
  "label": "WSGA/572 „ILSTERN - BERGESMÜLLER“",
  "plain": "ILSTERN - BERGESMÜLLER",
  "srcs": [
   "Bergesmüllerquelle 1",
   "Bergesmüllerquelle 2",
   "Ilsternquelle (links)",
   "Ilsternquelle (rechts)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_572.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2023"
 },
 "021022": {
  "code": "WSGA/719",
  "label": "WSGA/719 „TRATTNERWALD - WIESERWALD“",
  "plain": "TRATTNERWALD - WIESERWALD",
  "srcs": [
   "Trattnerquelle obere",
   "Trattner-Hauptquelle",
   "Trattnerquelle untere",
   "Wieserwaldquelle",
   "Trattnerquelle oberste (obere)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_719.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2016"
 },
 "021023": {
  "code": "WSGA/74",
  "label": "WSGA/74 „Quelle Collare“",
  "plain": "Quelle Collare",
  "srcs": [
   "Kaltwasserquelle",
   "Ebenhofquelle",
   "Ölquelle",
   "Ölquelle mittlere",
   "Ölquelle obere"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_74.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2008"
 },
 "021024": {
  "code": "WSG/18",
  "label": "WSG/18 „KURTATSCH - MARGREID“",
  "plain": "KURTATSCH - MARGREID",
  "srcs": [
   "Torgglerbach obere (Quelle)",
   "Torgglerbach untere (Quelle)",
   "C2 (Quelle)",
   "Kurtinig (Tiefbrunnen)",
   "Margreid (Tiefbrunnen)",
   "C1 (Quelle)",
   "Aubach Obere (Quelle)",
   "Entiklar (Quelle)",
   "Regenstein 2 (Quelle)",
   "Regenstein 3 (Quelle)",
   "Regenstein 4 (Quelle)",
   "Regenstein 1 (Quelle)",
   "Penon obere (Hirschbett) (Quelle)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wg_18.pdf",
  "what": "springs and deep wells",
  "year": "2013"
 },
 "021026": {
  "code": "WSGA/210",
  "label": "WSGA/210 „PISCIADÚ - MITTAGSTHAL“",
  "plain": "PISCIADÚ - MITTAGSTHAL",
  "srcs": [
   "Quelle Pisciadú",
   "Quelle Mittagsthal 1",
   "Quelle Mittagsthal 2",
   "Quelle Mittagsthal 3",
   "Quelle Mittagsthal 4"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_210.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2011"
 },
 "021027": {
  "code": "WSGA/75",
  "label": "WSGA/75 „HAIDER ALM“",
  "plain": "HAIDER ALM",
  "srcs": [
   "Almwegboden (Quelle)",
   "Planpalü 1 (Quelle)",
   "Planpalü 2 (Quelle)",
   "Planpalü 3 (Quelle)",
   "Foppas 1 (Quelle)",
   "Foppas 2 (Quelle)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_75.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2011"
 },
 "021028": {
  "code": "WSGA/656",
  "label": "WSGA/656 „Quelle Eggema“",
  "plain": "Quelle Eggema",
  "srcs": [
   "Quelle Melatten untere",
   "Quelle Aufkirchen obere",
   "Quelle Aufkirchen untere"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_656.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2013"
 },
 "021029": {
  "code": "WSG/837",
  "label": "WSG/837 „TIEFBRUNNEN LAAG NEU“",
  "plain": "TIEFBRUNNEN LAAG NEU",
  "srcs": [
   "Tiefbrunnen Laag neu"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wg_837.pdf",
  "what": "deep wells (Tiefbrunnen/Pozzo)",
  "year": "undated"
 },
 "021030": {
  "code": "WSGA/796",
  "label": "WSGA/796 „QUELLEN LOCHMÜHLE“",
  "plain": "QUELLEN LOCHMÜHLE",
  "srcs": [
   "Lochmühle 1a (Quelle)",
   "Lochmühle 1b (Quelle)",
   "Lochmühle 2 (Quelle)",
   "Lochmühle 3 (Quelle)",
   "Lochmühle 4 (Quelle)",
   "Lochmühle 5 (Quelle)",
   "Lochmühle 6 (Quelle)",
   "Lochmühle 7 (Quelle)",
   "Lochmühle 8 (Quelle)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_796.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2013"
 },
 "021031": {
  "code": "WSG/814",
  "label": "WSG/814 „PUTZESWÄNDE“",
  "plain": "PUTZESWÄNDE",
  "srcs": [
   "Putzeswände (Quelle)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wg_814.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "undated"
 },
 "021032": {
  "code": "WSGA/718",
  "label": "WSGA/718 „QUELLE DUREGG“",
  "plain": "QUELLE DUREGG",
  "srcs": [
   "Duregg (Quelle)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_718.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2016"
 },
 "021033": {
  "code": "WSG/783",
  "label": "WSG/783 „QUELLE DUKT“",
  "plain": "QUELLE DUKT",
  "srcs": [
   "Dukt (Quelle)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wg_783.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "undated"
 },
 "021034": {
  "code": "WSGA/288",
  "label": "WSGA/288 „EINSBERG - KALE“",
  "plain": "EINSBERG - KALE",
  "srcs": [
   "Einsberg Q1 (Quelle)",
   "Einsberg Q2 (Quelle)",
   "Einsberg Q3 (Quelle)",
   "Einsberg Q4 (Quelle)",
   "Kale obere, Kale Q1 (Quelle)",
   "Kale untere, Kale Q2 (Quelle)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_288.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2013"
 },
 "021035": {
  "code": "WSG/508",
  "label": "WSG/508 „TIEBRUNNEN BAUMGARTEN“",
  "plain": "TIEBRUNNEN BAUMGARTEN",
  "srcs": [
   "Tiefbrunnen Baumgarten 1",
   "Tiefbrunnen Baumgarten 2"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wg_508.pdf",
  "what": "deep wells (Tiefbrunnen/Pozzo)",
  "year": "2008"
 },
 "021036": {
  "code": "WSGA/84",
  "label": "WSGA/84 „PAVÖL“",
  "plain": "PAVÖL",
  "srcs": [
   "Quelle Pavöl untere",
   "Quelle Pavöl mittlere",
   "Quelle Pavöl obere"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_84.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2009"
 },
 "021037": {
  "code": "WSGA/549",
  "label": "WSGA/549 „MORTER ALM“",
  "plain": "MORTER ALM",
  "srcs": [
   "Quelle Morter Alm 1",
   "Quelle Morter Alm 2"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_549.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2010"
 },
 "021038": {
  "code": "WSGA/234",
  "label": "WSGA/234 „Auf der Muth“",
  "plain": "Auf der Muth",
  "srcs": [
   "Goldbrünnlquelle",
   "Kaserquelle",
   "Siebenbrünnlquelle 1",
   "Siebenbrünnlquelle 2"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_234.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2008"
 },
 "021039": {
  "code": "WSGA/617",
  "label": "WSGA/617 „RASCHÖTZ“",
  "plain": "RASCHÖTZ",
  "srcs": [
   "Quelle Weite Blese mittlere",
   "Quelle Weite Blese innere",
   "Quelle Weite Blese äussere",
   "Quelle Weite Blese untere",
   "Quelle Vor Weite Blese untere",
   "Quelle Vor Weite Blese obere",
   "Quelle Steinries obere rechte",
   "Quelle Steinries obere linke"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_617.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2010"
 },
 "021040": {
  "code": "WSG/750",
  "label": "WSG/750 „TIEFBRUNNEN MARCONI“",
  "plain": "TIEFBRUNNEN MARCONI",
  "srcs": [
   "Marconi (Tiefbrunnen)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wg_750.pdf",
  "what": "deep wells (Tiefbrunnen/Pozzo)",
  "year": "undated"
 },
 "021041": {
  "code": "WSGA/91",
  "label": "WSGA/91 „LANA OBERDORF“",
  "plain": "LANA OBERDORF",
  "srcs": [
   "Tiefbrunnen Kulturhaus)",
   "Tiefbrunnen Feuerwehrhalle",
   "Tiefbrunnen Spitalanger"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_91.pdf",
  "what": "deep wells (Tiefbrunnen/Pozzo)",
  "year": "2008"
 },
 "021042": {
  "code": "WSGA/406",
  "label": "WSGA/406 „QUELLEN LAASERTAL“",
  "plain": "QUELLEN LAASERTAL",
  "srcs": [
   "Valtinquelle 1",
   "Valtinquelle 2"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_406.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2007"
 },
 "021044": {
  "code": "WSGA/256",
  "label": "WSGA/256 „LÜSNER ALM“",
  "plain": "LÜSNER ALM",
  "srcs": [
   "Schönplatzbrunnquelle (Quelle)",
   "Grimatzbrunnquelle (Quelle)",
   "Ahnerquelle (Quelle)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_256.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2010"
 },
 "021045": {
  "code": "WSG/18",
  "label": "WSG/18 „KURTATSCH - MARGREID“",
  "plain": "KURTATSCH - MARGREID",
  "srcs": [
   "Torgglerbach obere (Quelle)",
   "Torgglerbach untere (Quelle)",
   "C2 (Quelle)",
   "Kurtinig (Tiefbrunnen)",
   "Margreid (Tiefbrunnen)",
   "C1 (Quelle)",
   "Aubach Obere (Quelle)",
   "Entiklar (Quelle)",
   "Regenstein 2 (Quelle)",
   "Regenstein 3 (Quelle)",
   "Regenstein 4 (Quelle)",
   "Regenstein 1 (Quelle)",
   "Penon obere (Hirschbett) (Quelle)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wg_18.pdf",
  "what": "springs and deep wells",
  "year": "2013"
 },
 "021046": {
  "code": "WSGA/474",
  "label": "WSGA/474 „QUELLEN UPIA ALM“",
  "plain": "QUELLEN UPIA ALM",
  "srcs": [
   "Quelle Upia Alm rechte",
   "Quelle Upia Alm linke"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_474.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2009"
 },
 "021047": {
  "code": "WSGA/263",
  "label": "WSGA/263 „ROISC“",
  "plain": "ROISC",
  "srcs": [
   "Q1 Roisc (Quelltöpfe - R1, R2, R3) (Quelle)",
   "Q2 Roisc (Quelltopf - R4) (Quelle)",
   "Q3 Roisc (Quelltöpfe - R5, R6, R7) (Quelle)",
   "Q4 Roisc (Quelltöpfe - R8, R9, R10, R11) (Quelle)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_263.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2017"
 },
 "021048": {
  "code": "WSGA/186",
  "label": "WSGA/186 „TSCHALL - ERL“",
  "plain": "TSCHALL - ERL",
  "srcs": [
   "Erl untere (Quelle)",
   "Tschall (Quelle)",
   "Erl obere (Quelle)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_186.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2010"
 },
 "021049": {
  "code": "WSGA/395",
  "label": "WSGA/395 „AICHERBRUNNEN“",
  "plain": "AICHERBRUNNEN",
  "srcs": [
   "Quelle Aicherbrunnen"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_395.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2008"
 },
 "021050": {
  "code": "WSGA/329",
  "label": "WSGA/329 „PATOI“",
  "plain": "PATOI",
  "srcs": [
   "Quelle Patoi 1",
   "Quelle Patoi 2",
   "Quelle Patoi 3"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_329.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2010"
 },
 "021051": {
  "code": "WSG/247",
  "label": "WSG/247 „POZZO OSPEDALE DI MERANO“",
  "plain": "POZZO OSPEDALE DI MERANO",
  "srcs": [
   "Tiefbrunnen Krankenhaus Meran"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wg_247.pdf",
  "what": "deep wells (Tiefbrunnen/Pozzo)",
  "year": "undated"
 },
 "021052": {
  "code": "WSGA/103",
  "label": "WSGA/103 „WSGA/103/0: Quellen Zimmerhölzer - Badl“",
  "plain": "WSGA/103/0: Quellen Zimmerhölzer - Badl",
  "srcs": [
   "Quelle/sorg. Badl 2/1",
   "Quelle/sorg. Badl 2/2",
   "Quelle/sorg. Badl 2/3",
   "Quelle/sorg. Badl 2/4",
   "Quelle/sorg. Badl 2/5a, 2/5b",
   "Quelle/sorg. Badl 2/6",
   "Quelle/sorg. Zimmerhölzer 1/1, 1/2",
   "Quelle/sorg. Zimmerhölzer 1/3",
   "Quelle/sorg. Zimmerhölzer 1/4",
   "Quelle/sorg. Zimmerhölzer 1/5",
   "Quelle/sorg. Zimmerhölzer 1/6",
   "Quelle/sorg. Zimmerhölzer 1/7",
   "Quelle/sorg. Zimmerhölzer 1/8",
   "Quelle/sorg. Zimmerhölzer 1/9, 1/10",
   "Quelle/sorg. Zimmerhölzer 2/1"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_103.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2011"
 },
 "021053": {
  "code": "WSGA/487",
  "label": "WSGA/487 „GSCHNON“",
  "plain": "GSCHNON",
  "srcs": [
   "Gschnon (Quelle)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_487.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2013"
 },
 "021055": {
  "code": "WSGA/581",
  "label": "WSGA/581 „TIEFBRUNNEN NALS“",
  "plain": "TIEFBRUNNEN NALS",
  "srcs": [
   "Tiefbrunnen Nals"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_581.pdf",
  "what": "deep wells (Tiefbrunnen/Pozzo)",
  "year": "2011"
 },
 "021056": {
  "code": "WSGA/99",
  "label": "WSGA/99 „QUELLEN HASELBRUNN“",
  "plain": "QUELLEN HASELBRUNN",
  "srcs": [
   "Quelle Haselbrunn obere",
   "Quelle Haselbrunn mittlere",
   "Quelle Haselbrunn untere"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_99.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2007"
 },
 "021058": {
  "code": "WSGA/563",
  "label": "WSGA/563 „Latemar“",
  "plain": "Latemar",
  "srcs": [
   "Quelle Knappenstube 1",
   "Quelle Knappenstube 2",
   "Quelle Knappenstube 3",
   "Quelle Knappenstube 4",
   "Quelle Knappenstube 5",
   "Quelle Poppener"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_563.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2009"
 },
 "021059": {
  "code": "WSGA/565",
  "label": "WSGA/565 „BRÜNNL - LAHNER - HOLZLAGER“",
  "plain": "BRÜNNL - LAHNER - HOLZLAGER",
  "srcs": [
   "Brünnl 1 (Quelle)",
   "Brünnl 2 untere (Quelle)",
   "Brünnl 2 obere (Quelle)",
   "Lahner 1 (Quelle)",
   "Lahner 2 (Quelle)",
   "Holzlager (Quelle)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_565.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2012"
 },
 "021060": {
  "code": "WSG/404",
  "label": "WSG/404 „TIEFBRUNNEN SPORTPLATZ“",
  "plain": "TIEFBRUNNEN SPORTPLATZ",
  "srcs": [
   "Tiefbrunnen Sportplatz"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wg_404.pdf",
  "what": "deep wells (Tiefbrunnen/Pozzo)",
  "year": "2008"
 },
 "021061": {
  "code": "WSG/643",
  "label": "WSG/643 „QUELLE COL DALA CEURES“",
  "plain": "QUELLE COL DALA CEURES",
  "srcs": [
   "Quelle Col dala Ceures"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wg_643.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2009"
 },
 "021062": {
  "code": "WSGA/335",
  "label": "WSGA/335 „VERTIGEN“",
  "plain": "VERTIGEN",
  "srcs": [
   "Quelle Oberhaus obere",
   "Quelle Oberhaus untere",
   "Quelle Oberhaus Plars",
   "Quelle Herrenfeld obere",
   "Quelle Herrenfeld untere"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_335.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2010"
 },
 "021063": {
  "code": "WSGA/685",
  "label": "WSGA/685 „REDENSBERG“",
  "plain": "REDENSBERG",
  "srcs": [
   "Redensbergquelle"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_685.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2016"
 },
 "021064": {
  "code": "WSGA/605",
  "label": "WSGA/605 „QUELLEN MELSTAL“",
  "plain": "QUELLEN MELSTAL",
  "srcs": [
   "Quelle Melstal 1",
   "Quelle Melstal 2"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_605.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2009"
 },
 "021066": {
  "code": "WSGA/442",
  "label": "WSGA/442 „NEUER TIEFBRUNNEN BURGSTALL“",
  "plain": "NEUER TIEFBRUNNEN BURGSTALL",
  "srcs": [
   "Neuer Tiefbrunnen Burgstall"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_442.pdf",
  "what": "deep wells (Tiefbrunnen/Pozzo)",
  "year": "2009"
 },
 "021067": {
  "code": "WSGA/311",
  "label": "WSGA/311 „PINET“",
  "plain": "PINET",
  "srcs": [
   "Sandquelle untere",
   "Sandquelle mittlere",
   "Sandquelle obere",
   "Quelle Kalkofen"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_311.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2007"
 },
 "021068": {
  "code": "WSGA/187",
  "label": "WSGA/187 „QUELLEN BIRKLAHNER“",
  "plain": "QUELLEN BIRKLAHNER",
  "srcs": [
   "Birklahnerquelle Q1",
   "Birklahnerquelle Q2, Q3",
   "Birklahnerquelle Q4, Q5"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_187.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2009"
 },
 "021069": {
  "code": "WSGA/394",
  "label": "WSGA/394 „PROVEIS“",
  "plain": "PROVEIS",
  "srcs": [
   "Quelle Lutrast",
   "Quelle Gschwendbrücke"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_394.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2009"
 },
 "021070": {
  "code": "WSGA/710",
  "label": "WSGA/710 „GORGELER QUELLE“",
  "plain": "GORGELER QUELLE",
  "srcs": [
   "Gorgelerquelle (Quelle)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_710.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2019"
 },
 "021071": {
  "code": "WSGA/763",
  "label": "WSGA/763 „HOCHRAUT“",
  "plain": "HOCHRAUT",
  "srcs": [
   "Quelle Rauter 1",
   "Quelle Rauter 2",
   "Quelle Rauter 3"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_763.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2011"
 },
 "021072": {
  "code": "WSGA/113",
  "label": "WSGA/113 „Lahner-, Oster- und Kleebach“",
  "plain": "Lahner-, Oster- und Kleebach",
  "srcs": [
   "Gehrquellen (1,2,3,4)",
   "Göllerquellen (1,2)",
   "Steinmannwiesequellen (1,2,3,4)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_113.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2021"
 },
 "021073": {
  "code": "WSGA/35",
  "label": "WSGA/35 „QUELLE VALTMAR“",
  "plain": "QUELLE VALTMAR",
  "srcs": [
   "Quelle Valtmar"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_35.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2011"
 },
 "021074": {
  "code": "WSGA/182",
  "label": "WSGA/182 „SCHWAND“",
  "plain": "SCHWAND",
  "srcs": [
   "Pichl (Quelle)",
   "Schwand untere (Quelle)",
   "Schwand obere (Quelle)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_182.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2012"
 },
 "021075": {
  "code": "WSGA/171",
  "label": "WSGA/171 „QUELLEN ZIZNER - BACHER“",
  "plain": "QUELLEN ZIZNER - BACHER",
  "srcs": [
   "Zizner oberste Q1 (Quelle)",
   "Mittlere Zizner Q2 (Quelle)",
   "Bacherwald obere Q4 (Quelle)",
   "Bachermühle Q5 (Quelle)",
   "Bacherwald untere Q6 (Quelle)",
   "Bacherkreuz Q8 (Quelle)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_171.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2013"
 },
 "021076": {
  "code": "WSGA/119",
  "label": "WSGA/119 „QUELLEN“",
  "plain": "QUELLEN",
  "srcs": [
   "Quelle Vettori",
   "Quelle Barbi 2",
   "Quelle Barbi 3",
   "Quelle Barbi 4"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_119.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2009"
 },
 "021079": {
  "code": "WSGA/362",
  "label": "WSGA/362 „JENESIER JÖCHL“",
  "plain": "JENESIER JÖCHL",
  "srcs": [
   "Quelle JenesierJöchl untere",
   "Quelle JenesierJöchl mittlere",
   "Quellen JenesierJöchl obere"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_362.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2021"
 },
 "021080": {
  "code": "WSGA/225",
  "label": "WSGA/225 „PFISTRAD“",
  "plain": "PFISTRAD",
  "srcs": [
   "Pfistrad untere (Quelle)",
   "Pfistrad obere (Quelle)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_225.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2012"
 },
 "021081": {
  "code": "WSGA/130",
  "label": "WSGA/130 „SPARBER-ENGLWEITE“",
  "plain": "SPARBER-ENGLWEITE",
  "srcs": [
   "Quellen Sparber 1 - 11",
   "Quellen Englweite 1 - 4"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_130.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2012"
 },
 "021082": {
  "code": "WSG/828",
  "label": "WSG/828 „Dl Tedesc“",
  "plain": "Dl Tedesc",
  "srcs": [
   "dl Tedesc (Quelle)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wg_828.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "undated"
 },
 "021083": {
  "code": "WSGA/433",
  "label": "WSGA/433 „TIEFBRUNNEN LENZER WIESE“",
  "plain": "TIEFBRUNNEN LENZER WIESE",
  "srcs": [
   "Lenzer Wiese (Tiefbrunnen)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_433.pdf",
  "what": "deep wells (Tiefbrunnen/Pozzo)",
  "year": "2013"
 },
 "021085": {
  "code": "WSGA/347",
  "label": "WSGA/347 „LAGUSTEL“",
  "plain": "LAGUSTEL",
  "srcs": [
   "Lagustel obere (Quelle)",
   "Lagustel untere (Quelle)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_347.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2013"
 },
 "021086": {
  "code": "WSGA/666",
  "label": "WSGA/666 „KALKWALDQUELLEN“",
  "plain": "KALKWALDQUELLEN",
  "srcs": [
   "Kalkwald 1 (Quelle)",
   "Kalkwald 2 (Quelle)",
   "Kalkwald 3 (Quelle)",
   "Kalkwald 4 (Quelle)",
   "Kalkwald 5 (Quelle)",
   "Kalkwald 6 (Quelle)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_666.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2013"
 },
 "021087": {
  "code": "WSGA/245",
  "label": "WSGA/245 „STREITWEIDEQUELLEN“",
  "plain": "STREITWEIDEQUELLEN",
  "srcs": [
   "Quelle Streitweide 1",
   "Quelle Streitweide 2",
   "Quelle Streitweide 3"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_245.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2008"
 },
 "021088": {
  "code": "WSGA/376",
  "label": "WSGA/376 „HANSKOFLPFARRA“",
  "plain": "HANSKOFLPFARRA",
  "srcs": [
   "Hanskoflpfarra rechte (Quelle)",
   "Hanskoflpfarra linke (Quelle)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_376.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2016"
 },
 "021089": {
  "code": "WSGA/438",
  "label": "WSGA/438 „QUELLE D PLAN DE GRALBA“",
  "plain": "QUELLE D PLAN DE GRALBA",
  "srcs": [
   "Quelle Plan de Gralba"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_438.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2011"
 },
 "021091": {
  "code": "WSGA/598",
  "label": "WSGA/598 „QUELLEN PENAUD“",
  "plain": "QUELLEN PENAUD",
  "srcs": [
   "Quelle Penaud obere",
   "Quelle Penaud mittlere",
   "Quelle Penaud untere"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_598.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2010"
 },
 "021092": {
  "code": "WSGA/410",
  "label": "WSGA/410 „WADL AUSSERBERG“",
  "plain": "WADL AUSSERBERG",
  "srcs": [
   "Wadl 1 (Quelle)",
   "Wadl 2 (Quelle)",
   "Wadl 3 (Quelle)",
   "Wadl 4 (Quelle)",
   "Wadl 5 (Quelle)",
   "Wadl 6 (Quelle)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_410.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2012"
 },
 "021093": {
  "code": "WSGA/143",
  "label": "WSGA/143 „QUELLE SCHUPFER“",
  "plain": "QUELLE SCHUPFER",
  "srcs": [
   "Schupfer (Quelle)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_143.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2012"
 },
 "021095": {
  "code": "WSGA/216",
  "label": "WSGA/216 „TRAMENTANQUELLEN“",
  "plain": "TRAMENTANQUELLEN",
  "srcs": [
   "Quelle Tramentan 1",
   "Quelle Tramentan 2",
   "Quelle Tramentan 3",
   "Quelle Tramentan 4",
   "Quelle Tramentan 5",
   "Quelle Tramentan 6"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_216.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2011"
 },
 "021096": {
  "code": "WSGA/489",
  "label": "WSGA/489 „WINNEBACH“",
  "plain": "WINNEBACH",
  "srcs": [
   "Badehüttequelle",
   "Innerer Wegbrunnen",
   "Äußerer Wegbrunnen"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_489.pdf",
  "what": "springs and deep wells",
  "year": "2011"
 },
 "021097": {
  "code": "WSGA/586",
  "label": "WSGA/586 „ROSENGARTENQUELLE“",
  "plain": "ROSENGARTENQUELLE",
  "srcs": [
   "Rosengartenquelle"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_586.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2009"
 },
 "021098": {
  "code": "WSGA/469",
  "label": "WSGA/469 „QUELLE SÖLL“",
  "plain": "QUELLE SÖLL",
  "srcs": [
   "Quelle Söll"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_469.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2008"
 },
 "021099": {
  "code": "WSGA/553",
  "label": "WSGA/553 „GFRILL“",
  "plain": "GFRILL",
  "srcs": [
   "Gfrillquelle 1",
   "Gfrillquelle 2",
   "Gfrillquelle 3",
   "Gfrillquelle 4",
   "Gfrillquelle 6",
   "Gfrillquelle 7",
   "Gfrillquelle 8",
   "Gfrillquelle 9",
   "Gfrillquelle 10 a,b,c,d"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_553.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2008"
 },
 "021100": {
  "code": "WSGA/490",
  "label": "WSGA/490 „Quelle Baumannschwaige“",
  "plain": "Quelle Baumannschwaige",
  "srcs": [
   "Quelle Plafötsch untere",
   "Quelle Plafötsch obere"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_490.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2008"
 },
 "021101": {
  "code": "WSG/513",
  "label": "WSG/513 „QUELLE SCHWARZBACH“",
  "plain": "QUELLE SCHWARZBACH",
  "srcs": [
   "Schwarzbachquelle"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wg_513.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "undated"
 },
 "021102": {
  "code": "WSGA/399",
  "label": "WSGA/399 „Truden“",
  "plain": "Truden",
  "srcs": [
   "Quelle Mühlen I",
   "Quelle Mühlen II",
   "Quelle Mühlen III",
   "Quelle Trudner Mühlen"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_399.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2010"
 },
 "021103": {
  "code": "WSGA/148",
  "label": "WSGA/148 „QUELLE SCHWARZBRUNN“",
  "plain": "QUELLE SCHWARZBRUNN",
  "srcs": [
   "Quelle Schwarzbrunn"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_148.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2008"
 },
 "021104": {
  "code": "WSGA/149",
  "label": "WSGA/149 „FEICHTERBRUNN“",
  "plain": "FEICHTERBRUNN",
  "srcs": [
   "Feichterbrunn Q1 (Quelle)",
   "Feichterbrunn Q2 (Quelle)",
   "Feichterbrunn Q3 (Quelle)",
   "Feichterbrunn Q4 (Quelle)",
   "Feichterbrunn Q5 (Quelle)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_149.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2014"
 },
 "021105": {
  "code": "WSGA/276",
  "label": "WSGA/276 „SCHLOSS“",
  "plain": "SCHLOSS",
  "srcs": [
   "Tiefbrunnen Schloss"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_276.pdf",
  "what": "deep wells (Tiefbrunnen/Pozzo)",
  "year": "2008"
 },
 "021106": {
  "code": "WSGA/251",
  "label": "WSGA/251 „Mineralquelle \"Bad Bergfall\"“",
  "plain": "Mineralquelle \"Bad Bergfall\"",
  "srcs": [
   "Quellen Bielis Q1- Q10",
   "Quellen Pracken Q1- Q2",
   "Quellen Oberegger Q1 –Q2",
   "Quellen Alte Oberegger Q1 – Q3"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_251.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2013"
 },
 "021107": {
  "code": "WSGA/152",
  "label": "WSGA/152 „OBERTULFER“",
  "plain": "OBERTULFER",
  "srcs": [
   "Gallner (Quelle)",
   "Knappe untere (Quelle)",
   "Knappe obere (Quelle)",
   "Reitermoos (Quelle)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_152.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2012"
 },
 "021108": {
  "code": "WSGA/239",
  "label": "WSGA/239 „ALTHAUS“",
  "plain": "ALTHAUS",
  "srcs": [
   "Althaus 1, rechte (Quelle)",
   "Althaus 2, linke (Quelle)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_239.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2013"
 },
 "021109": {
  "code": "WSGA/499",
  "label": "WSGA/499 „GSCHWENDTNERBODEN“",
  "plain": "GSCHWENDTNERBODEN",
  "srcs": [
   "Gschwendtnerboden 1 (Quelle)",
   "Gschwendtnerboden 2 (Quelle)",
   "Gschwendtnerboden 3 (Quelle)",
   "Gschwendtnerboden 4 (Quelle)",
   "Gschwendtnerboden 5 (Quelle)",
   "Gschwendtnerboden 6 (Quelle)",
   "Gschwendtnerboden 7 (Quelle)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_499.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2012"
 },
 "021110": {
  "code": "WSGA/769",
  "label": "WSGA/769 „SANDBACH - SCHEIDER“",
  "plain": "SANDBACH - SCHEIDER",
  "srcs": [
   "Sandbach (Quelle)",
   "Schneider 1 (Quelle)",
   "Schneider 2 (Quelle)",
   "Schneider 3 (Quelle)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_769.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2012"
 },
 "021111": {
  "code": "WSGA/460",
  "label": "WSGA/460 „QUELLEN NOCKBACH“",
  "plain": "QUELLEN NOCKBACH",
  "srcs": [
   "Nockbach 1 (Quelle)",
   "Nockbach 2 (Quelle)",
   "Nockbach 3 (Quelle)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_460.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2012"
 },
 "021112": {
  "code": "WSGA/333",
  "label": "WSGA/333 „LARCHWALD“",
  "plain": "LARCHWALD",
  "srcs": [
   "Quelle Larchwald 1",
   "Quelle Larchwald 2",
   "Quelle Larchwald 3",
   "Quelle Larchwald 4"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_333.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2009"
 },
 "021114": {
  "code": "WSGA/281",
  "label": "WSGA/281 „QUELLEN FROIE“",
  "plain": "QUELLEN FROIE",
  "srcs": [
   "Quellen Tote Froie 0,1,2,3",
   "Quelle Große Froie",
   "Quellen Große Froie 0,1,2,3"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_281.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2012"
 },
 "021115": {
  "code": "WSGA/202",
  "label": "WSGA/202 „KALTES WASSER“",
  "plain": "KALTES WASSER",
  "srcs": [
   "Kaltes Wasser (Quelle)",
   "Rungges I (Quelle)",
   "Rungges II (Quelle)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_202.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2013"
 },
 "021116": {
  "code": "WSGA/722",
  "label": "WSGA/722 „LATZFONS“",
  "plain": "LATZFONS",
  "srcs": [
   "Lasaun untere (Quelle)",
   "Lasaun obere (Quelle)",
   "Moosmaier (Quelle)",
   "Weinbrenner (Quelle)",
   "Blabach 2 (Quelle)",
   "Blabach 1 (Quelle)"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_722.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2012"
 },
 "021117": {
  "code": "WSGA/439",
  "label": "WSGA/439 „RÜ DE LA GANA“",
  "plain": "RÜ DE LA GANA",
  "srcs": [
   "Quelle Rü de la Gana 1",
   "Quelle Rü de la Gana 2",
   "Quelle Rü de la Gana 3",
   "Quelle Rü de la Gana 4",
   "Quelle Rü de la Gana 5",
   "Quelle Rü de la Gana 6",
   "Quelle Rü de la Gana 7",
   "Quelle Rü de la Gana 8",
   "Quelle Rü de la Gana 9"
  ],
  "url": "https://static.provinz.bz.it/ambiente-umwelt/water/protection_areas/wa_439.pdf",
  "what": "springs (Quelle/Sorgente)",
  "year": "2009"
 }
}

OVERRIDE = {
    # Bozen: the plan describes the capital's own well field; its protection plans cover single
    # springs (Grifo, Ranigolo) and would misrepresent the city.
    "021008": dict(
        name="Autonome Provinz Bozen - Suedtirol: Gesamtplan fuer die Nutzung der oeffentlichen "
             "Gewaesser, Teil 1 (D.P.R. 22.06.2017), Kap. 7.1 Trinkwassernutzung",
        url=PLAN_URL, year="2017", conf="medium",
        ev=("The provincial water use plan says of the capital: \"In der Stadt Bozen wird das Trinkwasser "
            "aus jenen Grundwasserkörpern entnommen, die entlang der Flussläufe des Eisack und der Etsch "
            "liegen ... Aus dem Grundwasser der Stadt werden jährlich an 14 Brunnen ca. 17 Millionen m³ "
            "Wasser entnommen\" (in Bozen the drinking water is taken from the aquifers along the Eisack and "
            "Adige; about 17 million m³ a year are drawn from the city's groundwater at 14 wells), and "
            "\"Der Wasserbedarf von Bozen und Leifers wird vor allem von Brunnen gedeckt\" (Bozen's and "
            "Leifers' demand is covered mainly by wells). Wells are groundwater."),
        note=("comune-level statement inside the province-wide plan. The protection-area register lists the "
              "city's well fields (Tiefbrunnen Alessandria, Parma, Petrarca, Aeroporto, Flughafen) and two "
              "springs (Grifo, Ranigolo); the plan's own figures put the supply on the well field.")),
    "021040": dict(
        name=PLAN_NAME, url=PLAN_URL, year="2017", conf="medium",
        ev=("The provincial water use plan says \"Der Wasserbedarf von Bozen und Leifers wird vor allem von "
            "Brunnen gedeckt\" (the demand of Bozen and Leifers is covered mainly by wells). The provincial "
            "protection-area register for Leifers names a deep well (Tiefbrunnen Marconi). Wells are groundwater."),
        note="comune-level statement inside the province-wide plan; 'vor allem' (mainly) is a majority statement."),
    "021051": dict(
        name="Stadtwerke Meran AG: Wasserversorgung",
        url="https://swmeran.it/de/dienstleistungen/wasserversorgung/", year="undated", conf="medium",
        ev=("The municipal utility states that the city \"bezieht ihr Wasser hauptsächlich aus den umliegenden "
            "Bergen\" and that \"Das Meraner Trinkwasser stammt aus 24 verschiedenen Quellen\"; the deep wells "
            "are used only \"In Ausnahmefällen oder bei Knappheit des Quellwassers\" (in exceptional cases or "
            "when spring water is scarce). The provincial water plan likewise says Meran is supplied from large "
            "springs, with wells only supplementary. Springs are groundwater."),
        note=("utility-level: the statement is about the city's own supply, which the Stadtwerke Meran runs. "
              "Meran also has six deep wells and the utility's 2022 interview puts them at no more than 4% of "
              "the annual demand.")),
    "021011": dict(
        name=PLAN_NAME, url=PLAN_URL, year="2017", conf="medium",
        ev=("The provincial water use plan says \"Die Städte Meran, Bruneck und Brixen werden hingegen von großen "
            "Quellen versorgt, Brunnen kommen hier nur ergänzend zum Einsatz\" (Meran, Bruneck and Brixen are "
            "supplied from large springs, wells are used only as a supplement). Springs are groundwater."),
        note=("comune-level statement inside the province-wide plan. The register's Brixen plans are individual "
              "spring supplies (Oberkarnol, Plose-Palmschoss, Mellaun) plus a deep well at Milland.")),
    "021013": dict(
        name="Stadtgemeinde Bruneck: Pressemitteilung 'Klares Gut - kostbar und nachhaltig' (29.05.2025)",
        url=("https://www.gemeinde.bruneck.bz.it/de/Neuigkeiten/Pressemitteilungen/"
             "Klares_Gut_kostbar_und_nachhaltig_Brunecks_Trinkwasser_im_Rampenlicht_1"),
        year="2025", conf="medium",
        ev=("Reporting the city utility's presentation, the municipality writes: \"Bruneck wird komplett mit "
            "Quellwasser versorgt, Tiefbrunnen werden nur im Notfall genutzt. ... Das Wasser stammt aus mehreren "
            "Quellen, z. B. der Steinwiesenquelle und Quellen am Kronplatz\" (Bruneck is supplied entirely with "
            "spring water, deep wells are used only in an emergency; the water comes from several springs, e.g. "
            "the Steinwiesen spring and springs on the Kronplatz). Springs are groundwater."),
        note="utility-level: Stadtwerke Bruneck runs the city's supply."),
}

# Comuni whose protection plans that the register assigns to them belong to a neighbouring
# comune's supply (the spring itself lies in this comune but feeds another one), or are a mineral
# spring rather than a drinking-water supply. These fall back to the province-wide statement.
FALLBACK = {"021064", "021085", "021103", "021106", "021116"}


def main():
    import pandas as pd

    m = pd.read_csv(BASE / "municipalities.csv", dtype={"LAU_ID": str, "POP_2021": float})
    rows = []
    for _, r in m.iterrows():
        lid = r["LAU_ID"]
        base = dict(country="IT", lau_id=lid, municipality=r["LAU_NAME"], population=r["POP_2021"],
                    current_category="", current_value_type="")
        if lid in OVERRIDE:
            o = OVERRIDE[lid]
            base.update(found_category="Groundwater", confidence=o["conf"], evidence=o["ev"],
                        source_name=o["name"], source_url=o["url"], year=o["year"],
                        status="found", notes=o["note"])
        elif lid in EV and lid not in FALLBACK:
            e = EV[lid]
            shown = "; ".join(e["srcs"][:6]) + (" ..." if len(e["srcs"]) > 6 else "")
            base.update(
                found_category="Groundwater", confidence="medium",
                evidence=("The provincial drinking-water protection plan for the %s supply lists its "
                          "drinking-water sources (Trinkwasserbezugsquellen) as %s: \"%s\". Springs and deep "
                          "wells both draw groundwater, so the supply is groundwater."
                          % (e["label"], e["what"], shown)),
                source_name="Autonome Provinz Bozen - Suedtirol, Landesagentur fuer Umwelt: "
                            "Trinkwasserschutzplan " + e["label"],
                source_url=e["url"], year=e["year"], status="found",
                notes=("abstraction-site level: the plan covers one of the public drinking-water supplies of the "
                       "comune (its protection areas lie in this comune), not necessarily every supply of it. The "
                       "provincial water plan adds that localities other than Bozen, Leifers, Meran, Bruneck and "
                       "Brixen are supplied almost exclusively from springs."))
        else:
            base.update(
                found_category="Groundwater", confidence="low",
                evidence=("The provincial water use plan states: \"Die Trinkwasserversorgung Südtirols erfolgt über "
                          "mehr als 500 öffentliche Wasserleitungen, welche von ca. 2000 Quellen und ca. 50 Brunnen "
                          "gespeist werden ... Die restlichen Ortschaften des Landes werden fast ausschließlich von "
                          "Quellen gespeist, welche sich im Normalfall auf Gemeindegebiet befinden.\" (more than 500 "
                          "public mains fed by about 2,000 springs and about 50 wells; the remaining localities are "
                          "supplied almost exclusively from springs, normally inside the municipality). Springs are "
                          "groundwater."),
                source_name=PLAN_NAME, source_url=PLAN_URL, year="2017", status="found", notes=PLAN_NOTE)
        rows.append(base)

    rows.sort(key=lambda d: d["lau_id"])
    cols = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
            "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status", "notes"]
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} rows -> {OUT}")


if __name__ == "__main__":
    main()
