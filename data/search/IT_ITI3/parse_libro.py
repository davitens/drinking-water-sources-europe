#!/usr/bin/env python3
"""Parse the ARPA Marche 'Libro bianco sulle acque potabili' (2003) per-comune sheets.

Each comune has a sheet page with the main aqueduct, its manager and three
tick boxes (pozzi / sorgenti / acque superficiali), plus a 'Pozzi e sorgenti'
page listing the individual intakes (tipo 'p' = pozzo, 's' = sorgente).
The tick marks are vector curves inside small squares, so they are read
geometrically.
"""
import json
import re
import sys

import pdfplumber

FILES = {
    "AN": ["Libro-bianco-Ancona.pdf"],
    "AP": ["Libro-bianco-Ascoli.pdf"],
    "MC": ["Libro-bianco-Macerata.pdf"],
    "PU": ["pesaro1.pdf", "pesaro2.pdf", "pesaro3.pdf", "pesaro4.pdf", "pesaro5.pdf"],
}


def label_boxes(page, labels):
    """Return {label: (x0, top, bottom)} for the 'Tipo di approvigionamento' labels."""
    words = page.extract_words(keep_blank_chars=False, use_text_flow=False)
    out = {}
    for w in words:
        t = w["text"].lower()
        for lab in labels:
            if t == lab:
                out.setdefault(lab, []).append(w)
    return out


def ticked(page, label_word):
    """True if a small square just left of the label contains a stroke curve."""
    # candidate squares: small rects near the label's vertical middle
    cy = (label_word["top"] + label_word["bottom"]) / 2
    for r in page.rects:
        h = r["bottom"] - r["top"]
        wd = r["x1"] - r["x0"]
        if 6 < h < 12 and 6 < wd < 12:
            rcy = (r["top"] + r["bottom"]) / 2
            if abs(rcy - cy) < 4 and r["x1"] <= label_word["x0"] + 2 and label_word["x0"] - r["x1"] < 22:
                for c in page.curves:
                    if (r["x0"] <= c["x0"] and c["x1"] <= r["x1"]
                            and r["top"] - 1 <= c["top"] and c["bottom"] <= r["bottom"] + 1):
                        return True, (round(r["x0"], 1), round(r["top"], 1))
                return False, (round(r["x0"], 1), round(r["top"], 1))
    return None, None


def parse_sheet(page):
    txt = page.extract_text() or ""
    if "Codice Comune" not in txt or "Tipo di approvigionamento" not in txt:
        return None
    lines = [l.strip() for l in txt.splitlines()]
    code = None
    name = None
    for i, l in enumerate(lines[:6]):
        m = re.match(r"Codice Comune\s+(\d{5})", l)
        if m:
            code = m.group(1)
        if l.lower().startswith("comune di") and i + 1 < len(lines):
            cand = lines[i + 1].strip()
            if cand and not cand.lower().startswith("comune"):
                name = cand
    # fall back: name is the line after 'Comune di' possibly split
    if name is None:
        for i, l in enumerate(lines[:6]):
            if l.strip().lower() == "comune di":
                j = i + 1
                while j < len(lines) and not lines[j].strip():
                    j += 1
                if j < len(lines):
                    name = lines[j].strip()
                break

    def after(pattern, n=1):
        """value on the same line after label, else the next non-empty lines"""
        for i, l in enumerate(lines):
            m = re.search(pattern, l, re.I)
            if m:
                rest = l[m.end():].strip()
                if rest:
                    return rest
                vals = []
                j = i + 1
                while j < len(lines) and len(vals) < n:
                    if lines[j].strip():
                        vals.append(lines[j].strip())
                    j += 1
                return vals[0] if vals else ""
        return ""

    boxes = label_boxes(page, ["pozzi", "sorgenti", "acque"])
    ticks = {}
    for lab in ("pozzi", "sorgenti", "acque"):
        res = None
        if lab in boxes:
            # choose the word whose x0 is largest (the label column, right of the box)
            for w in sorted(boxes[lab], key=lambda w: w["x0"]):
                t, _ = ticked(page, w)
                if t is not None:
                    res = t
                    break
        ticks["superficiali" if lab == "acque" else lab] = res

    # surface intake block
    surf = {}
    for i, l in enumerate(lines):
        if "Attingimento acqua superficiale" in l:
            blk = " | ".join(lines[i:i + 5])
            surf["block"] = blk
            for key in ("Località", "Comune", "m3annui", "Bacino"):
                m = re.search(key + r":\s*([^|]+)", blk)
                if m:
                    surf[key] = m.group(1).strip()

    return {
        "code": code,
        "name": name,
        "acquedotti": after(r"N° acquedotti"),
        "acquedotto_principale": after(r"Acquedotto Principale"),
        "gestore": after(r"Gestore"),
        "abitanti_serviti": after(r"Abitanti Serviti"),
        "ticks": ticks,
        "surface": surf,
        "text": txt,
    }


def parse_sources(page):
    """Rows of the 'Pozzi e sorgenti' table + any surface intake on that page."""
    txt = page.extract_text() or ""
    if "Pozzi e sorgenti" not in txt:
        return None
    rows = []
    for l in txt.splitlines():
        # code  localita  tipo(p|s)  class  importanza  n prese
        m = re.match(r"\s*(\d{5,}[\w*]*)\s+(.+?)\s+([ps])\s+(\d)\s+(\S.*)$", l)
        if m:
            rows.append({
                "code": m.group(1),
                "localita": m.group(2).strip(),
                "tipo": m.group(3),
                "classe": m.group(4),
                "rest": m.group(5).strip(),
            })
    return {"rows": rows, "text": txt}


def main():
    out = {}
    for prov, paths in FILES.items():
        sheets = {}
        pending_sources = {}
        pages = []
        for path in paths:
            pages.extend([(path, p) for p in pdfplumber.open(path).pages])
        for pno, (path, page) in enumerate(pages):
            s = parse_sheet(page)
            if s and s["code"]:
                s["page"] = pno + 1
                s["file"] = path
                sheets.setdefault(s["code"], s)
                continue
            src = parse_sources(page)
            if src is not None:
                m = re.search(r"Codice Comune\s+(\d{5})", src["text"])
                if m:
                    pending_sources.setdefault(m.group(1), []).extend(src["rows"])
        for code, s in sheets.items():
            s["sources"] = pending_sources.get(code, [])
        out[prov] = sheets
        print(prov, "sheets:", len(sheets), "with sources:", sum(1 for s in sheets.values() if s["sources"]))
    with open("libro_bianco.json", "w") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
