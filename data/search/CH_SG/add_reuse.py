#!/usr/bin/env python3
"""Append the reuse-term rows of the St. Gallen sources to data/search/CH/reuse.csv.

    python data/search/CH_SG/add_reuse.py

Appends only rows whose source_name is not yet in the file; existing rows are never touched.
"""
import csv
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "CH" / "reuse.csv"
COLS = ["source_name", "terms_url", "reuse", "licence", "quote", "checked", "notes"]
D = "2026-12-10"

TRINK = ("https://trinkwasser.ch/impressum", "not allowed", "",
         "Where not otherwise noted in the legend, the copyright in the published images lies with the SVGW or was "
         "licensed for publication on this website. All further rights are reserved. [Urheberrechte … Alle weiteren "
         "Rechte bleiben vorbehalten.]",
         "site Impressum; the supplier entries themselves are entered by the utilities")

ROWS = [
    ("trinkwasser.ch (SVGW)",) + TRINK,
    ("trinkwasser.ch — Gemeindeverwaltung Widnau, Wasserversorgung",) + TRINK,
    ("trinkwasser.ch — Wasserkorporation Zuzwil",) + TRINK,
    ("trinkwasser.ch — Wasserversorgung Rebstein",) + TRINK,
    ("trinkwasser.ch — Wasserversorgung Andwil-Arnegg",) + TRINK,
    ("trinkwasser.ch — Wasserversorgung Marbach SG",) + TRINK,
    ("trinkwasser.ch — Eichberg",) + TRINK,
    ("trinkwasser.ch — Wasserkorporation Waldkirch",) + TRINK,
    ("Wasserkorporation Wittenbach — Wasser", "https://wasser-wittenbach.ch/impressum/", "not stated", "", "",
     D, "Impressum opened; it carries the address and no copyright or licence statement"),
    ("Werke Diepoldsau — Wasserversorgung", "https://www.werke-diepoldsau.ch/services/impressum.html/163",
     "not allowed", "",
     "The copyright and all other rights in the contents, images, photos and other files on the website belong "
     "exclusively to the Gemeindewerke Diepoldsau … written consent must be obtained in advance for any reproduction. "
     "[Die Urheber- und alle anderen Rechte … gehören ausschliesslich der Gemeindewerke Diepoldsau …]",
     D, "Impressum"),
    ("Wasser- und Elektrizitätswerk Walenstadt (WEW) — Wasser", "https://www.ew-walenstadt.ch/impressum.html",
     "not stated", "", "", D, "Impressum opened; address and liability text only, no copyright or licence statement"),
    ("Technische Betriebe Grabs — Wasserqualität", "https://www.tbgrabs.ch/Impressum", "not allowed", "",
     "The copyright in all contents of this website lies with Technische Betriebe Grabs. [Das Copyright für sämtliche "
     "Inhalte dieser Website liegt bei Technische Betriebe Grabs]", D, "Impressum"),
    ("Wasserwerk Mittelrheintal (WMR)", "https://wasserwerk-mittelrheintal.ch/impressum", "not stated", "", "",
     D, "Impressum opened; liability disclaimer and address only, no copyright or licence statement"),
    ("Gemeinde Sargans — Wasserversorgung", "https://www.sargans.ch/impressum", "not allowed", "",
     "The copyright and all other rights in these contents, images, photos and other files remain exclusively with "
     "us or the rights holders expressly named; written consent must be obtained in advance for any reproduction. "
     "[Für die Reproduktion jeglicher Elemente ist die schriftliche Zustimmung der Urheberrechtsträger im Voraus "
     "einzuholen.]", D, "Impressum; read through a text reader because www.sargans.ch does not answer this machine"),
    ("Technische Betriebe Wil (TBW) — Wasser", "", "not checked", "", "",
     D, "the site blocks non-Swiss IPs (IP2Location country blocker), so its Impressum could not be opened; the "
        "wording was read on a Wayback snapshot"),
    ("RWSG — Regionale Wasserversorgung St. Gallen AG, Geschäftsbericht 2025", "https://rwsg.ch/impressum",
     "not stated", "", "", D, "Impressum opened (address only); the annual report carries no licence statement"),
    ("Gemeinde Neckertal — Wasserversorgung", "https://www.neckertal.ch/de/Impressum-&-Rechtshinweise",
     "not stated", "", "", D, "the page is a data-protection notice; no copyright or licence statement found"),
    ("Gemeinde Steinach — Wasserversorgung", "https://steinach.ch/impressum/", "not allowed", "",
     "The copyright and all other rights in contents, images, photos or other files on the website belong "
     "exclusively to the Gemeinde Steinach … written consent must be obtained in advance for any reproduction. "
     "[Für die Reproduktion jeglicher Elemente ist die schriftliche Zustimmung der Urheberrechtsträger im Voraus "
     "einzuholen.]", D, "Impressum"),
    ("Gemeinde St. Margrethen — website", "", "not checked", "", "",
     D, "no Impressum page found under /impressum or /impressum.html (both 404)"),
    ("Kanton St. Gallen (sg.ch)", "https://www.sg.ch/f/impressum.html", "not allowed", "",
     "We or our licensors hold the copyright in the website and in the texts, images and other contents provided on "
     "it … apart from such statutory limits and exceptions you may use the contents only with the consent of the "
     "respective rights holder. [Wir oder unsere Lizenzgeber halten die Urheberrechte … nur mit Zustimmung des "
     "jeweiligen Rechteinhabers verwenden.]", D, "Impressum und rechtliche Hinweise"),
    ("Kanton St. Gallen — open data portal (daten.sg.ch)", "", "not checked", "", "",
     D, "the portal footer links Nutzungs- und Geschäftsbedingungen; the page was not located in the time box"),
]


def main():
    rows = list(csv.reader(OUT.open(encoding="utf-8")))
    have = {r[0] for r in rows[1:]}
    new = [r for r in ROWS if r[0] not in have]
    with OUT.open("a", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        for r in new:
            w.writerow(r)
    print(f"appended {len(new)} rows to {OUT} (skipped {len(ROWS) - len(new)} already present)")


if __name__ == "__main__":
    main()
