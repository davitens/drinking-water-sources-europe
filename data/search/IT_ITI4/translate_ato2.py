#!/usr/bin/env python3
"""Turn an Acea Ato 2 zone sentence into a short English gloss.

The sheets repeat one formula ("L'intero Comune di X e' servito da ...") over a small
vocabulary, so the gloss is built from the parts that matter for the category (which
aqueducts, how many wells and springs, which aquifer, any river or lake water) instead
of a word-by-word translation.  The original Italian is quoted next to it in the CSV.
"""
import re

NUM = {"una": 1, "un": 1, "uno": 1, "due": 2, "tre": 3, "quattro": 4, "cinque": 5,
       "sei": 6, "sette": 7, "otto": 8, "nove": 9, "dieci": 10}


def _n(word: str) -> int:
    return int(word) if word.isdigit() else NUM.get(word, 0)


def _aquifers(s: str) -> str:
    out = []
    if re.search(r"natura mista", s):
        out.append("mixed limestone-volcanic")
    else:
        if re.search(r"natura calcarea", s):
            out.append("limestone")
        if re.search(r"natura vulcanica", s):
            out.append("volcanic")
    if re.search(r"travertin", s):
        out.append("travertine")
    if re.search(r"detritico", s):
        out.append("detrital-alluvial")
    return ", ".join(out)


def gloss(sentence: str) -> str:
    s = re.sub(r"\s+", " ", sentence).strip()
    s = s.split("Trattamenti")[0]
    s = re.split(r"\s(?:Non sono presenti|E' attivo|La disinfezione|Stante|Disinfezione)", s)[0]

    names = []
    for m in re.finditer(r"acquedott[oi]\s+(?:del\s*['’]?|dell['’]|della\s+)?([A-Z][^,;\.]*)", s):
        name = re.sub(r"\s+(costituit|entrambi|miscelat|cui|con|e)\w*\b.*$", "", m.group(1)).strip()
        name = name.replace("dell'", "").replace("del ", "").strip(" ,;")
        for piece in re.split(r"\s+e\s+", name):
            piece = piece.strip(" ,;")
            if piece and piece not in names:
                names.append(piece)
    for label, nice in [("Servizi Idrici Integrati della Tuscia", "the Tuscia integrated water service"),
                        ("consorzio Medio Tirreno", "the Medio Tirreno consortium"),
                        ("Acqua Campania", "the Acqua Campania utility"),
                        ("Acqualatina", "the Acqualatina utility")]:
        if label.lower() in s.lower() and nice not in names:
            names.append("[src] " + nice)

    wells = sum(_n(w) for w in re.findall(
        r"(?:^|[\s,])(\d+|una|un|due|tre|quattro|cinque|sei|sette|otto|nove|dieci)\s+(?:pozzi|pozzo)\b", s))
    if not wells and re.search(r"\b(?:pozzo|pozzi)\b", s):
        wells = -1  # mentioned without a count

    springs = sum(_n(w) for w in re.findall(
        r"(?:^|[\s,])(\d+|una|un|due|tre|quattro|cinque|sei|sette|otto|nove|dieci)\s+sorgent[ei]\b", s))
    if re.search(r"fonti sotterranee|sorgent[ei] sotterranee", s):
        springs = springs if springs else -1

    parts = []
    plain = [n for n in names if not n.startswith("[src] ")]
    extra = [n[6:] for n in names if n.startswith("[src] ")]
    if plain:
        parts.append("the " + " and ".join(plain) + " aqueduct" + ("s" if len(plain) > 1 else ""))
    parts += extra
    if springs > 0:
        parts.append(f"{springs} spring" + ("s" if springs > 1 else ""))
    elif springs == -1:
        parts.append("underground springs")
    if wells > 0:
        parts.append(f"{wells} well" + ("s" if wells > 1 else ""))
    elif wells == -1:
        parts.append("wells (count not given)")
    if re.search(r"fiume Mignone", s):
        parts.append("treated water from the Mignone river")
    if not parts:
        parts.append("the sources named on the sheet")

    txt = "The sheet gives the supply as " + ", ".join(parts)
    if re.search(r"miscelat|cui (?:viene|vengono|sono|è)|addizionat|apporti|aggiunt", s):
        txt += ", mixed with other sources of the zone"
    aq = _aquifers(s)
    if aq:
        txt += f" ({aq} aquifer{'s' if ',' in aq or ' ' in aq else ''})"
    if re.search(r"saltuariamente|eventualmente|occasionalmente|rari apporti", s):
        txt += "; the surface or third-party contribution is occasional"
    return txt + "."
