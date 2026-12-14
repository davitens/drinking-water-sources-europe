#!/usr/bin/env python3
"""Download Acqualatina (ATO4 Lazio Meridionale) per-comune water-quality sheets and
read the 'Approvvigionamento' (source) line of each.

The sheets are listed at https://www.acqualatina.it/qualita-dellacqua-per-comune/ .
Each /download/<slug>/ page carries a WordPress Download Manager id in ?wpdmdl=NNNNN.
Files are cached under /tmp/opencode/acq and NOT committed.
Output: data/search/IT_ITI4/acqualatina_sources.csv
"""
import csv
import re
import subprocess
import sys
import time
from pathlib import Path

OUT = Path(__file__).resolve().parent / "acqualatina_sources.csv"
CACHE = Path("/tmp/opencode/acq")

SLUGS = [
    "amaseno", "anzio", "anzio-lavinio", "aprilia", "aprilia-campoleone", "bassiano",
    "castelforte", "cisterna-di-latina", "cori", "fondi", "formia", "formia-centro-storico",
    "gaeta", "gaeta-lungomare", "giuliano-di-roma", "itri", "latina-nord", "latina-borghi-nord",
    "latina-sud", "lenola", "maenza", "minturno", "monte-san-biagio", "nettuno", "norma",
    "pontinia", "ponza", "priverno", "prossedi", "roccagorga", "roccamassima",
    "roccasecca-dei-volsci", "s-s-cosma-e-damiano", "sabaudia", "san-felice-circeo",
    "sermoneta", "sezze", "sonnino", "sperlonga", "spigno-saturnia", "terracina",
    "vallecorsa", "ventotene", "villa-s-stefano",
]


def get(url: str) -> bytes:
    return subprocess.run(["curl", "-sL", "--max-time", "60", url], capture_output=True).stdout


def main() -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    rows = []
    for slug in SLUGS:
        pdf = CACHE / f"{slug}.pdf"
        if not pdf.exists() or pdf.stat().st_size < 2000:
            page = get(f"https://www.acqualatina.it/download/{slug}/").decode("utf-8", "replace")
            m = re.search(r"wpdmdl=(\d+)", page)
            if not m:
                print("no wpdmdl", slug, file=sys.stderr)
                continue
            data = get(f"https://www.acqualatina.it/?wpdmdl={m.group(1)}")
            if not data.startswith(b"%PDF"):
                print("not a pdf", slug, file=sys.stderr)
                continue
            pdf.write_bytes(data)
            time.sleep(0.5)
        txt = subprocess.run(["pdftotext", "-layout", str(pdf), "-"],
                             capture_output=True, text=True).stdout
        head = " ".join(txt.split("\n")[:6])
        com = re.search(r"Comune di ([^(|]+?)(?:\s{2,}|$)", head)
        app = re.search(r"Approvvigionamento (.+?)(?:\s{2,}|Punto di prelievo|$)", head)
        rows.append({
            "slug": slug,
            "comune_on_sheet": com.group(1).strip() if com else "",
            "approvvigionamento": app.group(1).strip() if app else "",
            "url": f"https://www.acqualatina.it/download/{slug}/",
        })
        print(slug, "|", rows[-1]["comune_on_sheet"], "|", rows[-1]["approvvigionamento"])
    with OUT.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "->", OUT)


if __name__ == "__main__":
    main()
