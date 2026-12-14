#!/usr/bin/env python3
"""Read the Gran Consiglio's act search for Ticino drinking-water subsidy messages.

    python data/search/CH_TI/gc_act_search.py "approvvigionamento idrico"
    python data/search/CH_TI/gc_act_search.py --pdf 7097            # print a message as text

Why: the canton keeps no open register of where each comune's drinking water comes from (the PCAI
comprensorio reports are unpublished). What *is* online is the Gran Consiglio's series of subsidy
messages, one per subsidised supply work, whose chapters «Situazione iniziale delle opere» name the
springs, wells or lake intakes of the comuni concerned. This script lists the whole series and, with
`--pdf`, downloads one message and prints its text (PDFs are text, not scans, and open with a plain
`curl`; `www4.ti.ch` answers a bot challenge to browser user agents, so no browser agent is sent).

The search page is server-rendered; the query parameter is `user_gcparlamento_pi8[ricerca]` and the
pagination parameter `start` is ignored by the current server, so page 1 repeats. Everything is
written under /tmp — no page is committed (CONTRIBUTING.md).
"""
import html
import re
import subprocess
import sys
import urllib.parse
from pathlib import Path

SEARCH = ("https://www4.ti.ch/poteri/gc/ricerca-messaggi-e-atti/ricerca/risultati"
          "?user_gcparlamento_pi8%5Bricerca%5D=")
UA = "curl/8"
OUT = Path("/tmp/opencode/ch_ti_gc")
META = re.compile(r"^(Messaggio|Interrogazione|Interpellanza|Mozione|Iniziativa|Risoluzioni|"
                  r"Pianificazione|Progetto|Petizione|Ricorso|Domanda)\s+\S+")


def get(url, out=None):
    cmd = ["curl", "-sL", "-m", "90", "-A", UA, url]
    if out:
        subprocess.run(cmd + ["-o", str(out)], check=False)
        return ""
    return subprocess.run(cmd, capture_output=True, text=True, errors="replace").stdout


def search(query):
    """Return [(act number, PDF url)] for one query, in the page's own order.

    The server interleaves each item's title and number in a layout that does not survive tag
    stripping in a readable order, so the title is not extracted: the PDF's first page prints
    «Messaggio N» and the title together, which is the pairing that matters.
    """
    h = get(SEARCH + urllib.parse.quote_plus(query))
    seg = h[h.rfind("</form>"):]
    # one block per act, delimited by its detail link; the number is the block's «Messaggio N» line
    items = []
    for block in re.split(r'(?=<a[^>]*dettaglio\?)', seg)[1:]:
        lines = [html.unescape(x).strip() for x in re.sub(r"<[^>]+>", "\n", block).split("\n")
                 if x.strip()]
        num = next((x for x in lines if META.match(x)), "")
        pdf = re.search(r'href="(https://www4\.ti\.ch/user_librerie/php/GC/allegato\.php\?allid=\d+)"',
                        block)
        items.append((num, pdf.group(1) if pdf else ""))
    return items


def pdf_text(allid):
    OUT.mkdir(parents=True, exist_ok=True)
    f = OUT / f"allid{allid}.pdf"
    get(f"https://www4.ti.ch/user_librerie/php/GC/allegato.php?allid={allid}", out=f)
    txt = subprocess.run(["pdftotext", "-layout", str(f), "-"], capture_output=True, text=True,
                         errors="replace").stdout
    return txt


def main():
    args = sys.argv[1:]
    if args and args[0] == "--pdf":
        print(pdf_text(args[1]))
        return
    query = args[0] if args else "approvvigionamento idrico"
    items = search(query)
    print(f"{len(items)} acts for «{query}»")
    print("The act's number and its PDF; the title is printed on the PDF's first page.")
    for num, pdf in items:
        print(f"{num:26s} {pdf}")


if __name__ == "__main__":
    main()
