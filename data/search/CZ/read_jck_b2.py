"""Build data/search/CZ_CZ03.csv: Jihočeský municipalities still open in CZ.csv, typed from the PRVK Jihočeského kraje
annex B.2 "Popis vodovodů a kanalizací měst a obcí" (per správní obvod, 2004, Změna č.2 05.2008).

    python data/search/CZ/read_jck_b2.py <dir with the B.2 PDFs named <ku_file id>.pdf>

The files are https://www.kraj-jihocesky.cz/ku_file/<id>/0 for ids 35157-35173, one per správní obvod 3101-3117
(Blatná, České Budějovice, Český Krumlov, Dačice, Jindřichův Hradec, Kaplice, Milevsko, Písek, Prachatice, Soběslav,
Strakonice, Tábor, Trhové Sviny, Třeboň, Týn nad Vltavou, Vimperk, Vodňany). Each has one description per local part (code
SSSS_OOO_PP, PP 00 = the municipality's main part). Per part, the "Vodovod" text before the "******" mark (after it come
the proposals) is typed with classify_cards.kinds, as the PRVK cards are. Per municipality the parts are weighted by
people supplied ("Zásobených obyvatel ...", else people registered; when the main part gives neither, it alone decides; other parts without a number weigh 1); a kind needs more than 50% of the weight,
untyped parts counted. Only municipalities that are not `found` in CZ.csv or another CZ_ file are written.

Group supply: a part fed by the Vodárenská soustava jižní Čechy (VSJČ, "se zdrojem vody nádrž Římov", B.2 Jindřichův
Hradec) and naming no own intake is Surface water. A part naming any other group system or another place's vodovod is
left untyped (its kind is that system's, which the part does not state). Jindřichův Hradec, fed by both, is set from its
own figures (Bukovsko boreholes 80 l/s, Římov 30 l/s).
"""
import re
import sys
from pathlib import Path

import pandas as pd
import pypdf

HERE = Path(__file__).resolve().parent
SEARCH = HERE.parent
sys.path.insert(0, str(HERE))
from classify_cards import kinds  # noqa: E402

IDS = [*range(35157, 35159), *range(35159, 35167), *range(35167, 35174)]
URL = "https://www.kraj-jihocesky.cz/ku_file/{}/0"
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type", "found_category",
        "confidence", "evidence", "source_name", "source_url", "year", "status", "notes", "water_body",
        "water_body_lat", "water_body_lon"]
HEAD = re.compile(r"\n\s*(\d{4}_\d{3}_\d{2})[\s_]+([^\n]+?)\s*\n(?:\s*\n)*\s*[Pp]odklady")
VSJC = re.compile(r"[Vv]odárensk\w* soustav\w* [Jj]ižní\w* Čech|[Jj]ihočesk\w* vodárensk\w* soustav|\bVSJČ\b|\bJVS\b")
VSJC_Q = "Vodárenská soustava jižní Čechy se zdrojem vody nádrž Římov a úpravnou vody v Plavu"
GROUP = re.compile(r"skupinov\w* vodovod|vodárensk\w* soustav|\bSKV\b|\bSV [A-ZČŘŠŽ]|oblastn\w* vodovod|"
                   r"napojen\w*[^.]{0,60}\bna (veřejný )?vodovod|z vodovodu (města|obce|místní)|přiváděn\w*[^.]{0,40}z |"
                   r"zásobován\w*[^.]{0,40}z vodovodu")
# sentences about farm, company or holiday supplies, or about sources in the past tense, say nothing of the public supply
DROP = re.compile(r"rekreant|zemědělsk|\bareál|družstv|\bpodnik|\bfirm|\bpivovar|\bbyl[aoy]?\b|již (se )?nepoužív|"
                  r"\bkromě\b", re.I)
MINOR = re.compile(r"v případě (potřeby|nouze|nedostatku|havárie)|havarijn|záložn|doplňkov|posilov", re.I)
OVERRIDE = {"3105_022": ("Groundwater", "medium", "Ve vodojemu Pleše dochází ke smíchání s vodou z Bukovska (80 l/s)",
                         "Two sources: the Horusice – J. Hradec group system ('Zdrojem vody jsou podzemní vrty s úpravnou "
                         "vody v Dolním Bukovsku', 80 l/s) and the VSJČ from the Římov reservoir (30 l/s), so about 73% "
                         "groundwater")}
PAGE = re.compile(r"Program rozvoje vodovodů a kanalizací Jihočeského kraje.*?archivní číslo\s*:\s*\S+(?:\s*-\s*\d+)?",
                  re.S)


def num(pat, s):
    m = re.search(pat, s)
    return int(m.group(1).replace(" ", "")) if m else 0


def parts(fid, text):
    so = re.search(r"Správní obvod (\d{4}) [–-] ([^\n]+)", text)
    heads = list(HEAD.finditer(text))
    for a, b in zip(heads, heads[1:] + [None]):
        body = PAGE.sub(" ", text[a.end():b.start() if b else len(text)])
        m = re.search(r"\n\s*[Vv]odovod\w*\s*\n(.*?)(?:\n\s*[Kk]analizace\s*\n|$)", body, re.S)
        vod = " ".join((m.group(1) if m else "").split("******")[0].split())
        orig = re.split(r"(?<=\.)\s+", vod)
        vod = " ".join(x for x in orig if not DROP.search(x))
        found, ev, hh, no_public = kinds(vod)
        sents = re.split(r"(?<=\.)\s+", vod)
        # a group system named only as a back-up or top-up supply does not decide the part's kind
        vs = [x for x in sents if VSJC.search(x) and not MINOR.search(x)]
        other = [x for x in sents if GROUP.search(x) and not VSJC.search(x) and not MINOR.search(x)]
        kind, how = "", ""
        if vs and not found and not other:
            kind, how, ev = "Surface water", "VSJČ", [("Surface water", vs[0])]
        elif vs or other:
            how = "group system"
        elif len(found) == 1:
            kind, how = found.pop(), "intakes"
        elif found:
            how = "both kinds"
        if not kind and not how and no_public:
            kind, how = "Groundwater", "household"
            ev = [("Groundwater", next((s for s in re.split(r"(?<=\.)\s+", vod) if re.search(r"studn|individuáln|vodovod",
                                                                                         s, re.I)), vod[:200]))]
        if ev and kind:  # quote the source sentence itself, never two sentences joined across a dropped one
            ev = [(ev[0][0], next((x for x in orig if ev[0][1][:30] in x), ev[0][1]))]
        yield dict(fid=fid, so=f"{so.group(1)} – {so.group(2).strip()}", code=a.group(1), name=a.group(2).strip(),
                   kind=kind, how=how, ev=ev[0][1] if ev and kind else "",
                   w=num(r"Zásoben\w* obyvatel\w*[^.\d]{0,40}?(\d[\d ]*)", vod)
                   or num(r"trvale\s+hlášen\w*\s+(?:je\s+)?(?:celkem\s+)?(?:cca\s+)?(\d[\d ]*)\s*obyv", body)
                   or num(r"(\d[\d ]*)\s*trvale\s+hlášen\w*\s+obyv", body))


def short(s, n=260):
    return s if len(s) <= n else s[:n].rsplit(" ", 1)[0] + " …"


def main(src):
    rows = []
    for fid in IDS:
        text = "\n".join((p.extract_text() or "") for p in pypdf.PdfReader(Path(src) / f"{fid}.pdf").pages)
        rows += list(parts(fid, text))
    p = pd.DataFrame(rows)
    p["obec"] = p.code.str[:8]
    names = p[p.code.str.endswith("_00")].drop_duplicates("obec").set_index("obec").name

    lau = pd.read_csv(SEARCH / "lau_2021_list.csv", dtype=str)
    lau = lau[lau.CNTR_CODE == "CZ"]
    reg = pd.read_csv(SEARCH.parents[0] / "places_regional_average_communes.csv", dtype=str)
    jck = set(reg[(reg.country == "CZ") & reg.evidence.str.contains("Jihočeský kraj", na=False)].lau_id)
    lau = lau[lau.LAU_ID.isin(jck)]
    uniq = lau.LAU_NAME.value_counts()
    byname = {n: i for i, n in zip(lau.LAU_ID, lau.LAU_NAME) if uniq[n] == 1}
    pop = dict(zip(lau.LAU_ID, lau.POP_2021))

    cz = pd.read_csv(SEARCH / "CZ.csv", dtype=str).fillna("")
    found = set(cz[cz.status == "found"].lau_id)
    for f in SEARCH.glob("CZ_*.csv"):
        if f.name != "CZ_CZ03.csv":
            d = pd.read_csv(f, dtype=str).fillna("")
            found |= set(d[d.status == "found"].lau_id)

    out = []
    for obec, g in p.groupby("obec"):
        lid = byname.get(names.get(obec, ""))
        if not lid or lid in found:
            continue
        main = g[g.code == obec + "_00"]
        if len(main) and main.w.iloc[0] == 0:
            g = main.assign(w=1)  # ponytail: main part gives no people -> it alone decides, as build_cz does
        g = g.assign(w=g.w.where(g.w > 0, 1))
        share = g.groupby("kind").w.sum() / g.w.sum()
        typed = share.drop("", errors="ignore")
        if obec not in OVERRIDE and (not len(typed) or typed.max() <= 0.5):
            continue
        k = typed.idxmax() if len(typed) else ""
        best = g[g.kind == k].sort_values("w", ascending=False).iloc[0]
        conf, extra = "low", ""
        if obec in OVERRIDE:
            k, conf, q, extra = OVERRIDE[obec]
            best = g[g.code == obec + "_00"].iloc[0].copy()
            best["ev"] = q
        note = (f"region-wide: PRVK Jihočeského kraje annex B.2 (správní obvod {best.so}), 2004 base, Změna č.2 05.2008; "
                f"{(g.kind == k).sum()} of {len(g)} local part(s) {k.lower()}, {share.get(k, 0):.0%} of people supplied")
        if "household" in set(g[g.kind == k].how):
            note += "; household wells where there is no public supply"
        if "VSJČ" in set(g[g.kind == k].how):
            note += f"; utility-level: VSJČ, B.2 Jindřichův Hradec: '{VSJC_Q}'"
        if extra:
            note = extra + "; " + note
        out.append(dict(country="CZ", lau_id=lid, municipality=names[obec], population=int(float(pop[lid])),
                        current_category="", current_value_type="", found_category=k, confidence=conf,
                        evidence=f"B.2 {best.code} {best['name']}: '{short(best.ev)}'",
                        source_name="PRVK Jihočeského kraje, B.2 Popis vodovodů a kanalizací měst a obcí",
                        source_url=URL.format(best.fid), year="2008", status="found", notes=note,
                        water_body="", water_body_lat="", water_body_lon=""))
    res = pd.DataFrame(out, columns=COLS).sort_values("lau_id")
    res.to_csv(SEARCH / "CZ_CZ03.csv", index=False)
    print(f"{len(p)} parts, {p.obec.nunique()} municipalities, {len(res)} rows written, "
          f"{res.population.sum()} people; kinds {res.found_category.value_counts().to_dict()}")


if __name__ == "__main__":
    main(sys.argv[1])
