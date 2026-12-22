"""Build data/search/CZ_JMK.csv: Jihomoravský kraj from the PRVK JMK annex A.3 municipality cards.

    python data/search/CZ/read_jmk_a3.py <index.htm> <card folder>

<index.htm> is https://www.jmk.cz/archiv/ozp/PRVK_JMK/Rozcestnik_KartyObciTabulky.htm (the site wants the session
cookie a browser gets from https://jmk.cz/ first). <card folder> holds the cards it links
(A_TextovaTabulkovaCast/<okres>/A3_karty_obci/<obec>_<part>_<name>_VK.pdf) saved as <okres>_<obec>_<part>.pdf; only
cards of municipalities still open are needed.

Per card, section "D.2 Popis současného zásobování pitnou vodou" is typed with classify_cards.kinds plus the cards'
own wording (JÚ / jímací území / prameniště / vrt / studna = Groundwater; povrchová voda / odběr z potoka or nádrže =
Surface water). A card naming both kinds is left untyped, so are group-system cards that do not describe the system's
sources. No public supply ("nemá vodovod pro veřejnou potřebu", own wells) is Groundwater (household wells). Parts are
weighted by people living there (B.1, 2017); a kind needs more than 50% of the municipality, untyped parts counted.
Rows are written only for municipalities that are not `found` in CZ.csv or another CZ_ file.
"""
import re
import sys
import urllib.parse
from pathlib import Path

import pandas as pd
import pypdf

HERE = Path(__file__).resolve().parent
SEARCH = HERE.parent
sys.path.insert(0, str(HERE))
from classify_cards import kinds  # noqa: E402

BASE = "https://www.jmk.cz/archiv/ozp/PRVK_JMK/"
OUT = SEARCH / "CZ_JMK.csv"
GW = re.compile(r"\bJÚ\b|jímací\w* území|jímací\w* zářez|prameništ|pramenn\w* jím|\bvrt|\bstudn|podzemn\w* vod")
SW = re.compile(r"povrchov\w* vod|[Oo]dběr\w* z [^.]{0,30}(potoka|toku|řeky|nádrže)|vodu z [^.]{0,25}(potoka|řeky|nádrže)|"
                r"vodárensk\w* nádrž|nádrž\w* surové vody|nádrž\w* (Vranov|Vír|Opatovice|Boskovice|Letovice|Mostiště|"
                r"Nové Mlýny|Koryčany|Ludkovice|Karolinka|Bojkovice)")
# farm, company and holiday supplies and past-tense sources say nothing of the public supply
DROP = re.compile(r"zemědělsk|družstv|\bJ?ZD\b|mimo provoz|sloužil|\bareál|\bpodnik|\bfirm|rekreant|\bbyl[aoy]?\b|vyřazen|nevyužívá|odstaven")
HEADER = re.compile(r"Plán rozvoje vodovodů a kanalizací Jihomoravského kraje AQUATIS.*?strana \d+", re.S)


def card(path):
    t = HEADER.sub(" ", "\n".join((p.extract_text() or "") for p in pypdf.PdfReader(path).pages))
    m = re.search(r"D\.2 Popis současného zásobování pitnou vodou(.*?)D\.3 ", t, re.S)
    d = " ".join(m.group(1).split()) if m else ""
    pop = re.search(r"\nm\.č\.\s+\D*?(\d+) \d+ \d+ \d+ \d+", t)
    sents = [x for x in re.split(r"(?<=\.)\s+", d) if not DROP.search(x)]
    found, ev, hh, no_public = kinds(" ".join(sents))
    found |= {"Groundwater" for s in sents if GW.search(s)} | {"Surface water" for s in sents if SW.search(s)}
    kind, quote = "", ""
    if len(found) == 1:
        kind, how = found.pop(), "intakes"
        rx = GW if kind == "Groundwater" else SW
        quote = next((x for k, x in ev if k == kind), None) or next(s for s in sents if rx.search(s))
    elif not found and no_public:
        kind, how = "Groundwater", "household"
        quote = next((s for s in sents if re.search(r"nemá\w* vodovod|vlastní\w* (studn|zdroj)", s)), sents[0])
    else:
        how = "both kinds" if found else "untyped"
    return dict(kind=kind, how=how, quote=quote, w=int(pop.group(1)) if pop else 1)


def short(s, n=260):
    return s if len(s) <= n else s[:n].rsplit(" ", 1)[0] + " …"


def main(index, folder):
    t = Path(index).read_text(encoding="cp1250", errors="ignore")
    cards = []
    for href in re.findall(r'href="([^"]+_VK\.pdf)"', t):
        m = re.search(r"/(CZ\d+)_[^/]+/A3_karty_obci/(\d{3})_(\d{2})_(.+)_VK\.pdf", urllib.parse.unquote(href))
        f = Path(folder) / f"{m.group(1)}_{m.group(2)}_{m.group(3)}.pdf"
        cards.append(dict(okres=m.group(1), obec=m.group(2), part=m.group(3), obec_name=m.group(4).split(" - ")[0].strip(),
                          url=BASE + href, file=f))
    cd = pd.DataFrame(cards)
    names = cd.drop_duplicates(["okres", "obec"])
    names = names[names.obec_name.map(names.obec_name.value_counts()) == 1]

    reg = pd.read_csv(SEARCH.parent / "places_regional_average_communes.csv", dtype=str)
    jmk = set(reg[(reg.country == "CZ") & reg.evidence.str.contains("Jihomoravský kraj", na=False)].lau_id)
    lau = pd.read_csv(SEARCH / "lau_2021_list.csv", dtype=str)
    lau = lau[lau.LAU_ID.isin(jmk)]
    lau = lau[lau.LAU_NAME.map(lau.LAU_NAME.value_counts()) == 1]
    cz = pd.read_csv(SEARCH / "CZ.csv", dtype=str).fillna("")
    found = set(cz[cz.status == "found"].lau_id)
    for f in SEARCH.glob("CZ_*.csv"):
        d = pd.read_csv(f, dtype=str).fillna("")
        if f != OUT:
            found |= set(d[d.status == "found"].lau_id)
    m = names.merge(lau, left_on="obec_name", right_on="LAU_NAME")
    m = m[~m.LAU_ID.isin(found)]

    out = []
    for _, r in m.iterrows():
        g = cd[(cd.okres == r.okres) & (cd.obec == r.obec)]
        g = g[g.file.map(Path.exists)]
        if not len(g):
            continue
        g = pd.concat([g.reset_index(drop=True), pd.DataFrame([card(f) for f in g.file])], axis=1)
        share = g.groupby("kind").w.sum() / g.w.sum()
        typed = share.drop("", errors="ignore")
        if not len(typed) or typed.max() <= 0.5:
            continue
        k = typed.idxmax()
        best = g[g.kind == k].sort_values("w", ascending=False).iloc[0]
        note = (f"PRVK Jihomoravského kraje (AQUATIS, 2016 update, population 2017), annex A.3 card {r.okres}/{r.obec}: "
                f"{(g.kind == k).sum()} of {len(g)} local part(s) {k.lower()}, {share[k]:.0%} of residents")
        if "household" in set(g[g.kind == k].how):
            note += "; household wells where there is no public supply"
        out.append(dict(country="CZ", lau_id=r.LAU_ID, municipality=r.obec_name, population=int(float(r.POP_2021)),
                        current_category="", current_value_type="", found_category=k, confidence="low",
                        evidence=f"A.3 card {best.obec}_{best.part}: '{short(best.quote)}'",
                        source_name="PRVK Jihomoravského kraje, A.3 Popis vodovodů a kanalizací v obcích",
                        source_url=best.url, year="2016", status="found", notes=note,
                        water_body="", water_body_lat="", water_body_lon=""))
    new = pd.DataFrame(out).sort_values("lau_id")
    new.to_csv(OUT, index=False)
    print(f"{len(cd)} cards indexed, {len(m)} open municipalities matched, {len(new)} rows written, "
          f"{new.population.sum()} people; {new.found_category.value_counts().to_dict()}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
