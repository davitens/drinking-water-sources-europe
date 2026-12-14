"""Build data/search/SK.csv from the national public water-supply plan 2021-2027 (region-wide pass).

    python3 data/search/SK/read_prvv.py data/raw/sk      # annex tables (downloaded ZIP, not committed)
    python3 data/search/SK/build_sk.py data/raw/sk

Source: Ministerstvo životného prostredia SR, Plán rozvoja verejných vodovodov pre územie Slovenskej republiky na roky
2021-2027 (PRVV), annexes in https://www.minzp.sk/files/prvvavk_final_8_3_2021_1.zip :
  Príloha 1  every obec: district, people living / supplied by the public supply (2018), public supply yes/no, operator;
  Príloha 6  water sources used for drinking water by the water companies, per supply system: kind code and permitted
             abstraction (l/s);
  main text  "470 municipalities ... without a public water supply. Their inhabitants are supplied with drinking water
             from individual household wells."

Reading rules (in this script, not by eye):
  1. No public supply (Príloha 1 "nie") -> Groundwater, household wells (main text).
  2. Public supply, but it serves under half of the people living there -> Groundwater: most people use household wells.
  3. Public supply run by one of the 14 water companies of Príloha 6:
     a. the company's supply systems whose name names the obec (e.g. "SKV Frička, Petrová, Gaboltov") give the kind:
        the sources of all such systems are pooled and the kind with > 50% of their permitted abstraction wins (sources
        of unknown kind counted in the total). Príloha 6 lists some systems twice (groundwater under "SKV Bardejov",
        surface water under "Bardejov"), so names are compared without "SKV", "Sk.v.", "SV", "(okres)", and the
        adjective forms in ALIAS count as the town;
     b. otherwise the company's whole source list, by the same > 50% rule (utility-level). A company near 50/50 gives
        no majority -> needs check.
  4. Public supply run by the obec itself or a small operator: Príloha 6 has no sources for it -> no source found.
"""
import re, sys, pathlib, unicodedata
import pandas as pd

raw = pathlib.Path(sys.argv[1])
ROOT = pathlib.Path(__file__).resolve().parents[3]
ZIP = "https://www.minzp.sk/files/prvvavk_final_8_3_2021_1.zip"
SRC = "MŽP SR, Plán rozvoja verejných vodovodov pre územie SR 2021-2027"
YEAR = 2018  # annex data year

src = pd.read_csv(raw / "sk_sources.csv")
obce = pd.read_csv(raw / "sk_obce.csv")
lau = pd.read_csv(ROOT / "data/search/lau_2021_list.csv", dtype={"LAU_ID": str})
lau = lau[lau.CNTR_CODE == "SK"].copy()

# --- LAU codes for Príloha 1 rows (names; "(okres X)" for names used twice; GISCO spelling variants by hand)
norm = lambda s: re.sub(r"\s*-\s*", "-", re.sub(r"\s+", " ", unicodedata.normalize("NFC", str(s)).strip().lower()))
idx = dict(zip(lau.LAU_NAME.map(norm), lau.LAU_ID))
FIX = {("Galanta", "Vozokany"): "Vozokany (okres (Galanta)", ("Skalica", "Radošovce"): "Radošovce (Skalica)",
       ("Veľký Krtíš", "Malé Stračiny"): "Malé Straciny", ("Svidník", "Cigľa"): "Cigla"}
CITY = {"Bratislava": "Bratislava - mestská časť", "Košice": "Košice - mestská časť"}
rows_lau = []
for _, o in obce.iterrows():
    if o["name"] in CITY and o["okres"] == o["name"]:
        ids = lau[lau.LAU_NAME.str.startswith(CITY[o["name"]])].LAU_ID.tolist()
    else:
        k = FIX.get((o["okres"], o["name"]))
        i = idx.get(norm(k)) if k else (idx.get(norm(o["name"])) or idx.get(norm(f'{o["name"]} (okres {o["okres"]})')))
        ids = [i] if i else []
    rows_lau.append(ids)
obce["lau_ids"] = rows_lau
missing = obce[obce.lau_ids.str.len() == 0]
assert missing.empty, missing[["okres", "name"]]

# --- operator -> Príloha 6 sheet
def company(op):
    """The water company among the operators named (Príloha 1 often names two: 'obec, SEVAK')."""
    op = re.sub(r"\s+", " ", str(op)).strip()
    found = [sheet for pat, sheet in [(r"\bBVS\b", "BVS"), (r"\bTAVOS\b", "TAVOS"), (r"\bZsVS\b", "ZsVS"),
                                      (r"\bKOMVaK\b", "KOMVaK"), (r"\bTVK\b", "TVaK"), (r"\bTURVOD\b", "TURVOD"),
                                      (r"\bPVS\b(?! ONDAVA)", "PoVS"), (r"\bLVS\b", "LVS"), (r"\bVSR\b", "VS Rberok"),
                                      (r"\bOVS\b", "OVS"), (r"\bStVPS\b", "StVS"), (r"\bSEVAK\b", "SEVAK"),
                                      (r"\bPVPS\b", "PVS"), (r"\bVVS\b", "VVS")] if re.search(pat, op)]
    return found[0] if len(set(found)) == 1 else ""

# --- kind of a set of sources by permitted abstraction (unknown kinds count in the total)
def majority(s):
    q = s.permitted_ls.fillna(0)
    if q.sum() == 0:  # no volumes: only when every source is of one known kind
        ks = set(s.kind.fillna(""))
        return (ks.pop(), None) if len(ks) == 1 and "" not in ks else ("", None)
    share = q.groupby(s.kind.fillna("")).sum() / q.sum()
    k = share.idxmax()
    return (k, share[k]) if k and share[k] > 0.5 else ("", share.get(k))

sys_kind = {}
for (sheet, system), g in src.groupby(["sheet", "system"]):
    sys_kind[(sheet, system)] = majority(g)
COMPANY_MIN = 0.75  # company-wide list used only when one kind clearly dominates
comp_kind = {sheet: (k, sh) if k and (sh is None or sh >= COMPANY_MIN) else ("", sh)
             for sheet, (k, sh) in ((sheet, majority(g)) for sheet, g in src.groupby("sheet"))}
COMPANY = dict(src.groupby("sheet").company.first())

ALIAS = {"Košický SKV": "Košice", "Rožňavský SKV": "Rožňava", "SKV Kežmarský": "Kežmarok", "SKV Senický": "Senica",
         "Rimavsko Sobotský vododvod": "Rimavská Sobota", "SKV Muránsky": "Muráň",  # adjectives naming one town
         "SKV Pohronský - Banská Bystrica,Zvolen, Žiar n.H": "Banská Bystrica, Zvolen, Žiar nad Hronom"}  # abbreviation

def named_in(system, name):
    """True when the system's name contains the obec name as a whole place name."""
    s = norm(re.sub(r"\(okres[^)]*\)", "", ALIAS.get(system, system)))  # "(okres X)" places the system, names no obec
    return re.search(r"(^|[\s,+–(-])" + re.escape(norm(name)) + r"($|[\s,+–)-])", s) is not None

def label(k, share):
    return f"{k.lower()} {share:.0%} of permitted abstraction" if share is not None else f"all sources {k.lower()}"

out = []
for _, o in obce.iterrows():
    pop, sup, op = o["pop_2018"], o["supplied_2018"], re.sub(r"\s+", " ", str(o["operator"])).strip()
    share_sup = (sup / pop) if pop and pd.notna(sup) else None
    base = dict(found_category="", confidence="low", source_name=SRC, source_url=ZIP, year=YEAR)
    if o["public_supply"] == "nie":
        r = dict(base, found_category="Groundwater", status="found",
                 evidence=f"PRVV Príloha 1: {o['name']} (okres {o['okres']}) has no public water supply ('nie'); main text: "
                          "'470 municipalities ... are without a public water supply. Their inhabitants are supplied with "
                          "drinking water from individual household wells' (Obyvatelia sú zatiaľ zásobovaní pitnou vodou z "
                          "individuálnych domových studní).",
                 notes="region-wide: PRVV 2021-2027 Príloha 1; no public supply, household wells")
    elif share_sup is not None and share_sup < 0.5:
        r = dict(base, found_category="Groundwater", status="found",
                 evidence=f"PRVV Príloha 1: {o['name']} (okres {o['okres']}) has a public supply serving {int(sup)} of "
                          f"{int(pop)} inhabitants ({share_sup:.0%}, 2018); main text: inhabitants without the public supply "
                          "use 'individual household wells' (individuálnych domových studní).",
                 notes="region-wide: PRVV 2021-2027 Príloha 1; public supply serves under half the people, the rest household wells")
    else:
        sheet = company(op)
        if not sheet:
            r = dict(base, status="no source found", confidence="", source_name="", source_url="", year="",
                     evidence="", notes=f"region-wide: PRVV 2021-2027 Príloha 1; public supply operated by '{op}' "
                                         "(municipality or small operator); Príloha 6 lists only the water companies' sources")
        else:
            hits = [s for (sh, s) in sys_kind if sh == sheet and named_in(s, o["name"])]
            pool = src[(src.sheet == sheet) & src.system.isin(hits)]
            k, shr = majority(pool) if hits else ("", None)
            wb = ""
            if hits and k == "Surface water":  # the surface sources the annex names, largest permitted first
                sw = pool[pool.kind == "Surface water"].sort_values("permitted_ls", ascending=False)
                names = []
                for x, code in zip(sw.source, sw.code):
                    x = re.sub(r"^(ÚV|VN)\s+", "", x).strip()
                    if re.match(r"povrchový odber$|banské dielo", x, re.I):  # generic intake, mine adit: no water body
                        continue
                    names.append(f"VN {x}" if "VN" in str(code) else x)  # VN = vodná nádrž (reservoir)
                wb = "; ".join(dict.fromkeys(names))
            if hits and k:
                desc = "; ".join(f"'{s}' ({label(*sys_kind[(sheet, s)]) if sys_kind[(sheet, s)][0] else 'no majority'})" for s in hits)
                if len(hits) > 1:
                    desc += f"; together: {label(k, shr)}"
                r = dict(base, found_category=k, status="found",
                         evidence=f"PRVV Príloha 1: public supply of {o['name']} (okres {o['okres']}) operated by {op}; "
                                  f"Príloha 6, {COMPANY[sheet]}: supply system {desc}.",
                         notes=f"region-wide: PRVV 2021-2027 Príloha 6, system named after the obec; utility-level; "
                               f"kind by permitted abstraction, not volumes delivered", water_body=wb)
            elif hits:
                desc = "; ".join(f"'{s}' ({label(*sys_kind[(sheet, s)]) if sys_kind[(sheet, s)][0] else 'no majority'})" for s in hits)
                r = dict(base, status="needs check", evidence=f"PRVV Príloha 6, {COMPANY[sheet]}: systems naming "
                         f"{o['name']}: {desc}.", notes="region-wide: PRVV 2021-2027 Príloha 6; systems naming the obec give no kind above 50%")
            else:
                k, sh = comp_kind[sheet]
                if k:
                    r = dict(base, found_category=k, status="found",
                             evidence=f"PRVV Príloha 1: public supply of {o['name']} (okres {o['okres']}) operated by {op}; "
                                      f"Príloha 6: sources of {COMPANY[sheet]}, all systems: {label(k, sh)}.",
                             notes="region-wide: PRVV 2021-2027 Príloha 6, company-wide source list; utility-level; "
                                   "kind by permitted abstraction, not volumes delivered")
                else:
                    r = dict(base, status="needs check",
                             evidence=f"PRVV Príloha 6: {COMPANY[sheet]} sources split near half and half "
                                      f"(largest kind {sh:.0%} of permitted abstraction, under the 75% used for a company-wide "
                                      f"value); no system named after {o['name']}.",
                             notes="region-wide: PRVV 2021-2027 Príloha 6; company without a majority kind")
    for i in o["lau_ids"]:
        p = lau.loc[lau.LAU_ID == i, "POP_2021"].iloc[0]
        out.append(dict(country="SK", lau_id=i, municipality=lau.loc[lau.LAU_ID == i, "LAU_NAME"].iloc[0],
                        population=int(p) if pd.notna(p) else "", current_category="", current_value_type="",
                        **{"water_body": "", **r}, water_body_lat="", water_body_lon=""))

cols = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type", "found_category",
        "confidence", "evidence", "source_name", "source_url", "year", "status", "notes", "water_body", "water_body_lat",
        "water_body_lon"]
df = pd.DataFrame(out)[cols].drop_duplicates("lau_id")
df.to_csv(ROOT / "data/search/SK.csv", index=False)
p = pd.to_numeric(df.population, errors="coerce")
print(df.status.value_counts().to_string())
print(df[df.status == "found"].found_category.value_counts().to_string())
print(f"found population {p[df.status == 'found'].sum() / p.sum():.1%}")
