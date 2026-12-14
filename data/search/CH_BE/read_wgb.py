#!/usr/bin/env python3
"""Read the per-municipality "Information zum Trinkwasser" (TBDV Art. 5) sheets of the
Wasserversorgung Gemeindeverband Blattenheid (WGB), a .docx per member municipality at
https://www.blattenheid.ch/wasserqualitaet-gemeinden/

Each sheet carries the origin table
    Anteil in % | Herkunft
    91.0        | Quellen Blattenheid, Blumenstein
    9.0         | Grundwasser Amerikaegge, Uetendorf (WARET AG)

which is the municipality's own yearly information notice, i.e. the best evidence available.

Writes wgb_trinkwasser.csv next to this script.  Nothing is downloaded into the repository.
"""
import io
import re
import zipfile
from pathlib import Path

import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
BASE = "https://www.blattenheid.ch"
PAGE = BASE + "/wasserqualitaet-gemeinden/"
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) research"}


def docx_text(url):
    r = requests.get(url, timeout=60, headers=UA)
    r.raise_for_status()
    z = zipfile.ZipFile(io.BytesIO(r.content))
    xml = z.read("word/document.xml").decode("utf-8")
    xml = xml.replace("</w:p>", "\n")
    xml = re.sub(r"<w:tab[^>]*/>", "\t", xml)
    return re.sub(r"<[^>]+>", "", xml)


def main():
    page = requests.get(PAGE, timeout=60, headers=UA).text
    docs = re.findall(r'href="([^"]*\.docx)"', page)
    rows = []
    for href in docs:
        url = href if href.startswith("http") else BASE + href
        name = url.rsplit("/", 1)[-1].removesuffix(".docx")
        txt = docx_text(url)
        lines = [l.strip() for l in txt.splitlines() if l.strip()]
        date = ""
        for l in lines[:8]:
            m = re.search(r"(\d{1,2}\.\d{1,2}\.\d{4})", l)
            if m:
                date = m.group(1)
        # the share table: a number line followed by a "Quellen…"/"Grundwasser…"/"See…" line
        shares = []
        for i, l in enumerate(lines):
            if re.fullmatch(r"\d{1,3}([.,]\d)?", l) and i + 1 < len(lines):
                src = lines[i + 1]
                if re.match(r"(Quellen?|Grundwasser|Seewasser|Zugekauft)", src):
                    shares.append((float(l.replace(",", ".")), src))
        rows.append({"commune_sheet": name, "date": date, "url": url,
                     "shares": " | ".join(f"{v}% {s}" for v, s in shares)})
        print(f"{name:28s} {date:12s} {rows[-1]['shares']}")
    pd.DataFrame(rows).to_csv(HERE / "wgb_trinkwasser.csv", index=False)


if __name__ == "__main__":
    main()
