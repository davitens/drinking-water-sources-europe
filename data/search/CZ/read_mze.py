"""Members of the group water-supply systems in the Ministry of Agriculture's PRVK ČR kraj volumes (říjen 2007).

    python3 data/search/CZ/read_mze.py data/raw/mze data/raw/mze_members.csv

Each volume (pdftotext -layout of the kraj PDF, saved as <kraj>.txt) has tables "Přehled obcí napojených na ..." with
one row per municipality part: PRVKUK code, name, planned connection year (only for parts not yet connected), people
supplied. The system a row belongs to is the last section heading (1.2.x) or table sub-heading line above it.
"""
import csv, re, sys, pathlib

raw, out = pathlib.Path(sys.argv[1]), sys.argv[2]
ROW = re.compile(r"^\s*(CZ0\d\d\.\d{4}\.\d{4}\.\d{4}\.\d{2})\s+(.+?)\s{2,}(?:(\d{4})\s+)?([\d ]*\d)\s*(.*)$")
# HEAD = re.compile(r"^\s*(?:\d{4}\.\d{2}|\d{8}|S[VK]\s+\S+|[A-ZÚ]{2,}\S*)\s*[–-]\s*\S.*$|^\s*(?:skupinov|vodárensk|samostatn)", re.I)
SUB = re.compile(r"^\s*(?:(?:\d{4}\.\d{2}|\d{8}|SV|KSKM|SVBS|PSV|BKDZH|VOVEVRA|HUPE)\s*[–-]|SV\s+\S+\s+[–-]|(?:OP-|OZ-)?SK-[A-Z]{2}\.|[A-ZŽŠČŘÚ][\w.]{1,12}\s+[–-]\s+(?:skupinov|vodovod|Posázav|Úvalsk))")
rows = []
for f in sorted(raw.glob("*.txt")):
    if len(f.stem) != 3:
        continue
    # the PDFs' fonts map ž/Ž/ů to ţ/Ţ/ŧ
    lines = f.read_text().translate(str.maketrans("ţŢŧ", "žŽů")).splitlines()
    # the water-supply chapter: from the first table to the chapter "2 KANALIZACE" after the contents page
    start = next(i for i, l in enumerate(lines) if "Kód PRVKUK" in l)
    end = next((i for i in range(start, len(lines)) if re.match(r"^\s*2\s+KANALIZACE\s*$", lines[i])), len(lines))
    system, intable = "", False
    for line in lines[start:end]:
        if "Kód PRVKUK" in line:
            intable = True
            continue
        m = ROW.match(line)
        if m and intable:
            code, name, year, pop, note = m.groups()
            rows.append(dict(kraj=f.stem, system=system, code=code, name=name.strip(), planned=year or "",
                             supplied=pop.replace(" ", ""), note=note.strip()))
        elif re.match(r"^\s*1\.2\.\d+(?:\.\d+)?\s+[A-ZŽŠČŘÚV]", line) and len(line.strip()) < 110:
            system = re.sub(r"\s+", " ", line.strip())
        elif intable and SUB.match(line) and len(line.strip()) < 110:
            system = re.sub(r"\s+", " ", line.strip())
with open(out, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)
print(len(rows), "rows")
