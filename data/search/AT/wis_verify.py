#!/usr/bin/env python3
"""Check, per Tyrolean supply plant, whether its water right is public supply.

The extract of a reservoir or supply plant names the water right it belongs to
("Teil von: VZ Halbeis (3/3115 WVA Vögelsberg)") and links that plant. Its own
page states the operator and the purpose:

    Name: 3/2919 WVA Knabl
    Typ: Versorgungsanlage - Trinkwasser für Private
    Name und Anschrift der Personen des Wasserrechtes: Stefan Knabl

    Name: 3/3115 WVA Vögelsberg
    Typ: Versorgungsanlage - Trinkwasser für eine Gemeinde
    ...: Marktgemeinde Wattens

So only a water right whose purpose is a municipality, a cooperative or an
association is a public drinking-water supply; "für Private" and "für Einzelne"
are farm or estate supplies and must not type a municipality.

Writes /tmp/opencode/wis_supply.json:  anl_id -> {wva_id, wva_name, wva_typ,
berechtigter, public}.  Fetches only what is not cached yet.
"""
import json
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wis_crawl  # noqa: E402

OUT = os.path.join(os.environ.get("AT_WORK", "/tmp/opencode"), "wis_supply.json")
CACHE = os.path.join(os.environ.get("AT_WORK", "/tmp/opencode"), "wis_cache", "tirol")
BASE = wis_crawl.PROV["tirol"]["base"]
HARVEST = os.path.join(os.environ.get("AT_WORK", "/tmp/opencode"), "tirol_harvest.json")
HARVEST2 = os.path.join(os.environ.get("AT_WORK", "/tmp/opencode"), "tirol_harvest2.json")

# A public drinking-water supply is a municipality, a cooperative or an
# association; "für Private" / "für Einzelne" / "für einen Betrieb" are farm,
# estate or business rights and never type a municipality.
PUBLIC = re.compile(r"für eine Gemeinde|für Gemeinden|für eine Stadt|für die Stadt|"
                    r"für einen Verband|für eine Genossenschaft|für eine "
                    r"Wassergenossenschaft|für einen Gemeindeverband|für eine "
                    r"Marktgemeinde", re.I)
PRIVAT = re.compile(r"für Private|für Einzelne|betriebliche|für ein Unternehmen|"
                    r"für einen Betrieb|für industrielle", re.I)


def wva_node(plant):
    for anl, name in plant.get("tree") or []:
        if not name or name in ("PDF-Auszug", "PDF-Auszug ", "Baum ausblenden",
                               "Bilder einblenden", "Baum einblenden"):
            continue
        if re.search(r"\bWVA\b|Wasserversorgung", name):
            return anl, name
    return None, None


def main():
    st = json.load(open(HARVEST))
    st2 = json.load(open(HARVEST2)) if os.path.exists(HARVEST2) else {"plants": {}}
    out = json.load(open(OUT)) if os.path.exists(OUT) else {}
    todo = {}
    for s in (st, st2):
        for anl, f in s["plants"].items():
            if not f.get("gde"):
                continue
            nid, nname = wva_node(f)
            if not nid or nid in out:
                continue
            todo[nid] = nname

    def work(item):
        nid, nname = item
        page = wis_crawl.fetch(BASE, CACHE, nid)
        if not page or "nicht in der Kategorie Wasserbuch" in page:
            return nid, dict(wva_id=nid, wva_name=nname, public=False,
                             error="not public")
        f = wis_crawl.parse(page)
        typ = f.get("typ") or ""
        pub = bool(PUBLIC.search(typ)) and not PRIVAT.search(typ)
        return nid, dict(wva_id=nid, wva_name=f.get("name") or nname,
                         wva_typ=typ, berechtigter=f.get("berechtigter") or "",
                         public=pub)

    items = list(todo.items())
    print("%d water rights to check" % len(items), flush=True)
    with ThreadPoolExecutor(max_workers=5) as pool:
        for n, (nid, rec) in enumerate(pool.map(work, items), 1):
            out[nid] = rec
            if n % 25 == 0:
                json.dump(out, open(OUT, "w"), ensure_ascii=False, indent=1)
                print("%d/%d" % (n, len(items)), flush=True)
    json.dump(out, open(OUT, "w"), ensure_ascii=False, indent=1)
    pub = sum(1 for v in out.values() if v.get("public"))
    print("done: %d water rights, %d public supply" % (len(out), pub))


if __name__ == "__main__":
    main()
