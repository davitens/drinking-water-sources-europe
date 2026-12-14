"""Fifteenth follow-up pass (ro31o): the last 57 non-`found` rows of RO31 (Sud-Muntenia).

This pass read no new per-commune source that types a municipality, and it adds no `found` row.
What it did was open the document families the earlier passes had not opened, one per county, and
record them in `data/search/RO/leads.md`:

  * DSP Giurgiu — «Plan de siguranță a apei 2023» (APA SERVICE S.A. Giurgiu), the only water
    document on the directorate's new site. It covers Giurgiu and Slobozia, both already typed.
  * DSP Ialomița — the «Calitatea apei» page does carry the 2014–2025 report files (the earlier
    «links injected by a script» verdict was wrong); the 2024 edition names one zone per
    non-compliant locality with «Sursa de apă: profunzime», and none of the ten Ialomița
    documented negatives has a zone.
  * DSP Argeș — the new Nuxt site publishes no county drinking-water report.
  * DJM Dâmbovița — «Starea mediului în județul Dâmbovița» 2011–2024; chapter II «Apa» is the
    national synthesis, with no per-commune supply table.
  * Consiliul Județean Giurgiu — the integrated territorial strategy 2024–2034, whose Tabel 60
    splits the underground resource by the five zonal systems only.
  * DJM Ialomița — the 2026 «Decizia etapei de încadrare» for Ciocârlia's water network. It states
    the source of the system being built (two 65 m boreholes at Ciocârlia, one at Cotorca) but it
    is an investment under construction, so it documents the row without typing it.
  * Consiliul Județean Ialomița — «Memoriu PATJ Ialomița» (2025); Consiliul Județean Teleorman —
    «Analiza stării economice, sociale și de mediu» (2021); Hidro Prahova — the monthly water
    analysis bulletins. None names a commune's intake.
  * The national urbanism-document register (datelocale.mdlpa.ro) answers HTTP 500 on all three
    register pages, so the commune PUGs of the gap communes could not be opened there.

Every entry is keyed by lau_id, and the script never overwrites an existing `found` row.
Run: python3 data/search/RO_RO31/apply_ro31o.py
"""
import csv

CSV = "data/search/RO_RO31.csv"

CIOCARLIA_DEC = (
    "Direcția Județeană de Mediu Ialomița (ANMAP), «Decizia etapei de încadrare» (draft) pentru "
    "«Rețea de alimentare cu apă potabilă în com. Ciocârlia, jud. Ialomița» (2026)")
URL_CIOCARLIA_DEC = (
    "https://djmil.anmap.gov.ro/wp-content/uploads/sites/41/2026/03/"
    "IL-2026-DECIZIE-ETAPA-DE-INCADARE-DRAFT-COM.CIOCARLIA.pdf")

# Notes replaced, keyed by lau_id. None of these rows is `found`, so no value changes; only the
# record of what was searched is sharpened.
NOTES_REPLACE = {
    # Ciocârlia (Ialomița): the 2023 master plan said «no system and no works under way». The 2026
    # screening decision shows the network is now designed, with its own boreholes. A project is
    # not an existing source, so the row stays `no source found`.
    "100709": (
        "Documented negative: the 2023 county master plan says the commune has neither a system "
        "nor works under way, so there is no public intake to name. The 2026 screening decision of "
        "the Direcția Județeană de Mediu Ialomița for «Rețea de alimentare cu apă potabilă în com. "
        "Ciocârlia» (filed 13.12.2023, completed 22.01.2026, water-management endorsement "
        "«avizul de Gospodarire a Apelor nr.7/26.02.2026») shows the network the county is now "
        "building: «LOCALITATEA CIOCÂRLIA — Sursa de apă: captarea apei subterane, cantonată în "
        "acviferele freatic și de mică adâncime, executându-se 2 foraje (F1 si F2) cu adâncimea de "
        "65.00 m» (15,676 m of network, 317 connections) and «LOCALITATEA COTORCA — … 1 foraj F3 cu "
        "adâncimea de 65.00 m». The decision names the source of an investment, not of a working "
        "system («In cadrul prezentei investitii se proiecteaza urmatoarele foraje noi»), so the "
        "commune still has no published intake; the row stays a documented negative rather than a "
        "`found` row. URL: " + URL_CIOCARLIA_DEC),
}


def main():
    with open(CSV, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fields = reader.fieldnames
        rows = list(reader)
    index = {r["lau_id"]: r for r in rows}
    noted, skipped = [], []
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
    print("notes replaced:", noted)
    print("skipped:", skipped)


if __name__ == "__main__":
    main()
