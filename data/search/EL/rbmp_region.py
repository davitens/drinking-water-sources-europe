"""Write data/search/<STEM>/units_result.csv and municipalities.csv for a group of Greek regional units, from the
river basin plans' per-provider drinking-water table (EL/rbmp_units.csv, made by rbmp_extract.py).

Usage, from the repository root: python data/search/EL/rbmp_region.py <STEM> <LAU prefix>[,<LAU prefix>...]
Then: python data/search/expand_units.py <STEM>
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

import pandas as pd

SEARCH = Path(__file__).parent.parent
KIND = {"S": "Surface water", "G": "Groundwater", "D": "Desalinated seawater"}
WORD = {"S": "surface", "G": "groundwater", "D": "desalination", "M": "water shipped in", "C": "coastal water body",
        "E": "bought from EYDAP"}
ISLAND = {  # unit_id: the island-wide provider the plan lists (the island was one municipality until 2019)
    **dict.fromkeys(["EL-3201", "EL-3203", "EL-3204"], "Δ.Ε.Υ.Α. ΚΕΡΚΥΡΑΣ (Corfu)"),
    **dict.fromkeys(["EL-3501", "EL-3502", "EL-3503"], "ΔΕΥΑ ΚΕΦΑΛΟΝΙΑΣ (Kefalonia)"),
}
HEAD = ("country,lau_id,municipality,population,current_category,current_value_type,found_category,confidence,evidence,"
        "source_name,source_url,year,status,notes,water_body,water_body_lat,water_body_lon").split(",")


def num(x):
    return None if x in ("", None) else float(x)


def fmt(x):
    return f"{x:,.2f}".rstrip("0").rstrip(".")


def decide(rows):
    """Category, confidence, status, shares text and the kinds with an unknown amount."""
    if any(r["how"] == "unresolved" for r in rows):
        return None, "", "needs check", "a provider row whose surface and groundwater figures do not add up"
    tot, unknown, bought = defaultdict(float), set(), {}
    for r in rows:
        for k in "SGDMC":
            v = num(r[k])
            if v is None and k in "SG" and r["how"] in ("groundwater only", "surface only"):
                unknown.add(k)
            elif v:
                tot[k] += v
        if r["E"]:
            bought[r["provider"]] = (num(r["E"]), num(r["E_total"]))
    if bought:  # EL07: own abstractions (4.3-2) and water bought from EYDAP (4.3-3), shares of the supplied total
        e = sum(v[0] for v in bought.values())
        t3 = sum(v[1] for v in bought.values())
        own = {k: v for k, v in tot.items() if v}
        kinds = set(own) | unknown
        if len(kinds) > 1 and unknown:
            return None, "", "needs check", "own sources of more than one kind, amounts not all given"
        o = sum(own.values()) or 1.0
        share = {k: (own.get(k, 1.0 if k in unknown else 0.0) / (o if own else 1.0)) * (t3 - e) / t3 for k in kinds}
        share["E"] = e / t3
    else:
        kinds = {k for k, v in tot.items() if v} | unknown
        if unknown and len(kinds) > 1:
            return None, "", "needs check", "sources of more than one kind, amounts not all given"
        if not kinds:
            return None, "", "needs check", "no drinking-water abstraction in the provider's row"
        t = sum(tot.values())
        share = {k: (tot[k] / t if t else 1.0) for k in kinds}
    text = ", ".join(f"{WORD[k]} {share[k]:.0%}" for k in sorted(share, key=share.get, reverse=True) if share[k] >= 0.005)
    surf = share.get("S", 0) + share.get("E", 0)
    if share.get("S", 0) > 0.5:
        return "Surface water", "medium", "found", text
    if surf > 0.5 and "E" in share:
        return "Surface water", "low", "found", text
    for k in "GD":
        if share.get(k, 0) > 0.5:
            return KIND[k], "medium", "found", text
    if max(share.values()) > 0.5:  # shipped-in water or a coastal water body (treatment not stated)
        return None, "", "needs check", text
    return "Mixed", "medium", "found", text


def main(stem, prefixes):
    out = SEARCH / stem
    out.mkdir(exist_ok=True)
    rb = pd.read_csv(SEARCH / "EL" / "rbmp_units.csv", dtype=str, keep_default_na=False)
    units = pd.read_csv(SEARCH / "units" / "EL.csv", dtype=str).drop_duplicates("unit_id")
    units = units[units.unit_id.str[3:5].isin(prefixes)]
    lines = []
    for u in units.itertuples():
        rows = rb[rb.unit_id == u.unit_id].to_dict("records")
        rows = [r for r in rows if r["how"] != "no provider row"]
        rec = dict.fromkeys(HEAD, "") | {"country": "EL", "lau_id": u.unit_id, "municipality": u.unit_name,
                                          "population": u.unit_pop}
        if not rows:
            rec |= {"status": "no source found", "notes": "region-wide: RBMP 2nd revision economic analyses; no row for "
                    "this municipality's provider in the drinking-water abstraction table of any of the 14 district "
                    "plans."}
            lines.append(rec)
            continue
        cat, conf, status, text = decide(rows)
        main_row = max(rows, key=lambda r: sum(num(r[k]) or 0 for k in "SGDMC") / (1000 if r["district"] in (
            "EL01", "EL02", "EL03", "EL06", "EL07", "EL10", "EL14") else 1))
        ev = []
        for r in rows:
            ev.append(f'RBMP {r["district"]} 2nd revision, economic analysis, Table {r["table"]} (drinking-water '
                      f'abstractions per provider, {r["year"]}; first figure = drinking water): {r["quote"]} '
                      f'(p.{r["page"]} of the PDF, {r["url"]})')
            if r["E_quote"] and r["E_quote"] not in " ".join(ev):
                ev.append(f'Table 4.3-3 (2021): {r["E_quote"]} [total supplied; own abstractions; bought from EYDAP] '
                          f'(p.{r["E_page"]} of the PDF)')
        notes = f"region-wide: RBMP {', '.join(sorted({r['district'] for r in rows}))} drinking-water abstractions " \
                f"per provider ({', '.join(sorted({r['year'] for r in rows}))}); {text}."
        if any(num(r["E"]) for r in rows):
            notes += " Utility-level for the EYDAP part (EYDAP's raw water is mainly surface water)."
        if any(num(r["C"]) for r in rows):
            notes += " Coastal water body: the plan does not say the water is desalinated."
        if u.unit_id in ISLAND:
            notes += (f" Island-wide provider: the plan gives one row for {ISLAND[u.unit_id]}, the utility of the whole "
                      "island, not one per municipality; utility-level.")
            conf = "low" if conf else conf
        if any(num(r["M"]) for r in rows):
            notes += " Shipped-in water counted as its own kind."
        bodies = [b for r in rows if (num(r["S"]) or 0) > 0 for b in r["surface_bodies"].split("; ") if b
                  and "C0" not in b]
        rec |= {"found_category": cat or "", "confidence": conf, "status": status, "year": main_row["year"],
                "evidence": " | ".join(ev), "notes": notes,
                "source_name": f"Ministry of Environment and Energy, RBMP {main_row['district']} 2nd revision, "
                               f"economic analysis (Table {main_row['table']})",
                "source_url": main_row["url"],
                "water_body": "; ".join(dict.fromkeys(bodies)) if cat in ("Surface water", "Mixed") else ""}
        lines.append(rec)
    with open(out / "units_result.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, HEAD, lineterminator="\n")
        w.writeheader()
        w.writerows(lines)
    m = pd.read_csv(SEARCH / "lau_2021_list.csv", dtype=str)
    m[(m.CNTR_CODE == "EL") & m.LAU_ID.str[:2].isin(prefixes)].to_csv(out / "municipalities.csv", index=False)
    print(pd.DataFrame(lines).groupby(["status", "found_category"], dropna=False).size().to_string())


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2].split(","))
