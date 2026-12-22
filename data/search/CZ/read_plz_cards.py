"""Build data/search/CZ_PLZ.csv: Plzeňský municipalities left `no source found` in CZ.csv because their web-app card
was never crawled ("not searched (time box)"), typed from those cards.

    python data/search/CZ/read_plz_cards.py <list folder> <card folder> <system folder>

<list folder> holds the 15 ORP card lists https://prvk.plzensky-kraj.cz/prvk/karty/prehled?id=<n> as o<n>.html;
<card folder> holds the cards https://prvk.plzensky-kraj.cz/prvk/karty/nahled?id=<uuid> as <uuid>.html (only those
of the municipalities concerned are needed); <system folder> holds the group-system list
https://prvk.plzensky-kraj.cz/prvk/nadobecni-systemy/prehled (all pages) as list*.html and the system cards
https://prvk.plzensky-kraj.cz/prvk/nadobecni-systemy/nahled?id=<uuid> as s_<uuid>.html.

Per card: "Popis stávajícího stavu" of section C.2 (current water supply), typed with classify_cards.kinds. A card
that names a group system or another place's vodovod as more than a minor or back-up supply is left untyped (the system's kind is
not stated there). No public supply ("zásobena z domovních studní") is Groundwater (household wells). Cards are
weighted by people connected (C.1 "Celkem", latest year up to 2025), parts without a number weigh 1; a kind needs more
than 50%, untyped parts counted.

Group systems: each system card lists its member municipalities with people connected (2015) and describes its sources
("Základní informace o SV"). A system whose description names only groundwater intakes (vrt, studna, prameniště,
zářez) or only surface water (řeka, nádrž, potok) gets that kind. SV Plzeň; Starý Plzenec - Blovice takes its water
from ÚV Plzeň and so has the kind of SV Plzeňská aglomerace (river Úhlava). A municipality's cards that name a group system are replaced by its people connected on each system it
belongs to, with that system's kind (untyped when the system has both).
"""
import html
import re
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
SEARCH = HERE.parent
sys.path.insert(0, str(HERE))
from classify_cards import kinds  # noqa: E402

URL = "https://prvk.plzensky-kraj.cz/prvk/karty/nahled?id={}"
OUT = SEARCH / "CZ_PLZ.csv"
GROUP = re.compile(r"skupinov\w* vodovod|\bSV\b|oblastn\w* vodovod|z vodovodu [A-ZČŘŠŽ]|přivaděč|"
                   r"napojen\w* na (vodovod|síť|řad) [A-ZČŘŠŽ]|vodovod\w* (města|obce) [A-ZČŘŠŽ]|dotován\w*")
MINOR = re.compile(r"z malé části|doplňkov\w*|v případě (potřeby|nouze|nedostatku)|havarijn\w*|záložn\w*|posilov\w*", re.I)
DROP = re.compile(r"zemědělsk|družstv|\bJ?ZD\b|\bareál|\bpodnik|\bfirm|rekreant|\bbyl[aoy]?\b|mimo provoz|"
                  r"nevyužív|odstaven|vyřazen", re.I)


def text(path):
    t = Path(path).read_text(encoding="utf-8", errors="ignore")
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", t, flags=re.S)
    t = html.unescape(re.sub(r"<[^>]+>", "\n", t))
    return re.sub(r"\n\s*\n+", "\n", re.sub(r"[ \t]+", " ", t))


def card(path):
    t = text(path)
    c2 = t[t.find("C.2 - Vodovody"):]
    m = re.search(r"Popis stávajícího stavu\n(.*?)\nC\.[34]", c2, re.S)
    d = " ".join(m.group(1).split()) if m else ""
    sents = [s for s in re.split(r"(?<=\.)\s+", d) if not DROP.search(s)]
    found, ev, hh, no_public = kinds(" ".join(sents))
    c1 = t[t.find("C.1 - Počet obyvatel připojených"):t.find("C.2 - Vodovody")]
    cm = re.search(r"\nCelkem\n((?:[^\n]*\n){7})", c1)
    vals = [v.strip().replace(" ", "").replace("\xa0", "") for v in cm.group(1).splitlines()[:6]] if cm else []
    nums = [int(v) for v in vals if v.isdigit()]
    kind, how, quote = "", "untyped", ""
    # a group-system sentence leaves the card untyped unless it says the system is only a minor or back-up supply
    grp = any(GROUP.search(s) and not MINOR.search(s) for s in sents)
    if len(found) == 1 and not grp:
        kind, how = found.pop(), "intakes"
        quote = ev[0][1] if ev else ""
    elif not found and no_public and not grp:
        kind, how = "Groundwater", "household"
        quote = next((s for s in sents if re.search(r"studn|vlastní\w* zdroj|nemá\w*[^.]*vodovod", s, re.I)), "")
    elif found:
        how = "both kinds"
    if kind and not quote:
        kind, how = "", "no quote"
    return dict(kind=kind, how=how, quote=quote, w=nums[-1] if nums else 0, desc=d, grp=grp)


SYS_GW = re.compile(r"\bvrt|\bstudn|prameniš|zářez|podzemn", re.I)
SYS_SW = re.compile(r"\břek[ay]\b|\břece\b|nádrž|potok|povrchov", re.I)
SYS_URL = "https://prvk.plzensky-kraj.cz/prvk/nadobecni-systemy/nahled?id={}"


def systems(folder):
    """Members (obec, people connected 2015) and kind of every group system."""
    ids = {}
    for f in sorted(Path(folder).glob("list*.html")):
        t = f.read_text(encoding="utf-8", errors="ignore")
        for m in re.finditer(r"datagrid-cell-title.*?<div>\s*(.+?)\s*</div>.*?nahled\?id=([0-9a-f-]+)", t, re.S):
            ids[m.group(2)] = m.group(1)
    rows = []
    for i, name in ids.items():
        t = text(Path(folder) / f"s_{i}.html")
        m = re.search(r"Základní informace o SV\n(.*?)(?:Bodové objekty|\Z)", t, re.S)
        d = " ".join(m.group(1).split()) if m else ""
        sents = re.split(r"(?<=\.)\s+", d)
        ks = {k for x in sents for k, rx in (("Groundwater", SYS_GW), ("Surface water", SYS_SW)) if rx.search(x)}
        kind = ks.pop() if len(ks) == 1 else ""
        quote = next((x for x in sents if x.startswith("Zdroj")), "")
        if kind and not quote:
            kind = ""
        tab = t[t.find("Počet připojených na vodovod (2015)"):t.find("Celkem\n")]
        lines = [x.strip() for x in tab.splitlines() if x.strip()]
        num = re.compile(r"\d[\d ]*")
        for j in range(len(lines) - 4):
            if not num.fullmatch(lines[j]) and all(num.fullmatch(x) for x in lines[j + 1:j + 5]):
                rows.append(dict(sys=name, sys_id=i, obec=lines[j], w=int(lines[j + 4].replace(" ", "")), kind=kind,
                                 quote=quote))
    sv = pd.DataFrame(rows)
    # ponytail: one known hand-over; add others here when a system card names another system's plant as its source
    for child, parent in {"SV Plzeň; Starý Plzenec - Blovice": "SV Plzeňská aglomerace"}.items():
        par = sv[sv.sys == parent].iloc[0]
        c = sv.sys == child
        assert sv[c].quote.iloc[0].startswith("Zdrojem vody pro SV je ÚV Plzeň"), child
        sv.loc[c, "quote"] = sv[c].quote + f" ({parent}: {par.quote})"
        sv.loc[c, "kind"] = par.kind
    return sv


def short(s, n=260):
    return s if len(s) <= n else s[:n].rsplit(" ", 1)[0] + " …"


def main(lists, cards, sysdir):
    sv = systems(sysdir)
    rows = []
    for f in Path(lists).glob("o*.html"):
        t = f.read_text(encoding="utf-8", errors="ignore")
        for m in re.finditer(r'href="/prvk/karty/nahled\?id=([0-9a-f-]+)">(CZ[\d.]+)</a>\s*-\s*([^<]+?)\s*</div>', t):
            n = re.match(r"(.*) \((.*)\)$", m.group(3).strip())
            rows.append(dict(id=m.group(1), code=m.group(2), part=n.group(1), obec=n.group(2), obec_code=m.group(2)[:20]))
    cl = pd.DataFrame(rows).drop_duplicates("id")

    reg = pd.read_csv(SEARCH.parent / "places_regional_average_communes.csv", dtype=str)
    plz = set(reg[(reg.country == "CZ") & reg.evidence.str.contains("Plzeňský kraj", na=False)].lau_id)
    cz = pd.read_csv(SEARCH / "CZ.csv", dtype=str).fillna("")
    todo = cz[cz.notes.str.contains("time box", regex=False) & cz.lau_id.isin(plz)]
    found = set()
    for f in SEARCH.glob("CZ_*.csv"):
        if f != OUT:
            d = pd.read_csv(f, dtype=str).fillna("")
            found |= set(d[d.status == "found"].lau_id)
    todo = todo[~todo.lau_id.isin(found)]
    # an obec name used by two municipalities of the kraj is ambiguous: both PRVK lists carry the obec name only
    amb = cl.drop_duplicates("obec_code").obec.value_counts()

    out = []
    for _, r in todo.iterrows():
        g = cl[cl.obec == r.municipality]
        if not len(g) or amb.get(r.municipality, 0) != 1:
            continue
        g = g[g.id.map(lambda i: (Path(cards) / f"{i}.html").exists())]
        if not len(g):
            continue
        g = pd.concat([g.reset_index(drop=True),
                       pd.DataFrame([card(Path(cards) / f"{i}.html") for i in g.id])], axis=1)
        g["w"] = g.w.where(g.w > 0, 1)
        mem = sv[sv.obec == r.municipality]
        if len(mem):
            g = g[~g.grp]
            g = pd.concat([g, pd.DataFrame(dict(code="SV", part=mem.sys, kind=mem.kind, how="system", quote=mem.quote,
                                                w=mem.w, id=mem.sys_id, grp=False))], ignore_index=True)
            g = g[g.w > 0]
        share = g.groupby("kind").w.sum() / g.w.sum()
        typed = share.drop("", errors="ignore")
        if not len(typed) or typed.max() <= 0.5:
            continue
        k = typed.idxmax()
        best = g[g.kind == k].sort_values("w", ascending=False).iloc[0]
        url = (SYS_URL if best.how == "system" else URL).format(best.id)
        label = best.part if best.how == "system" else f"card {best.code} {best.part}"
        note = (f"region-wide: PRVK Plzeňského kraje web-app cards (karty obcí, section C.2, and group-system cards); "
                f"{(g.kind == k).sum()} of {len(g)} card(s) or system(s) {k.lower()}, {share[k]:.0%} of people connected")
        if best.how == "system":
            note += f"; utility-level (group system {best.part}, people connected 2015)"
        if "household" in set(g[g.kind == k].how):
            note += "; household wells where there is no public supply"
        out.append(dict(country="CZ", lau_id=r.lau_id, municipality=r.municipality, population=r.population,
                        current_category="", current_value_type="", found_category=k, confidence="low",
                        evidence=f"{label}: '{short(best.quote)}'",
                        source_name="PRVK Plzeňského kraje, karty obcí a nadobecních systémů", source_url=url, year="",
                        status="found", notes=note, water_body="", water_body_lat="", water_body_lon=""))
    res = pd.DataFrame(out).sort_values("lau_id")
    res.to_csv(OUT, index=False)
    print(f"{len(todo)} time-boxed municipalities, {len(res)} rows written, "
          f"{res.population.astype(int).sum()} people; {res.found_category.value_counts().to_dict()}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
