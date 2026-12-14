"""Make every [original: ...] quote in IT_ITG2.csv verbatim.

The evidence column quotes the Italian (or English) of the sources. This script re-reads
the two PDFs, flattens their text, and replaces each quoted fragment by the exact character
run it occupies in the PDF, so that accents, apostrophes, dashes and spacing are the
source's own. Fragments that are not present as one contiguous run (table cells in the EGAS
plan, or my own joinings of separate items) are left untouched and must be written as
descriptions instead of quotes - see the README.

The PDFs are not committed (see .gitignore); download them first:

  curl -sL -o nprga07.pdf "https://autoritadibacino.region.sardegna.it/wp-content/uploads/2023/12/NPRGA_ALL_07_VOL_I_RELAZIONI.pdf"
  curl -sL -o ega_rel.pdf "https://www.egas.sardegna.it/trasparenza/ente_3/upload/trasp/20241220_DCIA_n._64_all.to_Relazione_PdA.pdf"
  pdftotext -layout nprga07.pdf nprga07.txt
  pdftotext -layout ega_rel.pdf ega_rel.txt

Run: python data/search/IT_ITG2/fix_quotes.py <dir with the two .txt files>
"""

import re
import sys
import unicodedata

import pandas as pd

HERE = __import__("pathlib").Path(__file__).resolve().parent


def flat(s):
    return re.sub(r"\s+", " ", s)


def deacc(s):
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    for a, b in [("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"'), ("–", "-"), ("—", "-")]:
        s = s.replace(a, b)
    return s.lower()


def rebuild(frag, sf, sd):
    frag = flat(frag).strip()
    fd = deacc(frag)
    i = sd.find(fd)
    if i < 0:
        for k in (60, 40, 25, 16):
            i = sd.find(fd[:k])
            if i >= 0:
                break
    if i < 0:
        return None
    n = 0
    j = i
    while j < len(sf) and n < len(fd):
        n += len(deacc(sf[j]))
        j += 1
    return sf[i:j]


def main(rawdir):
    raw = __import__("pathlib").Path(rawdir)
    N = flat((raw / "nprga07.txt").read_text(encoding="utf-8", errors="replace"))
    E = flat((raw / "ega_rel.txt").read_text(encoding="utf-8", errors="replace"))
    ND, ED = deacc(N), deacc(E)
    path = HERE.parent / "IT_ITG2.csv"
    d = pd.read_csv(path, dtype={"lau_id": str})
    miss = []
    for idx, r in d.iterrows():
        if r.status != "found":
            continue
        url = str(r.source_url)
        if "autoritadibacino" in url:
            sf, sd = N, ND
        elif "egas" in url:
            sf, sd = E, ED
        else:
            continue

        def repl(m):
            groups = []
            for p in re.split(r"\s*\.\.\.\s*", m.group(1)):
                if not p.strip():
                    continue
                pieces = []
                for q in re.split(r";", p):
                    if not q.strip():
                        continue
                    rb = rebuild(q, sf, sd)
                    pieces.append(rb if rb else q.strip())
                    if not rb:
                        miss.append((r.municipality, q[:60]))
                groups.append(" ... ".join(pieces))
            return "[original: " + " ... ".join(groups) + "]"

        d.at[idx, "evidence"] = re.sub(
            r"\[original: (.*?)\]", repl, str(r.evidence), flags=re.S)
    d.to_csv(path, index=False)
    print("fragments not found verbatim:", len(miss))
    for m in miss:
        print("  ", m)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/tmp/opencode")
