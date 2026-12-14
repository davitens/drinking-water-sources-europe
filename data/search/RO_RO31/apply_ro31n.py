"""Fourteenth follow-up pass (ro31n): the last rows of RO31 (Sud-Muntenia).

Sources read in this pass (each opened and read):

  * Comuna Răsmirești, «Raport de mediu» al actualizării Planului urbanistic general
    (2019), published in the ANMAP document store by the Direcția Județeană de Mediu
    Teleorman. Its chapter «2.1. Starea factorilor de mediu / 2.1.1. Apa» states that
    the commune has no centralised drinking-water supply and that households use dug
    wells in the phreatic aquifer. The PDF is a 179-page scan; the water chapter was
    read from an OCR text layer (Romanian diacritics restored in the quote).
  * The Giurgiu regional-project RIM (April 2025), Tabel nr. 30 «Captarile de apa de
    adancime si de suprafata din aria proiectului (existente si o sursa reabilitata)»,
    re-read for the 16 Giurgiu gaps: it lists the existing sources of only the five
    zonal systems (Giurgiu, Izvoarele, Crevedia Mare, Cosoba/Arcuda, Mihăilești), and
    states that the 15 systems on the Giurgiu–Hotarele adduction (Daia, Călugăreni,
    Singureni, Valea Dragului …) are to be connected to the Balanoaia source. A
    proposed connection is not an existing source, so none of the 16 is typed here.
  * The DSP Teleorman INSP reporting workbooks 2021–2025 (`10_ZAP` in the 2025
    workbook): they map every zone code to its localities but carry no source column.
    None of the 16 Teleorman gaps appears in them.
  * The 2019 PUG environmental report of Răsmirești (above), found through the DJM
    Teleorman posts index (`/wp-json/wp/v2/posts?search=PUG <commune>`).
  * The DJM Ialomița 2026 scans, OCRed: Bărbulești's «Realizare rețele edilitare» says
    «in prezent, in comuna Barbulesti nu exista sistem centralizat de alimentare cu
    apa» and that the future network «nu va avea sursa de apa proprie» (to be fed from
    Ecoaqua Urziceni); Andrășești's DEI is a photovoltaic plant; Ciocârlia's is a
    two-page decision; Platonești's memorandum is a compost platform. No new source.
  * Comuna Smârdioasa's own site (5 March 2026): the execution contract for the
    water/sewerage network was signed, works to be completed in 18 months. A project
    under construction, no intake named.

Every entry is keyed by lau_id and never overwrites an existing `found` row.
Run: python3 data/search/RO_RO31/apply_ro31n.py
"""
import csv

CSV = "data/search/RO_RO31.csv"

RASMIRESTI_PUG = ("Comuna Răsmirești, «Raport de mediu» al actualizării Planului "
                  "urbanistic general (2019), published by Direcția Județeană de Mediu "
                  "Teleorman")
URL_RASMIRESTI_PUG = ("https://djmtr.anmap.gov.ro/documents/27905/42950731/"
                      "RM+la+PUG+R%C4%83smire%C8%99ti.pdf")


def row(lau, cat, conf, ev, notes, src, url, year, status="found", wb=""):
    return dict(lau_id=lau, cat=cat, conf=conf, ev=ev, notes=notes, src=src, url=url,
                year=year, status=status, wb=wb)


ROWS = [
    # ===== Teleorman: PUG environmental report — no centralised system, household wells =====
    row("153909", "Groundwater", "medium",
        "The water chapter of the commune's PUG environmental report reads: «Comuna "
        "Răsmirești nu beneficiază de alimentare cu apă potabilă în sistem centralizat. "
        "Gospodăriile utilizează sisteme individuale de alimentare cu apă. Aceste sisteme "
        "individuale (surse proprii) sunt constituite în principal din fântâni/ puțuri "
        "săpate în acviferul freatic (de mică adâncime)» — the commune has no centralised "
        "supply; households draw their water from dug wells and hand-dug boreholes in the "
        "phreatic aquifer. Individual wells = Groundwater.",
        "Replaces a time-box gap. Same rule already applied to Bujoreni (Teleorman), "
        "Singureni (Giurgiu) and the twelve Prahova UATs «aprovizionate exclusiv din surse "
        "locale»: a commune whose only drinking-water source is individual wells is a "
        "groundwater row. The same report proposes a future centralised system, so a later "
        "document may supersede it. The PDF is a 179-page scan; the water chapter was read "
        "from an OCR text layer and the diacritics of the quote were restored. It is "
        "medium, not high, for the same reason as Bujoreni: the source is an environmental "
        "report, not the operator's register.",
        RASMIRESTI_PUG, URL_RASMIRESTI_PUG, "2019"),
]

# Gaps whose notes are replaced: a documented search instead of the time-box label.
NOTES_REPLACE = {
    # Smârdioasa (Teleorman)
    "154380":
        "Documented search, still a gap: on 5 March 2026 the commune announced that it "
        "had signed «contractul de execuție lucrări pentru rețeaua de apă și canalizare» "
        "and that «Ne propunem finalizarea proiectului în termen de 18 luni» "
        "(https://primariasmadioasa.ro/2026/03/05/%f0%9f%93%a2-anunt-investitie-apa-si-"
        "canalizare/). The announcement proves the investment but names no intake, and a "
        "network under construction is not an existing source; the 2023 county master "
        "plan's file for the same investment is likewise a project.",
}


def main():
    with open(CSV, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fields = reader.fieldnames
        rows = list(reader)
    index = {r["lau_id"]: r for r in rows}
    changed, skipped, noted = [], [], []
    for spec in ROWS:
        r = index.get(spec["lau_id"])
        if r is None:
            skipped.append((spec["lau_id"], "no such lau_id"))
            continue
        if r["status"] == "found":
            skipped.append((r["municipality"], "already found"))
            continue
        r["found_category"] = spec["cat"] or ""
        r["confidence"] = spec["conf"]
        r["evidence"] = spec["ev"]
        r["source_name"] = spec["src"]
        r["source_url"] = spec["url"]
        r["year"] = spec["year"]
        r["status"] = spec["status"]
        r["notes"] = spec["notes"]
        r["water_body"] = spec["wb"]
        r["water_body_lat"] = ""
        r["water_body_lon"] = ""
        changed.append((r["municipality"], r["population"], spec["status"]))
    for lau, note in NOTES_REPLACE.items():
        r = index.get(lau)
        if r is None or r["status"] == "found":
            skipped.append((lau, "no such lau_id or already found"))
            continue
        if note.strip() == (r["notes"] or "").strip():
            skipped.append((r["municipality"], "note already there"))
            continue
        r["notes"] = note
        noted.append(r["municipality"])
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print("changed:", len(changed))
    tot = 0
    for name, pop, status in changed:
        print("  ", name, pop, status)
        tot += int(float(pop or 0))
    print("people:", tot)
    print("notes replaced:", noted)
    print("skipped:", skipped)


if __name__ == "__main__":
    main()
