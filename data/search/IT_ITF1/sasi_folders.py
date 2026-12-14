#!/usr/bin/env python3
"""List the per-comune folders of the SASI lab-report archive (public Google Drive).

Used to obtain the folder ids that round2.py cites for the 14 SASI comuni:

    python data/search/IT_ITF1/sasi_folders.py            # 2026 edition
    python data/search/IT_ITF1/sasi_folders.py 2025       # 2025 edition

The archive is linked from https://sasispa.it/qualita-dellacqua/ ("Le nostre sorgenti sono…
Dati 2025 / Dati 2026"). One folder per comune, each holding "Controlli Interni SASI SpA"
(one sub-folder per month, the reports quoting the spring and the reservoir outlet) and
"Controlli Esterni ASL2" (network samples only, no source).
"""
import html
import re
import subprocess
import sys
import time

ROOTS = {
    "2026": "1lWOKPbtMmOsRU_qAqXBrv8MocUxdADCH",
    "2025": "1fsScBn0GD4mRC_PqmY1bZ8oterVeKhDg",
}


def kids(fid, tries=3):
    url = f"https://drive.google.com/embeddedfolderview?id={fid}#list"
    for k in range(tries):
        out = subprocess.run(["curl", "-sL", "--max-time", "40", "-A", "Mozilla/5.0", url],
                             capture_output=True, text=True).stdout
        found = [(i, html.unescape(re.sub("<[^>]+>", "", n)).strip())
                 for i, n in re.findall(
                     r'href="https://drive.google.com/(?:drive/folders|file/d)/([^"/?]+)[^"]*"'
                     r'[^>]*>(.*?)</a>', out, re.S)]
        if found or "flip-entry" in out:
            return found
        time.sleep(2 + 2 * k)
    return []


if __name__ == "__main__":
    year = sys.argv[1] if len(sys.argv) > 1 else "2026"
    for fid, name in sorted(kids(ROOTS[year]), key=lambda x: x[1]):
        print(f"{name}\thttps://drive.google.com/drive/folders/{fid}")
