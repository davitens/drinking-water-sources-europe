#!/usr/bin/env python3
"""Build data/search/IT_ITG1.csv for Sicilia (NUTS 2 ITG1).

Inputs
  data/search/IT_ITG1/municipalities.csv   GISCO LAU 2021 list, provinces 081-089
  data/search/IT_ITG1/siciliacque_zfi.csv  per-comune ZFI + "fonte" (fetch_siciliacque.py)
  data/search/IT_ITG1/prga_utenze.csv      per-comune resources of the 2006 PRGA (parse_prga.py)
  data/search/IT_ITG1/operators.csv        hand-entered gestore-level statements (see README)

Output: data/search/IT_ITG1.csv with the exact header of data/search/BRIEF.md.
No share, year or population is invented: every row quotes the page it rests on.
"""
import csv
import difflib
import re
import unicodedata
from pathlib import Path

BASE = Path(__file__).resolve().parent
SEARCH = BASE.parent
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
        "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status", "notes"]

SICILIACQUE_URL = "https://www.siciliacque.it/chi-siamo/qualita-dell-acqua/"
PRGA_URL = "https://www.regione.sicilia.it/system/files/2021-07/all.17%20-%20prga.pdf"
SR_PDA_URL = "https://www.regione.sicilia.it/system/files/2023-06/ALL.%2017_piano-ato-siracusa_def-v05_EM_signed.pdf"
ME_PDA_URL = "https://www.dropbox.com/s/1ddbp4pt5dggyku/Relazione%20PDA.pdf"
PRGA_REL_URL = "https://www.regione.sicilia.it/system/files/2022-01/A.01_Rel_Gen.pdf"


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower().replace("'", "’"))
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


# ---------------------------------------------------------------- Siciliacque ZFI
# "Fonte di approvvigionamento della ZFI" -> kind.  Potabilizzatore = treatment plant fed
# by a reservoir or a river reach (Siciliacque's infrastructure page names each one);
# sorgente/pozzi = groundwater.
SICILIACQUE_FONTI = {
    "Potabilizzatore Ancipa": ("Surface water", "the Ancipa reservoir (diga di Ancipa)"),
    "Potabilizzatore Ancipa (+ Potabilizzatore Blufi quando è in attività) + Pot. Gela o, in emergenza, Favara di Burgio o Fanaco":
        ("Surface water", "the Ancipa reservoir, with Blufi and Gela as the normal alternatives"),
    "Potabilizzatore Ancipa + Potabilizzatore Blufi (quando è in attività)":
        ("Surface water", "the Ancipa reservoir and the Blufi intake on the Imera Meridionale"),
    "Potabilizzatore Ancipa + Potabilizzatore Blufi (quando è in attività) + Potabilizzatore di Gela":
        ("Surface water", "the Ancipa reservoir, the Blufi intake and the Gela reservoirs"),
    "Potabilizzatore Ancipa + Potabilizzatore Fanaco + Sorgente Liste+Sorgente S. Andrea":
        ("Mixed", "the Ancipa and Fanaco reservoirs together with the Liste and S. Andrea springs"),
    "Potabilizzatore Fanaco + Sorgente Liste+Sorgente S. Andrea":
        ("Mixed", "the Fanaco reservoir together with the Liste and S. Andrea springs"),
    "Potabilizzatore Gela": ("Surface water", "the Ragoleto and Disueri reservoirs"),
    "Pozzi Favara di Burgio o Potabilizzatore Fanaco + Sorgente Liste+Sorgente S. Andrea":
        ("Mixed", "the Favara di Burgio wells, or the Fanaco reservoir with the Liste and S. Andrea springs"),
    "Potabilizzatore Garcia + Pozzi Favara di Burgio":
        ("Mixed", "the Garcia reservoir together with the Favara di Burgio well field"),
    "Potabilizzatore Garcia + Pozzi Feudotto di Menfi+Pozzi Favara di Burgio":
        ("Mixed", "the Garcia reservoir with the Feudotto di Menfi and Favara di Burgio well fields"),
    "Potabilizzatore Garcia + Pozzi feudotto di Menfi":
        ("Mixed", "the Garcia reservoir together with the Feudotto di Menfi wells"),
    "Pozzi Molinello": ("Groundwater", "the Molinello well field"),
    "Pozzi Staglio + Sorgenti gruppo Montescuro (Montescuro+S.Cristoforo+Vigna Sparacio) + Sorgenti gruppo Pigno (Fontana Grande+Madonna delle Scale) + Potabilizzatore Garcia + Sorgente Grancio":
        ("Mixed", "the Staglio wells, the Montescuro and Pigno spring groups, the Garcia reservoir and the Grancio spring"),
    "Sorgente Alcantara": ("Groundwater", "the Alcantara drainage gallery"),
    "Sorgente Casale": ("Groundwater", "the Casale spring"),
    "Sorgenti gruppo Celle (g.d. Cella + Cella/Menta+Gisa) + Sorgenti gruppo Margi (Margi I-II-Soprana)":
        ("Groundwater", "the Celle and Margi spring groups"),
    "Sorgenti gruppo Celle (g.d. Cella+Cella/Menta+Gisa)": ("Groundwater", "the Celle spring group"),
    "Sorgenti gruppo Montescuro (Montescuro + S.Cristoforo + Vigna Sparacio)":
        ("Groundwater", "the Montescuro spring group"),
    "Sorgenti gruppo Montescuro (Montescuro + S.Cristoforo + Vigna Sparacio) + Potabilizzatore Fanaco + Sorgente S. Andrea + Sorgente Liste":
        ("Mixed", "the Montescuro springs together with the Fanaco reservoir and the S. Andrea and Liste springs"),
    "Sorgenti gruppo Montescuro (Montescuro + S.Cristoforo + Vigna Sparacio) + Sorgenti gruppo Pigno (Fontana Grande + Madonna della Scala)":
        ("Groundwater", "the Montescuro and Pigno spring groups"),
    "Sorgenti gruppo Montescuro (Montescuro + S.Cristoforo + Vigna Sparacio) + Sorgenti gruppo Pigno (Fontana Grande + Madonna della Scala) + Potabilizzatore Garcia":
        ("Mixed", "the Montescuro and Pigno springs together with the Garcia reservoir"),
    "Sorgenti gruppo Montescuro (Montescuro + S.Cristoforo + Vigna Sparacio) + Sorgenti gruppo Pigno (Fontana Grande + Madonna della Scala) + Potabilizzatore Garcia + Sorgente Grancio + Pozzi Staglio":
        ("Mixed", "the Montescuro and Pigno springs, the Grancio spring, the Staglio wells and the Garcia reservoir"),
    "Sorgenti gruppo Polizzi (Sorgitore, Urra, Pieta, acqua nuova)": ("Groundwater", "the Polizzi spring group"),
    "Sorgenti gruppo Polizzi+ Sorgenti gruppo Celle (g.d. Cella+Cella/Menta+Gisa)+ Sorgenti gruppo Margi":
        ("Groundwater", "the Polizzi, Celle and Margi spring groups"),
    "Sorgenti gruppo Polizzi+ Sorgenti gruppo Celle (g.d. Cella+Cella/Menta+Gisa)+ Sorgenti gruppo Margi +Potabilizzatore Blufi (quando è in attività)":
        ("Mixed", "the Polizzi, Celle and Margi springs, plus the Blufi intake on the Imera Meridionale when it is running"),
    "Potabilizzatore Ancipa + Potabilizzatore Fanaco + Sorgente Liste+Sorgente S. Andrea":
        ("Mixed", "the Ancipa and Fanaco reservoirs with the Liste and S. Andrea springs"),
}

# Comuni whose Siciliacque name differs from the LAU name
SIC_ALIAS = {
    "ALI' TERME": "Alì Terme", "CANICATTI'": "Canicattì", "CASTELVETRANO (MARINELLA DI SELINUNTE)": "Castelvetrano",
    "GELA SERBATOIO (MONTELUNGO)": "Gela", "VICARI.": "Vicari", "CALATAFIMI": "Calatafimi-Segesta", "FORZA D'AGRO'": "Forza d'Agrò",
    "PETRALIA SOPRANA": "Petralia Soprana", "SANT'ALESSIO SICULO": "Sant'Alessio Siculo",
}

GW_WORDS = re.compile(r"\b(sorgent[ei]|pozz[oi]|galleria|falda)\b", re.I)
SW_WORDS = re.compile(r"\b(invaso|serbatoio|diga|derivazion[ei]|traversa|presa|fiume|dissalat\w*|lago)\b", re.I)


def main() -> int:
    muni = list(csv.DictReader(open(BASE / "municipalities.csv", encoding="utf-8")))
    names = {m["LAU_NAME"]: m for m in muni}
    by_norm = {norm(m["LAU_NAME"]): m for m in muni}

    def find(local: str):
        if local in names:
            return names[local]
        n = norm(local)
        if n in by_norm:
            return by_norm[n]
        cand = difflib.get_close_matches(n, list(by_norm), n=1, cutoff=0.86)
        return by_norm[cand[0]] if cand else None

    rows = {}

    # ---- 1. Siciliacque ZFI (per comune, delivered bulk water) --------------
    for r in csv.DictReader(open(BASE / "siciliacque_zfi.csv", encoding="utf-8")):
        name = SIC_ALIAS.get(r["comune_siciliacque"].upper(), r["comune_siciliacque"])
        m = find(name)
        if not m:
            print("UNMATCHED siciliacque:", r["comune_siciliacque"])
            continue
        fonti = [f.strip() for f in r["fonti"].split("|")]
        kinds = set()
        descr = []
        for f in fonti:
            k, d = SICILIACQUE_FONTI[f]
            kinds.add(k)
            descr.append(d)
        if len(kinds) == 1:
            cat = kinds.pop()
        else:
            cat = "Mixed"
        rows[m["LAU_ID"]] = {
            "category": cat,
            "confidence": "low",
            "evidence": ("Siciliacque, the bulk supplier that delivers the water to this comune's reservoir, "
                         "publishes the supply zone that serves it and the source of that zone: "
                         f"\"Fonte di approvvigionamento della ZFI: {fonti[0]}\""
                         + (f" (plus \"{fonti[1]}\")" if len(fonti) > 1 else "")
                         + f". The water comes from {', '.join(descr)}."),
            "source_name": "Siciliacque S.p.A., Qualità dell'acqua — mappa comune per comune (ZFI)",
            "source_url": SICILIACQUE_URL,
            "year": "2026",
            "notes": ("utility-level: Siciliacque is the wholesale (sovrambito) supplier and the ZFI is its delivery "
                      "zone; the comune's own distribution may add local sources. "
                      + ("Mixed because the zone is fed by both reservoirs/river intakes and springs/wells and "
                         "Siciliacque publishes no share for the zone." if cat == "Mixed" else "")),
        }

    # ---- 2. gestore-level statements (current, beat the 2006 plan) ---------
    for r in csv.DictReader(open(BASE / "operators.csv", encoding="utf-8")):
        for lau in [x.strip() for x in r["lau_ids"].split(";") if x.strip()]:
            if lau in rows:            # a per-comune Siciliacque statement is more specific
                continue
            rows[lau] = {
                "category": r["category"],
                "confidence": r["confidence"],
                "evidence": r["evidence"],
                "source_name": r["source_name"],
                "source_url": r["source_url"],
                "year": r["year"],
                "notes": r["notes"],
            }

    # ---- 3. PRGA 2006 per-comune resource lists ----------------------------
    prga = {}
    for r in csv.DictReader(open(BASE / "prga_utenze.csv", encoding="utf-8")):
        m = find(r["comune_utenza"])
        if not m:
            continue
        prga.setdefault(m["LAU_ID"], {"gw": [], "sw": []})
        res = r["risorsa"]
        if not res or res == "nan" or res.lower().startswith(("d:", "i:", "vedi")):
            continue
        bucket = "gw" if r["categoria"] == "Groundwater" else "sw"
        if res not in prga[m["LAU_ID"]][bucket]:
            prga[m["LAU_ID"]][bucket].append(res)

    for lau, v in prga.items():
        if lau in rows or (not v["gw"] and not v["sw"]):
            continue
        if v["gw"] and not v["sw"]:
            cat = "Groundwater"
        elif v["sw"] and not v["gw"]:
            cat = "Surface water"
        else:
            cat = "Mixed"
        listed = v["gw"] + v["sw"]
        rows[lau] = {
            "category": cat,
            "confidence": "medium" if len(listed) >= 3 else "low",
            "evidence": ("The regional water-supply plan lists, for this comune, the resources that feed it: "
                         + "; ".join(listed[:8]) + "."),
            "source_name": "Regione Siciliana, Piano Regolatore Generale degli Acquedotti 2006 (PTA All. 17)",
            "source_url": PRGA_URL,
            "year": "2006",
            "notes": ("Sources named in the PRGA 2006 tables for the comune's aqueduct(s); the plan also lists "
                      "inter-municipal and sovrambito aqueducts whose resources are in detail tables that are not "
                      "in this document, so the list is not necessarily complete. No share is published per comune."),
        }

    # ---- 3. gestore-level statements --------------------------------------
    for r in csv.DictReader(open(BASE / "operators.csv", encoding="utf-8")):
        ids = [x.strip() for x in r["lau_ids"].split(";") if x.strip()]
        for lau in ids:
            if lau in rows:
                continue
            rows[lau] = {
                "category": r["category"],
                "confidence": r["confidence"],
                "evidence": r["evidence"],
                "source_name": r["source_name"],
                "source_url": r["source_url"],
                "year": r["year"],
                "notes": r["notes"],
            }

    # ---- 4. ATO Palermo: no per-comune evidence, the operator says half its
    #         metropolitan supply is reservoir water -> needs check, not a value.
    AMAP_NOTE = ("AMAP, gestore unico of ATO 1 Palermo, states that the metropolitan system serving the "
                 "coastal comuni (\"tra cui il capoluogo\") draws about 50% of its supply from four "
                 "reservoirs and the rest from springs, wells and two river diversions; it does not "
                 "publish which sources serve this comune. The 2006 PRGA names only springs/wells here, "
                 "and its reservoir and river-diversion tables name the aqueducts they feed rather than "
                 "the comuni, so a surface-water share cannot be ruled out.")
    for m in muni:
        if m["LAU_ID"].startswith("082") and m["LAU_ID"] in rows and rows[m["LAU_ID"]]["year"] == "2006" \
                and rows[m["LAU_ID"]]["category"] == "Groundwater":
            rows[m["LAU_ID"]] = {
                "category": "",
                "confidence": "",
                "evidence": rows[m["LAU_ID"]]["evidence"],
                "source_name": rows[m["LAU_ID"]]["source_name"],
                "source_url": rows[m["LAU_ID"]]["source_url"],
                "year": "2006",
                "notes": "needs check: " + AMAP_NOTE,
                "status": "needs check",
            }

    # ---- 5. Piani d'Ambito (ATI plans) for comuni with no other evidence ----
    # ATI Siracusa: Tabella 9 gives each comune's volume from wells and from
    # springs (2019 survey); the plan has no reservoir or river source.
    sr = {
        "Augusta": (6906384, 0), "Avola": (5581580, 851180), "Buccheri": (0, 406557),
        "Buscemi": (0, 189216), "Canicattini Bagni": (315360, 1261440), "Carlentini": (1558404, 0),
        "Cassaro": (0, 189216), "Ferla": (0, 1356048), "Floridia": (3110000, 590000),
        "Francofonte": (2333664, 0), "Lentini": (4068144, 0), "Melilli": (1702944, 630720),
        "Noto": (1892160, 1576500), "Pachino": (950000, 810000), "Palazzolo Acreide": (1671408, 147374),
        "Portopalo di Capo Passero": (614952, 0), "Priolo Gargallo": (2680560, 0),
        "Rosolini": (3311960, 157000), "Siracusa": (24614102, 0), "Solarino": (1671000, 0),
        "Sortino": (1665640, 0),
    }
    for name, (wells, springs) in sr.items():
        m = find(name)
        if not m or m["LAU_ID"] in rows:
            continue
        rows[m["LAU_ID"]] = {
            "category": "Groundwater",
            "confidence": "medium",
            "evidence": (f"The ATI Siracusa Piano d'Ambito (Tabella 9, 2019 survey) gives this comune "
                         f"{wells:,} m3/yr derivable from wells and {springs:,} m3/yr from springs, and states "
                         "for the whole ATO that \"drinking-water supply comes exclusively from the "
                         "underground aquifers\" [\"l'approvvigionamento idro-potabile avviene esclusivamente "
                         "dagli acquiferi sotterranei\"]: 89% wells, 11% springs."),
            "source_name": "ATI Siracusa, Piano d'Ambito del Servizio Idrico Integrato (Regione Siciliana, 2023)",
            "source_url": SR_PDA_URL,
            "year": "2019",
            "notes": ("comune-level: volumes per comune from the plan's survey of the infrastructure and operators "
                      "(Ricognizione 2020-2021, data for 2019), mostly operator estimates. Wells and springs are "
                      "both groundwater; the ATO has no reservoir or river intake for drinking water."),
        }

    # ATI Messina: the ATO's own production is almost all wells and springs, no
    # reservoirs. The Aeolian islands (desalination, tankers) are left out.
    EOLIE = {"083037", "083041", "083043", "083087"}
    for m in muni:
        lau = m["LAU_ID"]
        if not lau.startswith("083") or lau in rows or lau in EOLIE:
            continue
        rows[lau] = {
            "category": "Groundwater",
            "confidence": "low",
            "evidence": ("The ATI Messina Piano d'Ambito (2022) states that of the 106.9 Mm3/yr produced by the "
                         "existing operators, almost all comes \"from wells (74.2 Mm3) and springs (30.2 Mm3) and a "
                         "small part from desalination (2.5 Mm3)\" [\"per la quasi totalità derivanti da pozzi "
                         "(74,2 Mm3) e sorgenti (30,2 Mm3) e in minima parte da dissalazione (2,5 Mm3)\"], and that "
                         "\"almost all water resources are natural (springs and wells), there being no reservoirs "
                         "and related treatment plants\" [\"non essendo presenti invasi e relativi "
                         "potabilizzatori\"]; the system relies on small local sources."),
            "source_name": "ATI Messina, Piano d'Ambito, Relazione (aggiornamento 2022)",
            "source_url": ME_PDA_URL,
            "year": "2022",
            "notes": ("utility-level: ATO-wide statement (98% wells and springs), not a measurement for this comune; "
                      "the plan's per-source tables (Appendice B) are not published with it. A further ~4.5 Mm3/yr is "
                      "bought from Siciliacque, whose Messina zones are the Alcantara spring gallery. The four Aeolian "
                      "comuni (desalination and tankers) are not given this value."),
        }

    # PRGA update (2010, approved 2012), Tabella 9.1.1: resources of each ATO by
    # kind. Catania is wells and springs only; Ragusa 99% (one small reservoir).
    # Only for comuni without Siciliacque or other evidence (Siciliacque's
    # surface water reaches its own ZFI comuni, which already have a row).
    PRGA_ATO = {
        "087": ("The regional water-supply plan update states that \"the resource available in the territory of "
                "the provinces of Catania and Messina comes exclusively from groundwater bodies\" [\"La risorsa "
                "disponibile nel territorio delle province di Catania e Messina proviene esclusivamente da corpi "
                "idrici sotterranei\"]; its Tabella 9.1.1 gives ATO Catania 212.9 Mm3/yr from wells and 47.6 Mm3/yr "
                "from springs in use, and no reservoir or river diversion."),
        "088": ("The regional water-supply plan update (Tabella 9.1.1) gives ATO Ragusa 43.0 Mm3/yr from wells and "
                "10.1 Mm3/yr from springs in use, against 0.6 Mm3/yr from one reservoir and no river diversion: "
                "99% of the ATO's drinking-water resources are groundwater."),
    }
    for m in muni:
        lau = m["LAU_ID"]
        if lau[:3] not in PRGA_ATO or lau in rows:
            continue
        rows[lau] = {
            "category": "Groundwater",
            "confidence": "low",
            "evidence": PRGA_ATO[lau[:3]],
            "source_name": "Regione Siciliana, PRGA aggiornamento e revisione, Relazione Generale (novembre 2010)",
            "source_url": PRGA_REL_URL,
            "year": "2010",
            "notes": ("utility-level: ATO-wide resource balance of the regional plan, not a measurement for this "
                      "comune. The comune is not in Siciliacque's map of bulk-supply zones, the only source of "
                      "surface water delivered into the province."),
        }

    # ---- write ------------------------------------------------------------
    out = []
    for m in sorted(muni, key=lambda x: x["LAU_ID"]):
        got = rows.get(m["LAU_ID"])
        out.append({
            "country": "IT",
            "lau_id": m["LAU_ID"],
            "municipality": m["LAU_NAME"],
            "population": m["POP_2021"].split(".")[0],
            "current_category": "Groundwater",     # ISTAT 2020 regional average, build_it_average.py
            "current_value_type": "average",
            "found_category": got["category"] if got else "",
            "confidence": got["confidence"] if got else "",
            "evidence": got["evidence"] if got else "",
            "source_name": got["source_name"] if got else "",
            "source_url": got["source_url"] if got else "",
            "year": got["year"] if got else "",
            "status": got.get("status", "found") if got else "no source found",
            "notes": got["notes"] if got else "not searched (time box)",
        })

    with open(SEARCH / "IT_ITG1.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS, quoting=csv.QUOTE_MINIMAL)
        w.writeheader()
        w.writerows(out)
    found = sum(1 for o in out if o["status"] == "found")
    print(f"rows {len(out)} | found {found} | no source {len(out) - found}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
