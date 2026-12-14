"""Extract the operator ("Gestore Servizio Idrico Integrato") per comune from the
Regione Piemonte OrSII 2025 ATO annexes (Allegato 1-6, data updated Dec 2025).

The operator cell is the last column of the "DETTAGLIO GESTIONI PER COMUNE"
table and is separated from the "Zona altimetrica" cell by at least two spaces.
"""
import collections
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREF = ("001", "002", "003", "004", "005", "006", "096", "103")

OPS = [
    ("Comuni Riuniti Belforte", "Comuni Riuniti Belforte Monferrato S.r.l."),
    ("Società Cooperativa Acqua Potabile", "Società Cooperativa Acqua Potabile di Chiaverano e Bienca"),
    ("Consorzio Comuni Acquedotto Monferrato", "Consorzio Comuni Acquedotto Monferrato"),
    ("Acquedotto Valtiglione", "Acquedotto Valtiglione S.p.A."),
    ("Acquedotto della Piana", "Acquedotto della Piana S.p.A."),
    ("Acqua Novara", "Acqua Novara.VCO S.p.A."),
    ("Idrablu", "Idrablu S.p.A."),
    ("Cordar Biella", "Cordar Biella Servizi S.p.A."),
    ("BIELLA SERVIZI", "Cordar Biella Servizi S.p.A."),
    ("Cordar Valsesia", "Cordar Valsesia S.p.A."),
    ("VALSESIA", "Cordar Valsesia S.p.A."),
    ("SII S.p.A.", "SII S.p.A."),
    ("AM+ S.p.A.", "AM+ S.p.A."),
    ("ASM Vercelli", "ASM Vercelli S.p.A."),
    ("ACDA", "ACDA S.p.A. (Co.Ge.S.I.)"),
    ("ALSO", "CALSO S.p.A. (Co.Ge.S.I.)"),
    ("CALSO", "CALSO S.p.A. (Co.Ge.S.I.)"),
    ("Alpi Acque", "Alpi Acque S.p.A. (Co.Ge.S.I.)"),
    ("Alse", "ALSE S.p.A. (Co.Ge.S.I.)"),
    ("Mondo Acqua", "Mondo Acqua S.p.A. (Co.Ge.S.I.)"),
    ("SISI", "SISI S.r.l. (Co.Ge.S.I.)"),
    ("INFERNOTTO", "Infernotto Acqua S.r.l. (Co.Ge.S.I.)"),
    ("Egea Acque", "Egea Acque S.p.A. (AETA)"),
    ("ASP S.p.A.", "ASP S.p.A. (Asti)"),
    ("Amag", "Amag S.p.A."),
    ("Gestione Acqua", "Gestione Acqua S.p.A."),
    ("SMAT", "SMAT S.p.A."),
]
ECON = re.compile(r"ECONOMIA|economia")
rec = re.compile(
    r"^\s*(?:(\d{1,3})\s+)?(.+?)\s{2,}(\d{6})\s+([A-Z]{2})\s+"
    r".*?([1-5]\.\s*(?:Montagna|Collina|Pianura|Altro)[a-zA-Z ]*?)(?:\s{2,}(.*))?$")


def norm(text):
    t = re.sub(r"\s+", " ", text).strip()
    if ECON.search(t):
        return "Comune in economia"
    if "Cooperativa Acqua Potabile" in t:
        return "Società Cooperativa Acqua Potabile di Chiaverano e Bienca"
    best = None
    for frag, name in OPS:
        if frag in t and (best is None or len(frag) > len(best[0])):
            best = (frag, name)
    return best[1] if best else t


rows = {}
for n in range(1, 7):
    lines = (HERE / f"ato{n}.txt").read_text().split("\n")
    recs = []
    for i, l in enumerate(lines):
        m = rec.match(l)
        if m and m.group(3)[:3] in PREF:
            recs.append((i, m.group(2).strip(), m.group(3), (m.group(6) or "").strip()))
    for j, (i, name, code, cell) in enumerate(recs):
        if not cell:
            lo = recs[j - 1][0] + 1 if j > 0 else 0
            hi = recs[j + 1][0] if j + 1 < len(recs) else len(lines)
            cand = []
            for k in list(range(i + 1, hi)) + list(range(lo, i)):
                m2 = rec.match(lines[k]) if k < len(lines) else None
                tail = (m2.group(6) or "").strip() if m2 else ""
                if not tail and len(lines[k]) > 100:
                    tail = lines[k][100:].strip()
                if tail and norm(tail) != tail.rstrip():
                    cand.append(tail)
                elif tail and any(f in tail for f in ("Acqua", "S.p.A", "S.r.l", "Co.Ge", "MONFERRATO", "Consorzio")):
                    cand.append(tail)
            cell = " ".join(dict.fromkeys(cand))
        rows.setdefault(code, {"ato": n, "name": name, "cell": cell, "gestore": norm(cell)})

print(len(rows), "comuni")
print(collections.Counter(v["ato"] for v in rows.values()))
c = collections.Counter(v["gestore"] for v in rows.values())
for k, v in c.most_common():
    print(f"{v:5d}  {k}")
json.dump(rows, open(HERE / "gestori_final.json", "w"), ensure_ascii=False, indent=0)
