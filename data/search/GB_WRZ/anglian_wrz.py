#!/usr/bin/env python3
"""Download Anglian Water's WRMP24 WRZ summary PDFs (one per water resource zone) and pull out the
"Resource Zone geography" paragraph of each.

The live anglianwater.co.uk PDFs answer 403 to every non-browser client from here (Cloudflare bot
check), so the copies read are the Internet Archive's captures of the same URLs. Only the extracted
sentences are printed; the PDFs stay in /tmp.
"""
import json
import re
import subprocess
import sys
import time
from pathlib import Path

import requests

PDFS = Path("/tmp/opencode/pdfs/aw")
CDX = Path("/tmp/opencode/aw_wrz_docs.json")
BASE = ("https://www.anglianwater.co.uk/siteassets/household/corporate/wrmp24/wrmp24--wrz-reports/"
        "wrmp24-wrz-summary-%s-supporting-document.pdf")
UA = {"User-Agent": ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
                     "Chrome/131.0.0.0 Safari/537.36")}


def download(codes):
    PDFS.mkdir(parents=True, exist_ok=True)
    stamps = json.load(open(CDX))
    for code in codes:
        out = PDFS / f"{code}.pdf"
        if out.exists() and out.stat().st_size > 10000:
            continue
        url = f"https://web.archive.org/web/{stamps[code]}id_/{BASE % code}"
        for attempt in range(3):
            r = requests.get(url, headers=UA, timeout=180)
            if r.status_code == 200 and r.content[:4] == b"%PDF":
                out.write_bytes(r.content)
                print(code, len(r.content), flush=True)
                break
            print(code, "retry", r.status_code, flush=True)
            time.sleep(30)
        time.sleep(6)


def text(pdf):
    return subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True).stdout


def geography(txt):
    m = re.search(r"Resource Zone geography[^:]*:(.{80,1200}?)\n\s*\n", txt, flags=re.S)
    if not m:
        m = re.search(r"Resource Zone geography[^:]*:(.{80,900})", txt, flags=re.S)
    return re.sub(r"\s+", " ", m.group(1)).strip() if m else ""


if __name__ == "__main__":
    if sys.argv[1] == "get":
        download(sys.argv[2:])
    else:
        for pdf in sorted(PDFS.glob("*.pdf")):
            print("==", pdf.stem, "|", geography(text(pdf))[:600], "\n")
