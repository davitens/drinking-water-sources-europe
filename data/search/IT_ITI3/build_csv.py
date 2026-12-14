#!/usr/bin/env python3
"""Build data/search/IT_ITI3.csv from the ARPA Marche 'Libro bianco' sheets.

Input : libro_bianco.json (parse_libro.py) and the LAU 2021 municipality list.
Output: data/search/IT_ITI3.csv
"""
import csv
import json
import re
import unicodedata

ROOT = "/home/davitens/Documents/phd/repos/source_dataset-it-iti3"
BOOK = json.load(open("/tmp/opencode/iti3/libro_bianco.json"))

PROV_NAME = {"AN": "Ancona", "AP": "Ascoli Piceno", "MC": "Macerata", "PU": "Pesaro-Urbino"}
FILE_URL = {
    "Libro-bianco-Ancona.pdf": "https://www.arpa.marche.it/images/pdf/libro_bianco/Libro-bianco-Ancona.pdf",
    "Libro-bianco-Ascoli.pdf": "https://www.arpa.marche.it/images/pdf/libro_bianco/ascoli_piceno/Libro-bianco-Ascoli.pdf",
    "Libro-bianco-Macerata.pdf": "https://www.arpa.marche.it/images/pdf/libro_bianco/macerata/Libro-bianco-Macerata.pdf",
    "pesaro1.pdf": "https://www.arpa.marche.it/images/pdf/pesaro/Libro-bianco-Pesaro-1.pdf",
    "pesaro2.pdf": "https://www.arpa.marche.it/images/pdf/pesaro/Libro-bianco-Pesaro-2.pdf",
    "pesaro3.pdf": "https://www.arpa.marche.it/images/pdf/pesaro/Libro-bianco-Pesaro-3.pdf",
    "pesaro4.pdf": "https://www.arpa.marche.it/images/pdf/pesaro/Libro-bianco-Pesaro-4.pdf",
    "pesaro5.pdf": "https://www.arpa.marche.it/images/pdf/pesaro/Libro-bianco-Pesaro-5.pdf",
}

# normalized present-day name -> normalized name used in the 2003 book
ALIAS = {
    "MONTEGRIMANOTERME": "MONTEGRIMANO",
    "SERRAVALLEDICHIENTI": "SERRAVALLEDELCHIENTI",
}
# comuni abolished after 2003, with the parts that formed the present comune
MERGED = {
    "VALLEFOGLIA": ["COLBORDOLO", "SANTANGELOINLIZZOLA"],
    "TERREROVERESCHE": ["BARCHI", "ORCIANODIPESARO", "PIAGGE", "SANGIORGIODIPESARO"],
    "COLLIALMETAURO": ["MONTEMAGGIOREALMETAURO", "SALTARA", "SERRUNGARINA"],
    "SASSOCORVAROAUDITORE": ["SASSOCORVARO", "AUDITORE"],
    "TRECASTELLI": ["CASTELCOLONNA", "MONTERADO", "RIPE"],
    "VALFORNACE": ["PIEVEBOVIGLIANA", "FIORDIMONTE"],
}
# present-day name -> the 2003 comune whose sheet also covers it (cross-reference)
KEPT_WITH_PARENT = {"PESARO": "PESARO"}

# rows where the sheet's own text states the dominant source; category and confidence set by hand
OVERRIDE = {
    "ANCONA": dict(
        cat="Groundwater", conf="high",
        en="The use of well water happens in exceptional cases only, as a supplement to the Gorgovivo water.",
        it="L'uso dell'acqua dei pozzi avviene in casi eccezionali come integrazione dell'acqua di Gorgovivo.",
        note="springs (Gorgovivo) with wells only as an emergency back-up"),
    "PESARO": dict(
        cat="Surface water", conf="high",
        en="It is fed for 80% by surface water from the Metauro river and for 20% by groundwater.",
        it="È alimentato per l'80% da acqua superficiale proveniente dal fiume Metauro e per il 20% da acque sotterranee.",
        note="share given on the sheet (80% Metauro surface water)"),
    "GRADARA": dict(
        cat="Surface water", conf="medium",
        en="The comune is served entirely by the Pesaro aqueduct.",
        it="Il comune è integralmente servito dall'Acquedotto di Pesaro.",
        note="served entirely by the Pesaro aqueduct, of which 80% is Metauro surface water"),
    "MONTELABBATE": dict(
        cat="Surface water", conf="medium",
        en="The comune is served entirely by the Pesaro aqueduct.",
        it="Il comune è integralmente servito dall'Acquedotto di Pesaro.",
        note="served entirely by the Pesaro aqueduct, of which 80% is Metauro surface water"),
    "TAVULLIA": dict(
        cat="Surface water", conf="medium",
        en="the comune is served by the Pesaro aqueduct, supplemented only occasionally by a well of the former Pian Mauro plant",
        it="il comune è servito dall'Acquedotto di Pesaro, integrato, solo saltuariamente, da un pozzo dell'ex centrale Pian Mauro",
        note="Pesaro aqueduct (80% surface water), a well only in droughts"),
    "CASTELFIDARDO": dict(
        cat="Surface water", conf="medium",
        en="The water of the wells in the locality Albanacci of Castelfidardo is used as a reserve.",
        it="L'acqua dei pozzi situati in località Albanacci di Castelfidardo è usata come riserva.",
        note="main aqueduct from the Castreccioni reservoir, local wells only as a reserve"),
    "CARTOCETO": dict(
        cat="Surface water", conf="high",
        en="Important (about 70%) is the contribution of surface water from the Tavernelle treatment plant ... in the water of the bank wells along the Metauro river (about 25% of the total)",
        it="Importante (circa il 70%) il contributo delle acque superficiali provenienti dal potabilizzatore di Tavernelle ... presenti nell'acqua dei pozzi di subalveo situati lungo il Fiume Metauro (circa il 25% del totale)",
        note="share given on the sheet (about 70% surface, 25% wells)"),
    "MONTECALVOINFOGLIA": dict(
        cat="Surface water", conf="medium",
        en="The aqueduct supplies mainly surface water from the Mercatale treatment plant, supplemented by the wells on the Foglia",
        it="L'acquedotto eroga principalmente acqua superficiale proveniente dal potabilizzatore di Mercatale, integrata dai pozzi sul Foglia",
        note="surface water described as the main source, wells as integration"),
}


def norm(x):
    x = unicodedata.normalize("NFKD", x or "").encode("ascii", "ignore").decode().upper()
    return re.sub(r"[^A-Z]", "", x)


BY_NAME = {}
for prov, sheets in BOOK.items():
    for code, s in sheets.items():
        BY_NAME.setdefault(norm(s["name"]), []).append((prov, s))


def parts_for(name):
    """Return [(prov, sheet)] making up the present-day comune."""
    k = norm(name)
    k = ALIAS.get(k, k)
    if k in MERGED:
        return [BY_NAME[p][0] for p in MERGED[k] if BY_NAME.get(p)], True
    if k in KEPT_WITH_PARENT:
        return [BY_NAME[k][0]], False
    if BY_NAME.get(k):
        return [BY_NAME[k][0]], False
    return [], False


def category(ticks):
    gw = ticks["pozzi"] or ticks["sorgenti"]
    sw = ticks["superficiali"]
    if sw and gw:
        return "Mixed"
    if sw:
        return "Surface water"
    if gw:
        return "Groundwater"
    return None


def tick_list(ticks):
    return [x for x in ("pozzi", "sorgenti", "acque superficiali")
            if (ticks["pozzi"] if x == "pozzi" else ticks["sorgenti"] if x == "sorgenti" else ticks["superficiali"])]


def crossref(sheet):
    m = re.search(r"vedi (?:il )?Comune di ([A-Z][^\.\n(]*)", " ".join(sheet["text"].split()))
    if not m:
        return None
    target = norm(m.group(1))
    return BY_NAME.get(target)


def sources_txt(sheet, n=2):
    rows = sheet.get("sources") or []
    bits = []
    for r in rows[:n]:
        lab = {"p": "well", "s": "spring"}.get(r["tipo"], "intake")
        bits.append(f"{lab} '{r['localita']}'")
    return ", ".join(bits)


def evidence(prov, sheet, cat, name=None):
    name = name or sheet["name"]
    t = sheet["ticks"]
    head = (f"ARPAM's 2003 book on drinking water in the province of {PROV_NAME[prov]}, "
            f"sheet for {name}: main aqueduct '{sheet['acquedotto_principale']}' "
            f"(manager '{sheet['gestore']}')")
    ticked = tick_list(t)
    body = f"; 'Tipo di approvvigionamento' ticked for {', '.join(repr(x) for x in ticked) if ticked else 'nothing'}"
    if cat == "Mixed":
        body += ", groundwater and surface water together with no shares on the sheet"
    surf = sheet.get("surface") or {}
    if surf.get("Località"):
        body += (f". Surface abstraction at '{surf.get('Località')}' ({surf.get('Comune', '')})")
        if surf.get("m3annui"):
            body += f", {surf['m3annui']} m3/year"
    else:
        src = sources_txt(sheet)
        if src:
            body += f". The intake register lists {src}"
    return head + body + "."


def main():
    muns = list(csv.DictReader(open(f"{ROOT}/data/search/IT_ITI3/municipalities.csv")))
    out = []
    for m in muns:
        parts, merged = parts_for(m["LAU_NAME"])
        row = {
            "country": "IT", "lau_id": m["LAU_ID"], "municipality": m["LAU_NAME"],
            "population": m["POP_2021"].split(".")[0],
            "current_category": "", "current_value_type": "", "found_category": "",
            "confidence": "", "evidence": "", "source_name": "",
            "source_url": "", "year": "", "status": "no source found", "notes": "",
        }
        if not parts:
            row["notes"] = "not searched (time box)"
            out.append(row)
            continue
        prov, sheet = parts[0]
        ticks = dict(sheet["ticks"])
        unk = OVERRIDE.get(norm(m["LAU_NAME"]))

        if merged:
            cats = []
            for p, s in parts:
                c = category(s["ticks"])
                if c is None:
                    xr = crossref(s)
                    c = category(xr[0][1]["ticks"]) if xr else None
                cats.append((s, c))
            known = [c for _s, c in cats if c]
            cat = known[0] if known and len(set(known)) == 1 else "Mixed"
            row["source_url"] = FILE_URL[sheet.get("file", "")]
            row["source_name"] = "ARPA Marche, Libro bianco sulle acque potabili"
            row["year"] = "2002"
            desc = "; ".join(
                f"'{s['name']}' — aqueduct '{s['acquedotto_principale']}', "
                f"{', '.join(tick_list(s['ticks'])) or 'no box ticked'}"
                for s, _c in cats)
            row["evidence"] = (
                f"ARPAM's 2003 provincial drinking-water book, sheets of the comuni merged into "
                f"{m['LAU_NAME']}: {desc}. The present comune is typed from those sheets.")
            row["found_category"] = cat
            row["confidence"] = "medium" if len(set(known)) == 1 else "low"
            row["status"] = "found"
            row["notes"] = ("merged comune after 2003: one book sheet per former comune ("
                            + "; ".join(f"{x['name']} p.{x['page']} of {x.get('file', '?')}" for x, _c in cats)
                            + "), category combined from them; no volumes, so Mixed where they differ")
            if len(set(known)) > 1:
                row["notes"] += " (parts differ)"
            out.append(row)
            continue

        if unk:
            cat = unk["cat"]
        else:
            cat = category(ticks)
            if cat is None:
                xr = crossref(sheet)
                if xr:
                    cat = category(xr[0][1]["ticks"])
                    if cat:
                        row["evidence"] = (
                            f"ARPAM's 2003 book on drinking water in the province of {PROV_NAME[prov]}, "
                            f"sheet for {sheet['name']}: main aqueduct '{sheet['acquedotto_principale']}' "
                            f"(manager '{sheet['gestore']}'); no box is ticked and the sheet refers to the comune of "
                            f"{xr[0][1]['name']} for the water quality ('Riguardo alla qualità dell'acqua erogata, "
                            f"vedi Comune di {xr[0][1]['name']}'), whose main aqueduct "
                            f"'{xr[0][1]['acquedotto_principale']}' is ticked "
                            f"{', '.join(repr(x) for x in tick_list(xr[0][1]['ticks']))}.")
                        row["source_url"] = FILE_URL[sheet.get("file", "")]
                        row["source_name"] = "ARPA Marche, Libro bianco sulle acque potabili"
                        row["year"] = "2002"
                        row["found_category"] = cat
                        row["confidence"] = "low"
                        row["status"] = "found"
                        row["notes"] = (f"provincial book sheet, code {sheet['code']}, page {sheet['page']}; "
                                        "sheet cross-refers to another comune's aqueduct (utility-level link)")
                        out.append(row)
                        continue
        row["found_category"] = cat or ""
        row["confidence"] = unk["conf"] if unk else ("medium" if cat else "")
        row["source_url"] = FILE_URL[sheet.get("file", "")] if cat else ""
        row["source_name"] = "ARPA Marche, Libro bianco sulle acque potabili" if cat else ""
        row["year"] = "2002" if cat else ""
        row["status"] = "found" if cat else "needs check"
        if unk:
            row["evidence"] = (f"ARPAM's 2003 book on drinking water in the province of {PROV_NAME[prov]}, "
                               f"sheet for {sheet['name']}: main aqueduct '{sheet['acquedotto_principale']}' "
                               f"(manager '{sheet['gestore']}'). The sheet says: \"{unk['en']}\" "
                               f"[{unk['it']}]")
        else:
            row["evidence"] = evidence(prov, sheet, cat)
        note = (f"provincial book sheet, code {sheet['code']}, page {sheet['page']}; "
                f"supply described in the 2001-2002 survey (book printed 2003), "
                f"before the present ATO operators took over")
        if unk:
            note += "; " + unk["note"]
        if not cat:
            note += "; no box ticked and no cross-reference on the sheet"
        row["notes"] = note
        out.append(row)

    with open(f"{ROOT}/data/search/IT_ITI3.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    print("rows", len(out))
    print("no source:", [r["municipality"] for r in out if r["status"] != "found"])


if __name__ == "__main__":
    main()
