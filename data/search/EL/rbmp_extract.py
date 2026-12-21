"""Read the drinking-water abstraction table of each Greek river basin plan (2nd revision, economic analysis) and
write, for each municipality in units/EL.csv, the drinking-water figures of its providers (its DEYA and/or the
municipality itself), by kind of source, with exact quotes and pages: EL/rbmp_units.csv.

Usage: python rbmp_extract.py <folder>
<folder> holds el01.txt ... el14.txt, the text of each PDF below (pypdf, whitespace collapsed, one "=== pN" line
before each page). The PDFs are not committed; their URLs are in DISTRICTS.
"""
import csv
import re
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).parent
U = "https://wfdver.ypeka.gr/wp-content/uploads/"
DISTRICTS = {  # district: (PDF, number of the table of drinking-water abstractions per provider)
    "EL01": (U + "2023/10/EL01_2REV_P4.8_Oikonomiki-Analisi.pdf", "4-3"),
    "EL02": (U + "2023/10/EL02_2REV_P4.8_Oikonomiki-Analisi.pdf", "4-4"),
    "EL03": (U + "2023/10/EL03_2REV_P4.8_Oikonomiki-Analisi.pdf", "4-4"),
    "EL04": (U + "2026/04/EL04_2REV_P6_8_Oikonomiki_Analysi.pdf", "4-4"),
    "EL05": (U + "2026/04/EL05_2REV_Economic_Analysis.pdf", "4.3-1"),
    "EL06": (U + "2026/02/EL06_2REV_P6.8_Oikonomiki_Analysi.pdf", "4.3-2"),
    "EL07": (U + "2026/02/EL07_2REV_P6.8_Oikonomiki_Analysi.pdf", "4.3-2"),
    "EL08": (U + "2026/04/EL08_2REV_P6_8_Oikonomiki_Analysi.pdf", "4-4"),
    "EL09": (U + "2026/06/EL09_2REV_EconomicAnalysis_signed.pdf", "4–4"),
    "EL10": (U + "2026/02/EL10_2REV_P6.8_Oikonomiki_Analysi.pdf", "4.3-2"),
    "EL11": (U + "2026/04/EL11_2REV_EconomicAnalysis.pdf", "4-4"),
    "EL12": (U + "2026/04/EL12_2REV_%CE%9F%CE%99%CE%9A%CE%9FNOMIKH_ANALYSH.pdf", "4.3-1"),
    "EL13": (U + "2026/04/EL13_2REV_EconomicAnalysis.pdf", "4-4"),
    "EL14": (U + "2026/02/EL14_P6_8_ECO.pdf", "4-2"),
}
LATIN = str.maketrans("ABEZHIKMNOPTYX", "ΑΒΕΖΗΙΚΜΝΟΡΤΥΧ")  # Latin look-alikes inside some provider names
DROP = {"ΙΕΡΑΣ", "ΠΟΛΕΩΣ", "ΠΟΛΗΣ", "ΗΡΩΙΚΗΣ"}  # honorifics a provider name leaves out
EXTRA = {"Ν", "ΚΥΚΛ", "ΤΡΙΚΑΛΩΝ", "ΚΑΙ", "ΔΗΜΟΣ", "ΑΓ"}  # words a provider name may add ("Δ.Ε.Υ.Α. Ν. Χίου")
OTHER = {"ΒΑ"}  # ΔΕΥΑ ΒΑ Χανίων (Northern Axis): a utility of its own, not the municipality's
ALIAS = {  # unit_id: the name its provider has in the plans, where it is not the municipality's own name
    "EL-3703": "ΔΥΜΑΙΩΝ", "EL-4201": "ΚΟΡΙΝΘΟΥ", "EL-5301": "ΛΕΣΒΟΥ ΜΥΤΙΛΗΝΗΣ", "EL-2701": "ΛΑΜΙΑΣ",
    "EL-1801": "ΙΩΑΝΝΙΝΩΝ", "EL-2204": "ΚΙΛΕΚΕΡ", "EL-2604": "ΦΑΡΚΑΔΩΝΑΣ", "EL-1405": "ΒΕΛΒΕΝΔΟΥ",
    "EL-7301": "ΡΕΘΥΜΝΟΥ", "EL-3301": "ΖΑΚΥΝΘΙΩΝ", "EL-6101": "ΚΑΛΥΜΝΟΥ", "EL-0803": "ΝΑΟΥΣΑΣ",
    "EL-2707": "ΣΤΥΛΙΔΟΣ", "EL-3601": "ΛΕΥΚΑΔΑΣ", "EL-3202": "ΠΑΞΩΝ", "EL-0104": "ΜΑΡΩΝΕΙΑΣ ΣΑΠΠΩΝ",
    "EL-2803": "ΔΙΣΤΟΜΟΥ ΑΡΑΧΩΒΑΣ ΑΝΤΙΚΥΡΑΣ",
    # one DEYA for the whole island, whose municipality was split in three in 2019 (rbmp_region.py marks these)
    "EL-3201": "ΚΕΡΚΥΡΑΣ", "EL-3203": "ΚΕΡΚΥΡΑΣ", "EL-3204": "ΚΕΡΚΥΡΑΣ",
    "EL-3501": "ΚΕΦΑΛΟΝΙΑΣ", "EL-3502": "ΚΕΦΑΛΟΝΙΑΣ", "EL-3503": "ΚΕΦΑΛΟΝΙΑΣ",
}
NUM = r"(?:\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?|-)"
SURF_CODE = r"\bEL[0-9A-ZΑ-Ω]{8,}\b"  # surface water bodies: EL0718R000206060N, EL0902L000000006H, EL0331C0002N
COAST_CODE = r"\bEL\d{4}C[0-9A-Z]+\b"  # coastal water bodies (the plan does not say how the water is treated)
GW_CODE = r"\bEL[0-9A-ZΑ-Ω]{7}\b"  # groundwater bodies: EL0700040, EL110B030
HEAD = re.compile(r"(?<![Α-ΩA-Z])(?:Δ\.? ?Ε\.? ?Υ\.? ?Α\.?\s|ΔΗΜΟΣ\s|ΔΗΜΟΤΙΚΗ\s|ΕΥΑΘ|ΕΥΔΑΠ|ΣΥΝΔΕΣΜΟΣ|ΣΥΝΟΛΟ ΛΑΠ|"
                  r"ΣΥΝΟΛΟ ΠΑΡΟΧΩΝ|ΣΥΝΟΛΟ ΥΔ|ΛΑΠ EL\d{4}\b|ΣΥΝΟΛΟ EL\d{2}\b|EL\d{2,4} - |ΠΙΝΑΚΑΣ)")
PROVIDER = re.compile(r"(?<![Α-ΩA-Z])(?:Δ\.? ?Ε\.? ?Υ\.? ?Α\.?|ΔΗΜΟΣ)\s+(.{2,90}?)(?=\s+(?:ΕΠΙΦΑΝΕΙΑΚΑ|ΥΠΟΓΕΙΑ|EL\d))")
TOTAL_A = r"ΣΥΝΟΛΟ ΕΠΙΦΑΝΕΙΑΚΑ ΚΑΙ ΥΠΟΓΕΙΑ ΥΣ|ΣΥΝΟΛΟ ΕΥΣ ΚΑΙ ΥΥΣ"
LABELS = {  # the first number after each label is the drinking-water column
    "S_sub": r"ΣΥΝΟΛΟ ΕΥΣ(?! ΚΑΙ)",
    "G_sub": r"ΣΥΝΟΛΟ ΥΥΣ",
    "S": r"(?<!ΚΑΙ )(?<!ΣΥΝΟΛΟ )(?:ΣΥΝΟΛΟ - |ΣΥΝΟΛΟ \()?ΕΠΙΦΑΝΕΙΑΚΑ Υ\.?Σ\.?\)?",
    "G": r"(?<!ΚΑΙ )(?:ΣΥΝΟΛΟ - |ΣΥΝΟΛΟ \()?ΥΠΟΓΕΙΑ Υ\.?Σ\.?\)?",
    "S_row": r"\(ΕΠΙΦΑΝΕΙΑΚΟ ΥΣ\)",
    "G_row": r"\(ΥΠΟΓΕΙΟ ΥΣ\)",
    "T": TOTAL_A + r"|ΣΥΝΟΛΟ(?= \d)",
    "D": r"ΑΦΑΛΑΤΩΣΕΙΣ -",  # EL14: other sources, by kind
    "S_out": r"ΕΠΙΦΑΝΕΙΑΚΕΣ ΥΔΡΟΛΗΨΙΕΣ ΕΚΤΟΣ ΥΣ -",
    "M": r"ΜΕΤΑΦΟΡΕΣ -",
    "O": r"ΣΥΝΟΛΟ ΛΟΙΠΩΝ ΠΗΓΩΝ",
}


def norm(s):
    """Upper case without accents, one character for one character (offsets stay valid)."""
    return "".join(("".join(x for x in unicodedata.normalize("NFD", c) if not unicodedata.combining(x)) or " ")[0]
                   .upper() for c in s)


def val(x):
    return 0.0 if x in (None, "-") else float(x.replace(".", "").replace(",", "."))


def first_num(n, end):
    m = re.match(r"\s+(" + NUM + r")(?=\s)", n[end:])
    return m.group(1) if m else None


def table_span(t, num):
    """Start and end offsets of the body table 'Πίνακας <num>' (not the list of tables), and its caption."""
    for m in re.finditer(r"(?:Πίνακας|ΠΙΝΑΚΑΣ) " + re.escape(num) + r"\s*:?\s*\S", t):
        page = int(re.findall(r"=== p(\d+)", t[: m.start()])[-1])
        if page > 12 and "συνέχεια" not in t[m.start(): m.start() + 40]:
            nxt = re.compile(r"(?:Πίνακας|ΠΙΝΑΚΑΣ) (?!" + re.escape(num) + r"\b)\d[\d.–-]*\s*[:\s]\s*[Α-ΩA-Z]")
            e = nxt.search(t, m.end())
            return m.start(), e.start() if e else len(t), t[m.start(): m.start() + 300]
    raise SystemExit(f"table {num} not found")


def block_figures(n):
    """Drinking water of one provider block by kind: S surface, G groundwater, D desalination, M shipped in,
    C coastal water bodies. S or G is None where the block lists only that kind's water bodies, without a number."""
    h = {k: [(m.start(), m.end(), first_num(n, m.end())) for m in re.finditer(p, n)] for k, p in LABELS.items()}

    def total(k):
        hits = [x for x in h[k] if x[2]]
        return sum(val(x[2]) for x in hits), hits

    coast = 0.0
    for m in re.finditer(COAST_CODE, n):
        x = re.match(r"(?:\s+[^\d\s]\S*){0,6}?\s+(" + NUM + r")(?=\s)", n[m.end(): m.end() + 120])
        coast += val(x.group(1)) if x else 0.0
    d, ud = total("D")
    sx, usx = total("S_out")
    mv, um = total("M")
    out = dict(D=d, M=mv, C=coast)
    s_codes = [c for c in re.findall(SURF_CODE, n) if not re.fullmatch(COAST_CODE, c)]
    g_codes = re.findall(GW_CODE, n)
    if h["S_sub"] or h["G_sub"]:
        s, us = total("S_sub")
        g, ug = total("G_sub")
        o, _ = total("O")
        how = "subtotals" if abs(d + sx + mv - o) <= 0.01 * max(o, 1) else "other sources do not add up"
        return out | dict(S=s + sx, G=g, how=how, used=us[:1] + ug[:1] + ud + usx + um)
    s_lab = [x for x in h["S"] if x[2]]
    s, us = (val(s_lab[0][2]), s_lab[:1]) if s_lab else total("S_row")
    g_lab = [x for x in h["G"] if x[2]]
    g, ug = (val(g_lab[-1][2]), g_lab[-1:]) if g_lab else total("G_row")  # the last label is the subtotal
    s_eff = max(s - coast, 0.0)
    if not s_codes and not s_eff and not coast:
        return out | dict(S=0.0, G=g or None, how="groundwater only", used=us + ug)
    if not g_codes and not g:
        return out | dict(S=s_eff or None, G=0.0, how="surface only", used=us + ug)
    t = [x for x in h["T"] if x[2] not in (None, "-")]
    if t:
        tot = val(t[0][2])
        if tot and abs(s + g - tot) <= 0.01 * tot:
            return out | dict(S=s_eff, G=g, how="S+G=total", used=us + ug + t[:1])
        if tot and abs(s - tot) <= 0.01 * tot:
            return out | dict(S=s_eff, G=0.0, how="S=total", used=us + t[:1])
        if tot and abs(g - tot) <= 0.01 * tot:
            return out | dict(S=0.0, G=g, how="G=total", used=ug + t[:1])
    return out | dict(S=None, G=None, how="unresolved", used=[])


def quote(raw, name_end, used):
    """Exact fragments of the PDF text: provider name ... each label with its number."""
    parts = [raw[:name_end].strip()]
    for a, b, x in sorted(set(used)):
        m = re.match(r"\s+\S+", raw[b:])
        parts.append((raw[a:b] + (m.group(0) if m else "")).strip())
    return '"' + " ... ".join(parts) + '"'


def bought(t, a):
    """EL07 Table 4.3-3: per provider, total supplied, own abstractions and water bought from EYDAP."""
    out = {}
    a = t.find("Πίνακας 4.3-3: Απολήψεις", a)
    b = t.find("Πίνακας 4.3-4", a)
    for m in re.finditer(r"((?:ΔΕΥΑ|Δήμος) [^\d%]{2,60}?) Κατανάλωση (.{0,500}?)Απώλειες", t[a:b], re.S):
        ey = re.search(r"Προμήθεια από ΕΥΔΑΠ ΑΕ ([\d.,]+)", m.group(2))
        tot = re.search(r"Συνολική προμηθευθείσα ποσότητα ([\d.,]+)", m.group(2))
        own = re.search(r"Απολήψεις παρόχου ([\d.,]+)", m.group(2))
        if ey and tot and own and val(ey.group(1)):
            key = " ".join(re.findall(r"[Α-Ω]+", norm(m.group(1)))[1:])
            out[key] = dict(E=val(ey.group(1)), E_total=val(tot.group(1)), E_page=re.findall(
                r"=== p(\d+)", t[: a + m.start()])[-1], E_quote=(
                f'"{m.group(1).strip()} Κατανάλωση ... Συνολική προμηθευθείσα ποσότητα {tot.group(1)} ... '
                f'Απολήψεις παρόχου {own.group(1)} ... Προμήθεια από ΕΥΔΑΠ ΑΕ {ey.group(1)}"'))
    return out


def main(folder):
    texts, provs = {}, []
    for d, (url, num) in DISTRICTS.items():
        t = (Path(folder) / f"{d.lower()}.txt").read_text(encoding="utf-8")
        t = re.sub(r"(\d\.\d{2}) (\d)(?=\s)", r"\1\2", t)  # numbers the PDF split: "16.436.04 7"
        a, b, cap = table_span(t, num)
        n = norm(t)
        texts[d] = dict(t=t, n=n, b=b, url=url, num=num, buy=bought(t, b) if d == "EL07" else {},
                        year=(re.findall(r"\b(20[12]\d)\b", cap) or ["2020"])[0])  # EL09: "Έτος Αναφοράς 2020"
        for m in PROVIDER.finditer(n, a, b):
            name = re.sub(r"\[\d\]|\*", "", m.group(1)).translate(LATIN)
            if not re.search(r"ΣΥΝΟΛΟ|\d", name):
                outside = re.sub(r"\(.*?\)", " ", name)  # a seat named in brackets is not an extra word
            provs.append((d, m.start(), m.start() + len(m.group(0)), set(re.findall(r"[Α-Ω]+", name)),
                          set(re.findall(r"[Α-Ω]+", outside))))
    blocks = {}
    for d, ms, me, toks, outside in provs:
        x = texts[d]
        e = HEAD.search(x["n"], me)
        e = min(e.start() if e else x["b"], x["b"], ms + 4000)
        tot = re.compile(TOTAL_A).search(x["n"], me, e)
        if tot:
            e = tot.end() + re.match(r"[^Α-Ω]*", x["n"][tot.end():]).end()
        f = block_figures(x["n"][ms:e])
        raw = x["t"][ms:e]
        f["quote"] = quote(raw, me - ms, f.pop("used"))
        f["page"] = re.findall(r"=== p(\d+)", x["t"][:ms])[-1]
        bodies = re.findall(SURF_CODE + r"(?: (?!EL)[Α-ΩA-Zα-ωά-ώ.]+){0,4}", raw)
        f["surface_bodies"] = "; ".join(dict.fromkeys(b.strip() for b in bodies if not re.search(COAST_CODE, b)))
        key = " ".join(re.findall(r"[Α-Ω]+", norm(x["t"][ms:me]).replace("-", " "))[1:])
        f |= x["buy"].get(key, {})
        blocks[(d, ms)] = dict(district=d, provider=x["t"][ms:me], year=x["year"], table=x["num"], url=x["url"],
                               toks=toks, outside=outside) | f
    units = {}
    for u in csv.DictReader(open(HERE.parent / "units" / "EL.csv", encoding="utf-8")):
        units.setdefault(u["unit_id"], u["unit_name"])
    cols = ["unit_id", "unit_name", "district", "provider", "S", "G", "D", "M", "C", "E", "E_total", "how", "page",
            "year", "table", "url", "surface_bodies", "quote", "E_quote", "E_page"]
    with open(HERE / "rbmp_units.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, cols, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        for uid, uname in units.items():
            full = norm(re.sub(r"^Δήμος\s+", "", ALIAS.get(uid, uname))).translate(LATIN)
            toks = [x for x in re.findall(r"[Α-Ω]+", full.split("-")[0]) if x not in DROP]
            own = set(re.findall(r"[Α-Ω]+", full)) | EXTRA | DROP
            # every word of the provider's name must be the municipality's (spelling may differ after 5 letters)
            fits = lambda b: all(w in own or (len(w) >= 4 and any(w[:5] == o[:5] for o in own)) for w in b["outside"])
            hit = [b for b in blocks.values() if all(x in b["toks"] for x in toks) and fits(b)
                   and not b["outside"] & OTHER]
            seen = set()
            for b in hit:
                if (b["district"], b["quote"]) not in seen:
                    seen.add((b["district"], b["quote"]))
                    w.writerow({"unit_id": uid, "unit_name": uname} | b)
            if not hit:
                w.writerow({"unit_id": uid, "unit_name": uname, "how": "no provider row"})


if __name__ == "__main__":
    main(sys.argv[1])
