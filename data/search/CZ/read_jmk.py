"""Group water-supply systems of Jihomoravský kraj (PRVK JMK, aktualizace k r. 2019, A.2 per územní celek).

    python3 data/search/CZ/read_jmk.py data/raw/jmk data/raw/jmk_members.csv data/raw/jmk_systems.txt

Each A2_0x file (pdftotext -layout) has
  * Tab. 3, the parts of every obec: order number (e.g. 118.01), name, PRVK code, obec code (= LAU ID), people 2017;
  * "Skupinový vodovod NNN – Name" sections: a table of member parts (order number, name, people 2017, % connected)
    followed by a description of the system's sources.
Writes one row per member part (with the obec code from Tab. 3) and, for reading, the source text of each system.
"""
import csv, re, sys, pathlib

raw, out, txt = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3]
PART = re.compile(r"^\s*(\d{2,4}\.\d{2})\s+(.+?)\s+CZ06\d\d\.\d{4}\.\d{3,5}\.\d{2}\s+(\d{6})\b")
SYS = re.compile(r"^\s*(Skupinový vodovod|Samostatný vodovod)\s+(\d{3})\s*[–-]\s*(.+?)\s*$")
MEM = re.compile(r"^\s*(\d{2,4}\.\d{2})\s+(.+?)\s+(\d{1,3}(?: \d{3})*|\d+)\s+(\d{1,3},\d{1,2})\s*%?(?:\s|$)")
rows, texts = [], []
for f in sorted(raw.glob("A2_0*.txt")):
    lines = f.read_text().splitlines()
    obec = {}
    for l in lines:
        m = PART.match(l)
        if m:
            obec[m.group(1)] = m.group(3)
    cur, body, seen = None, [], False
    for l in lines:
        m = SYS.match(l)
        if m and len(l.strip()) < 90:
            if cur:
                texts.append((cur, " ".join(body)))
            cur, body, seen = f"{f.stem[6:]} {m.group(2)} – {m.group(3)}", [], True
            continue
        if seen and re.match(r"^\s*3\.[2-9]\s", l):   # end of the current-state chapter (later chapters repeat the systems)
            if cur:
                texts.append((cur, " ".join(body)))
            cur = None
            break
        if not cur:
            continue
        m = MEM.match(l)
        if m:
            rows.append(dict(uc=f.stem[6:], system=cur, part=m.group(1), name=m.group(2).strip(),
                             people=m.group(3).replace(" ", ""), connected=m.group(4), lau_id=obec.get(m.group(1), "")))
        elif l.strip() and "strana" not in l and "AQUATIS" not in l:
            body.append(l.strip())
with open(out, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
with open(txt, "w") as fh:
    for s, b in texts:
        fh.write(f"## {s}\n{re.sub(r'  +', ' ', b)}\n")
print(len(rows), "member parts,", len({r['system'] for r in rows}), "systems,", sum(1 for r in rows if not r["lau_id"]), "without obec code")
