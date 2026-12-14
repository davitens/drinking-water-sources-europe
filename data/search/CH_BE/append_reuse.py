#!/usr/bin/env python3
"""Append the reuse rows of the second Bern pass to data/search/CH/reuse.csv.

One row per source_name used by the new CH_BE rows (the validator warns about any source name the
reuse table does not know).  The verdicts rest on the terms pages opened on 2026-12-14:

  * trinkwasser.ch supply-area pages -> the site Impressum (already recorded for other cantons);
  * municipal pages whose Impressum carries a copyright/reservation clause -> not allowed, quoted;
  * municipal pages whose Impressum opened but carries no such clause -> not stated;
  * sites where no Impressum could be opened (404 or no footer link) -> not checked, note says so.

Run from anywhere: python3 append_reuse.py
"""
import csv
from pathlib import Path

REUSE = Path(__file__).resolve().parents[1] / "CH" / "reuse.csv"
TW_QUOTE = ("Unter der Voraussetzung einer korrekten Quellenangabe sind das Zitieren der Dokumente und "
            "Website sowie das Setzen von Links erlaubt.")  # [quoting allowed with correct attribution]

TW_AREAS = [
    ("Emmental Trinkwasser", "788/emmental-trinkwasser/3255/emmental-trinkwasser"),
    ("Seeland / SWG Worben", "804/seelandische-wasserversorgung-swg/3327/seeland-swg-worben"),
    ("WUL: Obere Druckzone", "732/gemeindeverband-wasserversorgung-untere-langete-wul/3330/wul-obere-druckzone"),
    ("WUL: Untere Druckzone", "732/gemeindeverband-wasserversorgung-untere-langete-wul/3333/wul-untere-druckzone"),
    ("WUL: Mittlere Druckzone Roggwil-Wynau", "732/gemeindeverband-wasserversorgung-untere-langete-wul/3332/wul-mittlere-druckzone-roggwil-wynau"),
    ("Aarberg", "706/evolon-ag/2876/aarberg"),
    ("Lyss", "706/evolon-ag/2381/lyss"),
    ("Laupen und Anschlussgemeinden", "1122/wasserversorgung-laupen-be/3757/laupen-und-anschlussgemeinden"),
    ("WV Zulgtal Reservoir Farnere & Flue", "1084/gemeindeverband-wv-zulgtal/3140/wv-zulgtal-reservoir-farnere-flue-gemeinde-buchholterberg-wachseldorn"),
]
TW_SUPPLIER = {
    "Emmental Trinkwasser": "Emmental Trinkwasser",
    "Seeland / SWG Worben": "Seeländische Wasserversorgung SWG",
    "WUL: Obere Druckzone": "Gemeindeverband Wasserversorgung untere Langete (WUL)",
    "WUL: Untere Druckzone": "Gemeindeverband Wasserversorgung untere Langete (WUL)",
    "WUL: Mittlere Druckzone Roggwil-Wynau": "Gemeindeverband Wasserversorgung untere Langete (WUL)",
    "Aarberg": "Evolon AG",
    "Lyss": "Evolon AG",
    "Laupen und Anschlussgemeinden": "Wasserversorgung Laupen BE",
    "WV Zulgtal Reservoir Farnere & Flue": "Gemeindeverband WV Zulgtal",
}

WGB = ["Blumenstein", "Brenzikofen", "Forst-Längenbühl", "Gerzensee", "Gurzelen", "Herbligen", "Jaberg",
       "Kiesen", "Oppligen", "Pohlern", "Seftigen", "Stocken-Höfen", "Thierachern", "Uebeschi",
       "Uetendorf", "Uttigen", "Wattenwil"]

NOT_ALLOWED = {
    "Gemeinde Langnau im Emmental — Bakteriologische und chemische Untersuchungen Trinkwasser, 1. Halbjahr 2026": (
        "https://www.langnau-ie.ch/impressum.html/11",
        "Die Urheber- und alle anderen Rechte an Inhalten, Bildern, Fotos oder anderen Dateien auf der Website "
        "gehören ausschliesslich der Gemeinde Langnau im Emmental oder den speziell genannten Rechtsinhabern. Für "
        "die Reproduktion jeglicher Elemente ist die schriftliche Zustimmung der Urheberrechtsträger im Voraus "
        "einzuholen."),
    "Einwohnergemeinde Wimmis — Wasserversorgung": (
        "https://www.wimmis.ch/services/impressum.html/19",
        "Die Urheber- und alle anderen Rechte an Inhalten, Bildern, Fotos oder anderen Dateien auf der Website "
        "gehören ausschliesslich der Gemeinde Wimmis oder den speziell genannten Rechtsinhabern. Für die "
        "Reproduktion jeglicher Elemente ist die schriftliche Zustimmung der Urheberrechtsträger im Voraus "
        "einzuholen."),
    "Gemeinde Madiswil — Wasserversorgung": (
        "https://www.madiswil.ch/impressum",
        "Die Urheber- und alle anderen Rechte an diesen Inhalten, Bildern, Fotos und anderen Dateien verbleiben "
        "jedoch ausschliesslich bei uns oder den ausdrücklich genannten Rechtsinhabern. … Für die Reproduktion "
        "jeglicher Elemente ist die schriftliche Zustimmung der Urheberrechtsträger im Voraus einzuholen."),
    "Gemeinde Melchnau — Strom, Wasserversorgung, Kabelfernsehen": (
        "https://melchnau.ch/impressum",
        "Das Copyright für sämtliche Inhalte dieser Website liegt bei Gemeinde Melchnau."),
    "Gemeinde Trubschachen — Wasserversorgung": (
        "https://www.trubschachen.ch/impressum",
        "Das Urheberrecht und alle anderen Rechte an den Inhalten, Bildern, Fotos oder sonstigen Dateien auf der "
        "Website gehören ausschliesslich dem Betreiber dieser Website oder den namentlich genannten "
        "Rechteinhabern. Für die Vervielfältigung sämtlicher Dateien muss vorab die schriftliche Zustimmung der "
        "Urheberrechtsinhaber eingeholt werden."),
    "Gemeinde Leissigen — Wasserversorgung": (
        "https://www.leissigen.ch/impressum",
        "Die Inhalte dieser Website sind urheberrechtlich geschützt. Alle Rechte daran behält sich die "
        "Einwohnergemeinde Leissigen vor. … Informationen auf dieser Website … dürfen nicht, sofern nicht "
        "ausdrücklich anders bestimmt, vervielfältigt, transferiert, vertrieben oder gespeichert werden, ohne "
        "schriftliche Genehmigung der Einwohnergemeinde Leissigen."),
    "Wasserversorgung Oenz — Wasserqualität": (
        "http://www.wasserversorgung-oenz.ch/Impressum.htm",
        "Das Copyright für sämtliche Inhalte dieser Website liegt bei Gemeindeverband Wasserversorgung."),
}

NOT_STATED = {
    "Wasserversorgung Brandis AG — Startseite": ("https://www.wvbrandisag.ch/impressum/",
                                                 "Impressum opened; address and liability text only, no copyright or licence statement"),
    "Energie- und Wasserversorgung Oberburg (EWO) — Wasser": ("https://www.ew-o.ch/impressum.html",
                                                              "Impressum opened; address and liability text only, no copyright or licence statement"),
    "Gemeinde Rüeggisberg — Wasser": ("https://www.rueggisberg.ch/de/impressum",
                                      "Impressum opened; address and liability text only, no copyright or licence statement"),
    "Gemeinde Guggisberg — Werkhof, Brunnenmeister, Gemeindeliegenschaften": ("https://www.guggisberg-be.ch/impressum/",
                                                                            "Impressum opened; address and liability text only, no copyright or licence statement"),
    "Gemeinde Eriswil — Wasserversorgung": ("https://www.eriswil.ch/de/impressum/",
                                            "Impressum opened (address and web agency); no copyright or licence statement found"),
    "Gemeinde Trub — Trinkwasserkontrolle": ("https://www.trub.ch/impressum",
                                             "Impressum opened; address and liability text only, no copyright or licence statement"),
    "Gemeinde Burgistein — Wasser": ("https://www.burgistein.ch/de/impressum",
                                     "Impressum opened; address and liability text only, no copyright or licence statement"),
    "Gemeinde Münchenwiler — Trinkwasser": ("https://www.muenchenwiler.ch/impressum",
                                            "Impressum opened; address and liability text only, no copyright or licence statement"),
    "Commune de Tramelan — Eau potable (SDE)": ("https://www.tramelan.ch/impressum",
                                                "Copyright powered by CARPE DIEM Multimédia - IdealPC Sàrl"),
    "TLN Aqua AG — Wasser": ("https://tln-aqua.ch/impressum",
                             "Gemeindeverband Wasserversorgung TLN © | Impressum | Wordpress Webdesign by team8"),
}

NOT_CHECKED = {
    "Wasserversorgungsgenossenschaft Frutigen (WVG) — Wasser": "wvgfrutigen.ch has no Impressum at the usual paths and refuses connections on re-check the same day; terms not reviewed",
    "Services techniques de la Ville de Saint-Imier (STSI) — L'eau potable de Saint-Imier": "no mentions légales / impressum page found at the usual paths on stsi.saint-imier.ch; terms not reviewed",
    "Wasserversorgung Zweisimmen (WVGZ) — Technische Angaben": "wvgz.ch links its Impressum only as a PDF (/wp-content/uploads/Impressum-WVGZ.pdf); not read in the time box",
    "Gemeinde Thörigen — Trinkwasserqualität 2026": "no Impressum or copyright line found at the usual paths on thoerigen.ch; terms not reviewed",
}


def main():
    with REUSE.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
        cols = list(rows[0].keys())
    known = {r["source_name"] for r in rows}
    add = []

    for area, path in TW_AREAS:
        name = f"trinkwasser.ch (SVGW) — supply-area page “{area}” ({TW_SUPPLIER[area]})"
        add.append(dict(source_name=name, terms_url="https://trinkwasser.ch/impressum",
                        reuse="allowed with conditions", licence="",
                        quote=TW_QUOTE + " All further rights are reserved. [Urheberrechte … Alle weiteren Rechte bleiben vorbehalten.]",
                        checked="2026-12-14",
                        notes="Attribution; the reading itself is entered by the supplier. Same Impressum as the "
                              f"other trinkwasser.ch rows; the area page is https://trinkwasser.ch/de/versorger/{path}."))

    for c in WGB:
        add.append(dict(source_name=f"Wasserversorgung Gemeindeverband Blattenheid (WGB) — Information zum Trinkwasser {c}",
                        terms_url="https://www.blattenheid.ch/wasserqualitaet-gemeinden/", reuse="not checked",
                        licence="", quote="", checked="2026-12-14",
                        notes="blattenheid.ch publishes no Impressum at /impressum and the footer links only "
                              "News/Pikett-Team/Geschichte/…/Kontakt/Cookie-Richtlinie; the terms of the .docx "
                              "sheets were therefore not read. They are the municipality's own TBDV Art. 5 notice."))

    for name, (url, quote) in NOT_ALLOWED.items():
        add.append(dict(source_name=name, terms_url=url, reuse="not allowed", licence="", quote=quote,
                        checked="2026-12-14", notes="Impressum; written consent required for any reproduction"))

    for name, (url, quote) in NOT_STATED.items():
        add.append(dict(source_name=name, terms_url=url, reuse="not stated", licence="", quote=quote,
                        checked="2026-12-14", notes="Impressum opened on 2026-12-14; no copyright or reuse licence found"))

    for name, note in NOT_CHECKED.items():
        add.append(dict(source_name=name, terms_url="", reuse="not checked", licence="", quote="",
                        checked="2026-12-14", notes=note))

    new = [r for r in add if r["source_name"] not in known]
    with REUSE.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        for r in new:
            w.writerow(r)
    print(f"{len(new)} rows appended ({len(add) - len(new)} already present)")


if __name__ == "__main__":
    main()
