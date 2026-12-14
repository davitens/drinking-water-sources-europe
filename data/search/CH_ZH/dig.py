#!/usr/bin/env python3
"""Discovery helper for the CH-ZH search (not part of the dataset itself).

For each municipality it queries the Swiss web search search.ch with two
phrasings, keeps the plausible utility/municipality pages, fetches them and
stores the sentences that mention where the water comes from. The output is a
digest for the researcher; every selected quote is checked again by opening
the page before it goes into CH_ZH.csv.

Usage:
    python3 dig.py Dübendorf Wetzikon ...
    python3 dig.py --all          # every municipality without a trinkwasser.ch row
Writes /tmp/opencode/zh_digest.json and prints one line per municipality.
"""
import json
import re
import sys
import time
from pathlib import Path

import requests
from bs4 import BeautifulSoup

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"
BASE = Path(__file__).resolve().parent
OUT = Path("/tmp/opencode/zh_digest.json")
KEY = re.compile(r"(grundwasser|quellwasser|quellen|seewasser|see\b|brunnen|trinkwasser|"
                 r"herkunft|gewinnt|gewonnen|bezieht|versorgt|prozent|%|seewasserwerk|"
                 r"pumpwerk|fassung|aufbereitet)", re.I)
SKIP = re.compile(r"wikipedia|20min|bluecommunity|aquasuisse|kanalhelden|karokanal|"
                  r"facebook|linkedin|youtube|instagram|search\.ch|zueriunterland|"
                  r"baublatt|etrends|gossweiler|deag\.ch|jaeckli|sanitaer|"
                  r"frauenpodium|gruene-|spendenverzeichnis|samaranatura|sinnspiel|"
                  r"zun-schweiz|pfaeffikon24|uster24|limmattaler|tagblatt|luzerner|"
                  r"thurgauer|bzbasel|solothurner|ortsgeschichte", re.I)


def search(query):
    try:
        r = requests.get("https://search.ch/web/", params={"q": query},
                         headers={"User-Agent": UA}, timeout=30)
        hits = re.findall(
            r'href="(//search\.ch/web/r/redirect\?[^"]+?)"[^>]*class="sl-gus-result-title"[^>]*>(.*?)</a>',
            r.text, re.S)
    except Exception:  # noqa: BLE001
        return []
    out = []
    for u, t in hits:
        m = re.search(r"https?://[^/]+.*$", u)
        if not m:
            continue
        title = BeautifulSoup(t, "html.parser").get_text(" ", strip=True)
        if not SKIP.search(m.group(0)):
            out.append({"url": m.group(0), "title": title})
    return out


def text_of(url):
    try:
        r = requests.get(url, headers={"User-Agent": UA}, timeout=30, allow_redirects=True)
        if r.status_code != 200 or "text/html" not in r.headers.get("content-type", ""):
            return None
        soup = BeautifulSoup(r.text, "html.parser")
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()
        return re.sub(r"\s+", " ", soup.get_text(" ", strip=True))
    except Exception:  # noqa: BLE001
        return None


def sentences(txt):
    parts = re.split(r"(?<=[.!?])\s+", txt)
    keep = [p for p in parts if KEY.search(p) and len(p) < 600]
    # Pages with shares often have the percentage in a separate element: keep
    # the sentence plus the next short fragment when a share is near it.
    return keep[:10]


def main():
    args = sys.argv[1:]
    if args == ["--all"]:
        import pandas as pd
        m = pd.read_csv(BASE / "municipalities.csv", dtype={"lau_id": str})
        old = pd.read_csv(BASE.parent.parent / "places_ch_communes.csv", dtype=str)
        names = m.loc[~m.lau_id.isin(set(old.lau_id)) & (m.is_lake_area == 0), "name"].tolist()
    else:
        names = args
    data = json.loads(OUT.read_text()) if OUT.exists() else {}
    for i, name in enumerate(names):
        if name in data and data[name].get("pages"):
            continue
        hits = []
        for q in [f'Wasserversorgung "{name}"', f'"{name}" Trinkwasser Herkunft']:
            hits += search(q)
            time.sleep(1.2)
        seen, cand = set(), []
        for h in hits:
            if h["url"] not in seen:
                seen.add(h["url"])
                cand.append(h)
        pages = []
        for h in cand[:6]:
            txt = text_of(h["url"])
            if txt:
                sents = sentences(txt)
                if sents:
                    pages.append({**h, "sentences": sents})
        data[name] = {"hits": hits, "pages": pages}
        print(f"{i + 1}/{len(names)} {name}: {len(cand)} candidates, {len(pages)} pages with text", flush=True)
        OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
