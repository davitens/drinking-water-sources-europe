"""Ninth follow-up pass (ro31i): the Dâmbovița county feasibility study read for
the communes the earlier passes left as needs-check or gaps, and one Teleorman
commune's water-project memoriu.

Sources used in this pass (each opened and read):
  * «Proiect regional de dezvoltare a infrastructurii de apă și apă uzată din județul
    Dâmbovița, în perioada 2014-2020 — Studiu de fezabilitate», volumul I, capitolul 1
    (Consorțiul TADECO–RSC–FWT), hosted by Primăria Municipiului Târgoviște:
      - §4.1 «Infrastructura de apa din aria proiectului» gives one paragraph per
        supply system with its source («are ca sursa de apa foraje subterane»), and
        names the Galma–Rateiu source as «izvoare si foraje subterane»;
      - the system sheets (§4.1.1) give, per SAA, the «Sursa» cell and the numbers of
        boreholes, and say plainly which communes «nu beneficiaza de sistem de
        alimentare cu apa» and use «fantani individuale de tip rural, de 7-20m
        adancime, ce capteaza apa din stratul freatic de suprafata».
    This resolves the four Dâmbovița `needs check` rows that name only «Galma» in the
    ADI master plan (Moroeni, Buciumeni, Pietroșița, Moțăieni) and Cobia, and types
    five communes the earlier passes had as documented negatives or gaps.
  * Comuna Drăgănești de Vede, «Memoriu de prezentare» for «Extindere rețea alimentare
    cu apa in comuna Draganesti de Vede» (2025), filed with the Direcția Județeană de
    Mediu Teleorman: its «Situația existenta» chapter gives both commune systems and
    their borehole counts.

Every entry is keyed by lau_id and never overwrites an existing `found` row.
Run: python3 data/search/RO_RO31/apply_ro31i.py
"""
import csv

CSV = "data/search/RO_RO31.csv"

DB = ("Consiliul Județean Dâmbovița / Compania de Apă Târgoviște-Dâmbovița, «Proiect regional de "
      "dezvoltare a infrastructurii de apă și apă uzată din județul Dâmbovița, în perioada 2014-2020 "
      "— Studiu de fezabilitate», volumul I, capitolul 1 (Consorțiul TADECO–RSC–FWT)")
DB_URL = ("https://www.pmtgv.ro/MonitorPMT/Hotarari/Anexe%20PDF161221/Anexe%20HCL%20375/Anexa%201/"
          "01.FS_DB_Capitolul%201_rev.9.pdf")

TR_MP = ("Comuna Drăgănești de Vede, «Memoriu de prezentare» for «Extindere rețea alimentare cu apă "
         "în comuna Drăgănești de Vede» (2025), filed with the Direcția Județeană de Mediu Teleorman")
TR_URL = "https://djmtr.anmap.gov.ro/wp-content/uploads/sites/60/2025/10/MP-Draganesti-de-Vede.pdf"

GALMA = ("The study's §4.1 lists the sources of the zonal Pucioasa–Fieni system: «sursa de suprafata - "
         "consta intr-o priza de suprafata din acumularea Pucioasa … izvoare si foraje subterane Galma "
         "si Rateiu. Sursele Galma si Rateiu (situate amonte de comuna Moroeni) au o calitate superioara "
         "a apei … Apa captata nu necesita tratare, ci numai dezinfectie cu doze reduse de clor» — the "
         "Galma–Rateiu source consists of springs and boreholes, and the system sheet of this commune "
         "states «Sursa de apa este asigurata de captarea Galma-Ratei».")


def row(lau, cat, conf, ev, notes):
    return dict(lau_id=lau, cat=cat, conf=conf, ev=ev, src=DB, url=DB_URL, notes=notes)


ROWS = [
    # ===== Dâmbovița: «Galma-Ratei» = springs + boreholes -> needs check resolved =====
    row("68182", "Groundwater", "medium", GALMA,
        "Resolves a `needs check`: the ADI Apa Dâmbovița master plan (2017) named the source only as "
        "«Galma». The county feasibility study calls it «izvoare si foraje subterane Galma si Rateiu» — "
        "springs and boreholes, both groundwater — and its own system sheet (SAA Moroeni) repeats the "
        "capture. The system serves the villages Moroeni, Lunca and Pucheni. Study for the 2014-2020 "
        "programme; the existing situation it describes is the pre-project one."),
    row("68404", "Groundwater", "medium", GALMA,
        "Resolves a `needs check`: the source was known only as «Galma». The study calls the Galma–Rateiu "
        "source «izvoare si foraje subterane» (springs and boreholes) and the SAA Pietroșița sheet says "
        "«Sursa de apa este asigurata de captarea Galma-Ratei». Study for the 2014-2020 programme; the "
        "existing situation it describes is the pre-project one."),
    row("66438", "Groundwater", "medium", GALMA,
        "Resolves a `needs check`: the source was known only as «Galma». The study calls the Galma–Rateiu "
        "source «izvoare si foraje subterane» and the SAA Buciumeni sheet (villages Buciumeni, Dealu Mare, "
        "Valea Leurzii) says «Sursa de apa este asigurata de captarea Galma-Ratei». Study for the "
        "2014-2020 programme; the existing situation it describes is the pre-project one."),
    row("65645", "Groundwater", "medium", GALMA,
        "Resolves a `needs check`: the source was known only as «Galma». The study calls the Galma–Rateiu "
        "source «izvoare si foraje subterane» and the SAA Moțăieni sheet (villages Moțăieni and Cucuteni) "
        "says «Sursa de apa este asigurata de captarea Galma-Ratei». Study for the 2014-2020 programme; "
        "the existing situation it describes is the pre-project one."),
    row("66580", "Groundwater", "high",
        "The system sheet for SAA Cobia gives its source as «Sursa: sursa subterana … Este asigurata de "
        "sursa subterana Hulubesti», and §4.1 adds «Sistemul de alimentare cu apa Cobia este conectat la "
        "sistemul de alimentare cu apa Hulubesti. Sistemul de alimentare cu apa Hulubesti are ca sursa de "
        "apa foraje subterane» — the commune's system is fed from the Hulubești well field (17 boreholes, "
        "7 in service).",
        "Resolves a `needs check` of the eighth pass: the 2026 PUG named the commune's own three 200 m "
        "boreholes and an adduction from Hulubești of unstated kind, so no kind reached a majority. The "
        "county study states that both are subterranean, and ties the Hulubești adduction to «foraje "
        "subterane». Study for the 2014-2020 programme (pre-project situation); the 2026 PUG confirms the "
        "system is still fed from both."),
    # ===== Dâmbovița: systems the study describes as borehole-fed =====
    row("66198", "Groundwater", "high",
        "§4.1 describes the commune's system: «Sistemul de alimentare cu apa Baleni-asigura alimentarea cu "
        "apa a localitatilor Baleni Romani si Baleni Sarbi din cadrul UAT Baleni. Sistemul de alimentare "
        "cu apa Baleni are ca sursa de apa foraje subterane», and the system sheet gives «Sursa: sursa "
        "subterana … 2 foraje care asigura 8 l/s» — two boreholes.",
        "Replaces a documented negative: the ADI Apa Dâmbovița master plan (2017) listed the commune among "
        "the 11 UATs without a centralised system, but this county study describes a working SAA Băleni "
        "with two boreholes (raw water non-compliant for iron and manganese). The two documents conflict; "
        "the row follows the study, which names the commune's own intake. Study for the 2014-2020 "
        "programme (pre-project situation)."),
    row("66768", "Groundwater", "high",
        "§4.1 describes the commune's system: «Sistemul de alimentare cu apa Contesti- asigura alimentarea "
        "cu apa a localitatilor Contesti, Crangasi si Boteni, localitati componente ale comunei Contesti. "
        "Sistemul de alimentare cu apa Contesti are ca sursa de apa foraje subterane», and the system sheet "
        "gives «sursa subterana … 2 foraje cu capacitatea de 10 l/s».",
        "The commune was a time-box gap of the earlier passes. Study for the 2014-2020 programme; the "
        "existing situation it describes is the pre-project one (the raw water exceeded the manganese "
        "limit)."),
    # ===== Dâmbovița: no centralised system, households on their own phreatic wells =====
    row("101840", "Groundwater", "medium",
        "The system sheet for SAA Ciocănești states: «Comuna Ciocanesti nu dispune de sistem centralizat de "
        "alimentare cu apa. Alimentarea cu apa se face in prezent din fantani individuale de tip rural, de "
        "7-20m adancime, ce capteaza apa din stratul freatic de suprafata» — the commune has no centralised "
        "system and is supplied from individual 7-20 m wells drawing on the phreatic layer.",
        "Replaces the earlier documented negative with a groundwater row, following the rule applied to the "
        "twelve Prahova UATs supplied only from wells: a commune whose only drinking-water source is wells "
        "is a groundwater row. The study adds that the villages «va fi inclus in SZA Titu» (a project at "
        "the time); a zonal Titu connection would also be borehole water."),
    row("69250", "Groundwater", "medium",
        "The system sheet for SAA Văcărești states: «Alimentarea cu apa se face in prezent din fantani "
        "individuale de tip rural, de 7-20m adancime, ce capteaza apa din stratul freatic de suprafata» and "
        "«Localiatile Vacaresti, Bungetu si Bratestii de Jos nu beneficiaza de sistem de alimentare cu apa» "
        "— no centralised system; the villages draw on individual 7-20 m phreatic wells.",
        "Replaces the earlier documented negative with a groundwater row, as for the Prahova UATs supplied "
        "only from wells. The study notes the villages «urmeaza a fi inclus in SZA Targoviste» (a project "
        "at the time); the Târgoviște zonal system is itself borehole-fed."),
    row("101564", "Groundwater", "medium",
        "The system sheet for SAA Butimanu states: «Alimentarea cu apa se face in prezent din fantani "
        "individuale de tip rural, de 7-20m adancime, ce capteaza apa din stratul freatic de suprafata» and "
        "«Localiatile din UAT Butimanu nu beneficiaza de sistem de alimentare cu apa» — no centralised "
        "system; the villages draw on individual 7-20 m phreatic wells.",
        "Replaces the earlier documented negative with a groundwater row, as for the Prahova UATs supplied "
        "only from wells. The study lists the commune among the systems to be included in SZA Niculești "
        "(borehole-fed) — a project when the study was written."),

    # ===== Teleorman: commune water-project memoriu =====
    dict(lau_id="152868", cat="Groundwater", conf="high", src=TR_MP, url=TR_URL,
         ev="The memoriu's «Situatia existenta» chapter describes both commune systems: «In prezent, comuna "
            "Draganesti de Vede dispune de doua sisteme de alimentare cu apa … A. Sistemul de alimentare cu "
            "apa nr. 1 — satele Magura cu Liliac si Draganesti de Vede; B. Sistemul de alimentare cu apa nr. "
            "2 — satul Vacaresti» and, for each, «Sursa de apa: necesarul de apa pentru nevoi gospodaresti "
            "si nevoi publice este asigurat din subteranul de adancime exploatat prin intermediul a 3 "
            "foraje» / «… exploatat prin 2 foraje» — deep groundwater through three and two boreholes.",
         notes="Both of the commune's systems are boreholes, so no share question arises. The memoriu is the "
               "documentation for extending the existing network, so it describes the built system (2025)."),
]


def main():
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    fields = list(rows[0].keys())
    index = {r["lau_id"]: r for r in rows}
    changed, skipped = [], []
    for spec in ROWS:
        r = index.get(spec["lau_id"])
        if r is None:
            skipped.append((spec["lau_id"], "no such lau_id"))
            continue
        if r["status"] == "found":
            skipped.append((r["municipality"], "already found"))
            continue
        r["found_category"] = spec["cat"]
        r["confidence"] = spec["conf"]
        r["evidence"] = spec["ev"]
        r["source_name"] = spec["src"]
        r["source_url"] = spec["url"]
        r["year"] = "undated" if spec["src"] == DB else "2025"
        r["status"] = "found"
        r["notes"] = spec["notes"]
        r["water_body"] = ""
        r["water_body_lat"] = ""
        r["water_body_lon"] = ""
        changed.append(r["municipality"])
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print("changed:", len(changed))
    for c in changed:
        print("  ", c)
    print("skipped:", skipped)


if __name__ == "__main__":
    main()
