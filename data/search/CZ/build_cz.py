"""Build data/search/CZ.csv from the regional PRVK municipality cards (region-wide pass).

    python3 data/search/CZ/read_cards.py data/raw data/raw/cz_cards.csv     # cards -> one row per card
    python3 data/search/CZ/build_cz.py data/raw/cz_cards.csv

Each region's Plán rozvoje vodovodů a kanalizací (PRVK, the statutory water-supply plan) has a card per municipality
or local part describing its current water supply. Per card (classify_cards.py):
  * the intakes its current-state text names: a card takes a kind only when all of them are of one kind;
  * a card naming no intake but a group system in systems.csv takes that system's kind (each system with its own
    sourced statement; utility-level);
  * a card saying there is no public supply (household wells only) counts as Groundwater, household wells.
Per municipality: the cards' kinds weighted by people connected to the public supply (card C.1 / D.1, latest year up
to 2025; weight 1 where the card gives none); a kind needs more than 50% of the weight, counting untyped cards in the
total, otherwise needs check.
"""
import re, sys, pathlib
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
from classify_cards import kinds  # noqa: E402

REGION = {"khk": "Královéhradeckého kraje", "msk": "Moravskoslezského kraje", "vys": "Kraje Vysočina",
          "ust": "Ústeckého kraje", "plz": "Plzeňského kraje", "kv": "Karlovarského kraje", "stc": "Středočeského kraje",
          "zl": "Zlínského kraje", "lbc": "Libereckého kraje"}
cards = pd.read_csv(sys.argv[1], dtype=str).fillna("")
systems = pd.read_csv(HERE / "systems.csv", dtype=str).fillna("")
lau = pd.read_csv(ROOT / "data/search/lau_2021_list.csv", dtype={"LAU_ID": str})
lau = lau[lau.CNTR_CODE == "CZ"].set_index("LAU_ID")

# Středočeský cards without a ZSJ code: the obec name, when it is unique among Czech LAU names
uniq = lau.LAU_NAME.value_counts()
byname = {n: i for i, n in lau.LAU_NAME.items() if uniq[n] == 1}
miss = (cards.lau_id == "") & cards.region.isin(["stc", "lbc"])
cards.loc[miss, "lau_id"] = cards.loc[miss, "obec_name"].map(byname).fillna("")
cards = cards[cards.lau_id.isin(lau.index)]


def short(s, n=300):
    s = s.strip()
    return s if len(s) <= n else s[:n].rsplit(" ", 1)[0] + " …"


def card_kind(text):
    """-> (kind or '', how, evidence sentence(s), system row or None)

    Intakes named in the text and group systems named in it are pooled: one kind among all of them gives the card's
    kind; a system marked 'no kind' (several kinds, no shares) leaves the card untyped."""
    found, ev, hh, no_public = kinds(text)
    hits = []
    for _, sy in systems.iterrows():
        m = re.search(sy.pattern, text)
        if m and not (sy.exclude and re.search(sy.exclude, text)):
            sent = next((s for s in re.split(r"(?<=\.)\s+", text) if re.search(sy.pattern, s)), m.group(0))
            hits.append((sy, sent))
    allk = set(found) | {sy.kind for sy, _ in hits}
    if "no kind" in allk:
        return "", "system without a majority", "; ".join(sy.system for sy, _ in hits if sy.kind == "no kind"), None
    if len(allk) == 1:
        k = allk.pop()
        if found:
            return k, "intakes", " / ".join(short(s, 220) for kk, s in ev[:2]), None
        sy, sent = hits[0]
        return k, "system", short(sent, 220), sy
    if allk:
        what = [short(s, 140) for kk, s in ev[:2]] + [sy.system for sy, _ in hits]
        return "", "intakes or systems of both kinds", " / ".join(what), None
    if no_public:
        s0 = next((s for s in re.split(r"(?<=\.)\s+", text) if re.search(r"studn|individuáln|vodovod", s, re.I)), text)
        return "Groundwater", "household", short(s0, 220), None
    return "", "no intake named", "", None


res = [card_kind(t) for t in cards.text]
cards["kind"] = [r[0] for r in res]
cards["how"] = [r[1] for r in res]
cards["ev"] = [r[2] for r in res]
cards["system"] = [r[3].system if r[3] is not None else "" for r in res]
cards["sys_quote"] = [r[3].quote if r[3] is not None else "" for r in res]
cards["sys_url"] = [r[3].source_url if r[3] is not None else "" for r in res]
w = pd.to_numeric(cards.connected, errors="coerce")
cards["w"] = w.where(w > 0, 1.0).fillna(1.0)
cards.to_csv(pathlib.Path(sys.argv[1]).with_name("cz_cards_typed.csv"), index=False)

rows = []
for lid, g in cards.groupby("lau_id"):
    reg = g.region.iloc[0]
    share = g.groupby("kind").w.sum() / g.w.sum()
    typed = share.drop("", errors="ignore")
    k = typed.idxmax() if len(typed) else ""
    base = dict(country="CZ", lau_id=lid, municipality=lau.loc[lid, "LAU_NAME"],
                population=int(lau.loc[lid, "POP_2021"]) if pd.notna(lau.loc[lid, "POP_2021"]) else "",
                current_category="", current_value_type="", water_body="", water_body_lat="", water_body_lon="")
    main = g[g.name.str.strip() == lau.loc[lid, "LAU_NAME"]]
    if (g.w == 1).all() and len(g) > 1 and len(main) == 1 and main.kind.iloc[0]:
        # no card gives people connected (Liberecký, Zlínský, Středočeský cards): the card of the main part, named
        # like the municipality, decides; it normally holds most of the people
        k, share = main.kind.iloc[0], pd.Series({main.kind.iloc[0]: 1.0})
        g = g.assign(kind=[k if i == main.index[0] else "" for i in g.index])
    if k and share[k] > 0.5:
        best = g[g.kind == k].sort_values("w", ascending=False).iloc[0]
        hows = sorted(set(g[g.kind == k].how))
        ev = f"PRVK card {best['name']}: '{best.ev}'"
        notes = (f"region-wide: PRVK {REGION[reg]} municipality cards (karty obcí); "
                 + (f"{(g.kind == k).sum()} of {len(g)} card(s) {k.lower()}, {share[k]:.0%} of people connected"
                    if not (g.w == 1).all() or len(g) == 1 else f"card of the main part {best['name']} ({len(g)} cards, no populations)"))
        if "system" in hows:
            sy = g[(g.kind == k) & (g.how == "system")].iloc[0]
            ev += f" System {sy.system}: {sy.sys_quote}"
            notes += f"; utility-level (group system {sy.system}, {sy.sys_url})"
        if "household" in hows:
            notes += "; household wells where there is no public supply"
        rows.append(dict(base, found_category=k, confidence="low", evidence=ev,
                         source_name=f"PRVK {REGION[reg]}, karty obcí", source_url=best.url, year="",
                         status="found", notes=notes))
    else:
        why = "; ".join(f"{r['name']}: {r.how}" + (f" ({short(r.ev, 120)})" if r.ev and not r.kind else "")
                        for _, r in g.sort_values("w", ascending=False).head(3).iterrows())
        rows.append(dict(base, found_category="", confidence="", evidence="", source_name="", source_url="", year="",
                         status="needs check" if len(typed) or (g.how != "no intake named").any() else "no source found",
                         notes=f"region-wide: PRVK {REGION[reg]} cards; no kind above 50% of people connected; {why}"))

# kraje without a readable card set: members of the group systems in the Ministry of Agriculture's PRVK ČR volumes
# (říjen 2007; read_mze.py), each system typed from its own section (CZ/systems_mze.csv)
MZE = {"pak": ("Pardubický kraj", "https://mze.gov.cz/public/portal/mze/-q363403---XJcLvN8G/cz053-pardubicky-kraj"),
       "olk": ("Olomoucký kraj", "https://eagri.cz/public/portal/-q363387---5Er6asCF/cz071-olomoucky-kraj"),
       "jck": ("Jihočeský kraj", "https://mze.gov.cz/public/portal/mze/-q363345---NZVisDf3/cz031-jihocesky-kraj")}
members = pd.read_csv(pathlib.Path(sys.argv[1]).with_name("mze_members.csv"), dtype=str).fillna("")
members = members[members.kraj.isin(MZE) & (members.planned == "")]
msys = pd.read_csv(HERE / "systems_mze.csv", dtype=str).fillna("").set_index(["kraj", "system"])
members["kind"] = [msys.loc[(k, sy), "kind"] if (k, sy) in msys.index else "no kind" for k, sy in zip(members.kraj, members.system)]
members["w"] = pd.to_numeric(members.supplied, errors="coerce").fillna(0)
members["obec"] = members.code.str[:-3]
mains = members[members.code.str.endswith(".01")].drop_duplicates("obec").set_index("obec").name
members["obec_name"] = members.obec.map(mains).fillna(members.name)
reg = pd.read_csv(ROOT / "data/places_regional_average_communes.csv", dtype=str)
reg = reg[reg.country == "CZ"].assign(kraj=lambda d: d.evidence.str.extract(r"Kraj average, ([^,]+),", expand=False))
kraj_of = dict(zip(reg.lau_id, reg.kraj))
done = {r["lau_id"] for r in rows}
for k, (kname, url) in MZE.items():
    names = lau[[kraj_of.get(i) == kname for i in lau.index]].LAU_NAME
    cnt = names.value_counts()
    idx = {n: i for i, n in names.items() if cnt[n] == 1}
    # LAUs not on the kraj average (towns with their own statement): by a name unique in Czechia
    idx.update({n: i for i, n in lau.LAU_NAME.items() if i not in kraj_of and uniq[n] == 1 and n not in idx})
    def find(n):
        # town parts are often written "Přerov I - město", "Strakonice I", "Svitavy - Předměstí"
        for c in (n, re.sub(r"\s+[IVX]+\b.*$", "", n), re.sub(r"\s+[–-]\s.*$", "", n)):
            if c in idx:
                return idx[c]
    g_all = members[members.kraj == k].assign(lau_id=lambda d: d.obec_name.map(find))
    for lid, g in g_all.dropna(subset=["lau_id"]).groupby("lau_id"):
        if lid in done:
            continue
        pop = lau.loc[lid, "POP_2021"]
        share = g.groupby("kind").w.sum() / max(g.w.sum(), 1)
        typed = share.drop("no kind", errors="ignore")
        kk = typed.idxmax() if len(typed) else ""
        sy = g[g.kind == kk].groupby("system").w.sum().idxmax() if kk else g.system.iloc[0]
        cover = g.w.sum() / pop if pop and pop > 0 else 0
        base = dict(country="CZ", lau_id=lid, municipality=lau.loc[lid, "LAU_NAME"], population=int(pop) if pd.notna(pop) else "",
                    current_category="", current_value_type="", water_body_lat="", water_body_lon="")
        label = re.sub(r"^\S+\s+[–-]\s+|^\d(\.\d+)+\s+", "", sy)
        if kk and share[kk] > 0.5 and cover >= 0.5:
            q = msys.loc[(k, sy)]
            rows.append(dict(base, found_category=kk, confidence="low",
                             evidence=f"MZe PRVK ČR {kname} (2007) lists {', '.join(g.name.head(4))} ({int(g.w.sum())} people supplied) under {label}. Its sources: {q.quote}",
                             source_name=f"MZe, Plán rozvoje vodovodů a kanalizací území ČR, {kname} (říjen 2007)", source_url=url,
                             year="2007", status="found", water_body=q.water_body,
                             notes=f"region-wide: MZe PRVK ČR {kname} (2007), members of the group systems; {share[kk]:.0%} of the listed people on {kk.lower()} systems; utility-level (group system {label}); listed people {cover:.0%} of 2021 population"))
        else:
            why = (f"{share.get('no kind', 0):.0%} of the listed people on systems without one kind" if not kk or share[kk] <= 0.5
                   else f"group systems list only {cover:.0%} of the 2021 population (local supplies not described)")
            rows.append(dict(base, found_category="", confidence="", evidence="", source_name="", source_url="", year="",
                             status="needs check", water_body="",
                             notes=f"region-wide: MZe PRVK ČR {kname} (2007), group system {label}; {why}"))
    done = {r["lau_id"] for r in rows}

# Jihomoravský kraj: members of the group systems in the kraj's PRVK update 2019 (A.2 per územní celek, read_jmk.py),
# each system typed from its own description (CZ/systems_jmk.csv); parts weighted by people connected (2017)
JMK = "https://jmk.cz/archiv/ozp/PRVK_JMK/A_TextovaTabulkovaCast/A2_PopisyNadobecnichSystemu/A2_0{}_{}.pdf"
UC_NO = {"UC_Blansko": 1, "UC_Brno-mesto": 2, "UC_Brno-venkov": 3, "UC_Breclav": 4, "UC_Hodonin": 5, "UC_Vyskov": 6, "UC_Znojmo": 7}
jm = pd.read_csv(pathlib.Path(sys.argv[1]).with_name("jmk_members.csv"), dtype=str).fillna("")
jsys = pd.read_csv(HERE / "systems_jmk.csv", dtype=str).fillna("").set_index("system")
jm["kind"] = jm.system.map(jsys.kind).fillna("no kind")
jm["w"] = pd.to_numeric(jm.people, errors="coerce").fillna(0) * pd.to_numeric(jm.connected.str.replace(",", "."), errors="coerce").fillna(100) / 100
for lid, g in jm[jm.lau_id.isin(lau.index) & ~jm.lau_id.isin(done)].groupby("lau_id"):
    pop = lau.loc[lid, "POP_2021"]
    share = g.groupby("kind").w.sum() / max(g.w.sum(), 1)
    typed = share.drop("no kind", errors="ignore")
    kk = typed.idxmax() if len(typed) else ""
    sy = g[g.kind == kk].groupby("system").w.sum().idxmax() if kk else g.system.iloc[0]
    cover = g.w.sum() / pop if pop and pop > 0 else 0
    uc = g.uc.iloc[0]
    label = sy.split(" ", 1)[1]
    url = JMK.format(UC_NO[uc], uc)
    base = dict(country="CZ", lau_id=lid, municipality=lau.loc[lid, "LAU_NAME"], population=int(pop) if pd.notna(pop) else "",
                current_category="", current_value_type="", water_body_lat="", water_body_lon="")
    if kk and share[kk] > 0.5 and cover >= 0.5:
        q = jsys.loc[sy]
        rows.append(dict(base, found_category=kk, confidence="low",
                         evidence=f"PRVK JMK (update 2019), A.2 {uc[3:]}: {', '.join(g.name.head(4))} ({int(g.w.sum())} people connected, 2017) on skupinový vodovod {label}. Its sources: {q.quote}",
                         source_name=f"PRVK Jihomoravského kraje, aktualizace k r. 2019, A.2 Popisy nadobecních systémů ({uc[3:]})",
                         source_url=url, year="2017", status="found", water_body=q.water_body,
                         notes=f"region-wide: PRVK Jihomoravského kraje 2019, members of the group systems; {share[kk]:.0%} of the people connected on {kk.lower()} systems; utility-level (group system {label}); people connected {cover:.0%} of 2021 population"))
    else:
        why = (f"{share.get('no kind', 0):.0%} of the people connected on systems without one kind" if not kk or share[kk] <= 0.5
               else f"group systems connect only {cover:.0%} of the 2021 population (independent supplies are described in the municipality cards, not read)")
        rows.append(dict(base, found_category="", confidence="", evidence="", source_name="", source_url="", year="",
                         status="needs check", water_body="",
                         notes=f"region-wide: PRVK Jihomoravského kraje 2019, group system {label}; {why}"))
done = {r["lau_id"] for r in rows}

# gap pass: single-municipality statements (CZ/gap.csv) replace the region-wide rows (a statement about the
# municipality itself is stronger than a kind inferred from its group system or cards)
gap = pd.read_csv(HERE / "gap.csv", dtype=str).fillna("").set_index("lau_id")
for r in rows:
    if r["lau_id"] in gap.index:
        g = gap.loc[r["lau_id"]]
        r.update(found_category=g.found_category, confidence=g.confidence, evidence=g.evidence, source_name=g.source_name,
                 source_url=g.source_url, year=g.year, status="found", notes=g.notes, water_body=g.water_body)
MISSING = {k: f"region-wide: not on a group system listed in {src}; local supplies are described only in the municipality cards (not read)"
           for k, src in [("Pardubický kraj", "MZe PRVK ČR Pardubický kraj (2007)"), ("Olomoucký kraj", "MZe PRVK ČR Olomoucký kraj (2007)"),
                          ("Jihočeský kraj", "MZe PRVK ČR Jihočeský kraj (2007)"), ("Jihomoravský kraj", "PRVK Jihomoravského kraje 2019, A.2")]}
done = {r["lau_id"] for r in rows}
for lid, r in lau.iterrows():
    if lid in gap.index and lid not in done:
        g = gap.loc[lid]
        rows.append(dict(country="CZ", lau_id=lid, municipality=r.LAU_NAME,
                         population=int(r.POP_2021) if pd.notna(r.POP_2021) else "", current_category="",
                         current_value_type="", found_category=g.found_category, confidence=g.confidence,
                         evidence=g.evidence, source_name=g.source_name, source_url=g.source_url, year=g.year,
                         status="found", notes=g.notes, water_body=g.water_body, water_body_lat="", water_body_lon=""))
    elif lid not in done:
        rows.append(dict(country="CZ", lau_id=lid, municipality=r.LAU_NAME,
                         population=int(r.POP_2021) if pd.notna(r.POP_2021) else "", current_category="",
                         current_value_type="", found_category="", confidence="", evidence="", source_name="",
                         source_url="", year="", status="no source found",
                         notes=MISSING.get(kraj_of.get(lid), "not searched (time box): no readable PRVK card for it (see CZ_README.md)"),
                         water_body="", water_body_lat="", water_body_lon=""))
cols = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type", "found_category",
        "confidence", "evidence", "source_name", "source_url", "year", "status", "notes", "water_body", "water_body_lat",
        "water_body_lon"]
df = pd.DataFrame(rows)[cols].sort_values("lau_id")
df.to_csv(ROOT / "data/search/CZ.csv", index=False)
p = pd.to_numeric(df.population, errors="coerce")
print(df.status.value_counts().to_string())
print(df[df.status == "found"].found_category.value_counts().to_string())
print(f"found population {p[df.status == 'found'].sum() / p.sum():.1%}")
