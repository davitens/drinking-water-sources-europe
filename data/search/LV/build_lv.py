#!/usr/bin/env python3
"""Build data/search/LV.csv from:
1. Direct utility website / report checks for major cities (Rīga, Daugavpils, Liepāja, Jūrmala, Ventspils).
2. VVD water resource use permits (aqu.csv, CC0-1.0) for municipalities where DRU010 total abstraction is
   dominated by non-drinking-water sectors (fish farms, power, industry) and the utility permit explicitly
   states groundwater abstraction ("Pazemes ūdens ieguve").
3. Region-wide pass: Official Statistics Portal of Latvia (CSB/OSP) table DRU010 (2025), mapping Latvia's
   43 post-2021 administrative units onto the 119 pre-2021 GISCO LAU 2021 units.

Raw inputs are expected in /tmp/ (never committed):
  /tmp/lv_dru010_meta.json
  /tmp/lv_dru010_2425.json
  /tmp/lv_aqu.csv
"""
import csv
import json
import os
import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
MUNI_CSV = os.path.join(BASE, "municipalities.csv")
OUT_CSV = os.path.join(os.path.dirname(BASE), "LV.csv")

DRU_URL = "https://data.stat.gov.lv/pxweb/en/OSP_PUB/START__ENV__DR__DRU/DRU010"
DRU_SOURCE = "Official Statistics Portal of Latvia (CSB/OSP) DRU010"
AQU_URL = "https://registri.vvd.gov.lv/opendata/permits/aqu.csv"
AQU_SOURCE = "VVD water resource use permits (aqu.csv)"

# Complete mapping of all 119 pre-2021 GISCO LAU 2021 units (by LAU_ID) to post-2021 DRU010 unit codes.
# Note: Varakļānu novads (0701800) merged into Madonas novads on 2025-07-01, but DRU010 2025 still reports
# LV0055000 (Varakļānu novads) and LV0038000 (Madonas novads līdz 01.07.2025.) separately.
LAU_TO_DRU = {
    # 7 state cities (valstspilsētas) + 2 pre-reform republic cities
    "0010000": "LV0001000",  # Rīga
    "0050000": "LV0002000",  # Daugavpils
    "0090000": "LV0003000",  # Jelgava
    "0110000": "LV0031000",  # Jēkabpils -> Jēkabpils novads
    "0130000": "LV0004000",  # Jūrmala
    "0170000": "LV0005000",  # Liepāja
    "0210000": "LV0006000",  # Rēzekne
    "0250000": "LV0054000",  # Valmiera -> Valmieras novads
    "0270000": "LV0007000",  # Ventspils
    # Aizkraukles novads
    "0320200": "LV0020000", "0321000": "LV0020000", "0321400": "LV0020000",
    "0326100": "LV0020000", "0327100": "LV0020000", "0328200": "LV0020000",
    # Alūksnes novads (Apes -> Smiltenes novads)
    "0360200": "LV0021000", "0360800": "LV0049000",
    # Balvu novads
    "0380200": "LV0024000", "0381600": "LV0024000", "0384400": "LV0024000", "0387500": "LV0024000",
    # Bauskas novads
    "0400200": "LV0025000", "0406400": "LV0025000", "0407700": "LV0025000", "0409500": "LV0025000",
    # Cēsu novads
    "0420200": "LV0026000", "0421200": "LV0026000", "0424701": "LV0026000",
    "0425700": "LV0026000", "0427300": "LV0026000", "0427500": "LV0026000",
    "0427700": "LV0049000",  # Raunas -> Smiltenes novads
    "0429300": "LV0026000",
    # Augšdaugavas novads
    "0440200": "LV0022000", "0440801": "LV0022000",
    # Dobeles novads
    "0460200": "LV0028000", "0460800": "LV0028000", "0468900": "LV0028000",
    # Gulbenes novads
    "0500200": "LV0029000",
    # Jelgavas novads
    "0540200": "LV0030000", "0546701": "LV0030000",
    # Jēkabpils novads
    "0560200": "LV0031000", "0560800": "LV0031000", "0561800": "LV0031000",
    "0566900": "LV0031000", "0568700": "LV0031000",
    # Krāslavas novads (Aglonas -> Preiļu novads)
    "0600202": "LV0032000", "0601000": "LV0032000", "0604300": "LV0042000",
    # Kuldīgas novads
    "0620200": "LV0033000", "0621200": "LV0033000", "0624200": "LV0033000",
    # Dienvidkurzemes novads
    "0640600": "LV0027000", "0640801": "LV0027000", "0641000": "LV0027000", "0641401": "LV0027000",
    "0641600": "LV0027000", "0647900": "LV0027000", "0648500": "LV0027000", "0649300": "LV0027000",
    # Limbažu novads
    "0660200": "LV0035000", "0661000": "LV0035000", "0661400": "LV0035000",
    # Ludzas novads
    "0680200": "LV0037000", "0681000": "LV0037000", "0681801": "LV0037000", "0684901": "LV0037000",
    # Madonas novads & Varakļānu novads
    "0700200": "LV0038000", "0700800": "LV0038000", "0701400": "LV0038000",
    "0701800": "LV0055000", "0705500": "LV0038000",
    # Ogres novads
    "0740202": "LV0040000", "0740600": "LV0040000", "0741001": "LV0040000", "0741401": "LV0040000",
    # Preiļu & Līvānu novadi
    "0760202": "LV0042000", "0761201": "LV0036000", "0766300": "LV0042000", "0769101": "LV0042000",
    # Rēzeknes novads
    "0780200": "LV0043000", "0781800": "LV0043000",
    # Pierīga (2021 reform split across Ķekavas, Olaines, Salaspils, Saulkrastu, Siguldas, Ādažu, Mārupes, Ropažu)
    "0800600": "LV0034000",  # Baldones -> Ķekavas novads
    "0800800": "LV0034000",  # Ķekavas -> Ķekavas novads
    "0801000": "LV0041000",  # Olaines -> Olaines novads
    "0801200": "LV0045000",  # Salaspils -> Salaspils novads
    "0801400": "LV0047000",  # Saulkrastu -> Saulkrastu novads
    "0801601": "LV0048000",  # Siguldas -> Siguldas novads
    "0801800": "LV0048000",  # Inčukalna -> Siguldas novads (note Vangaži town -> Ropažu novads, 100% GW too)
    "0804400": "LV0023000",  # Ādažu -> Ādažu novads
    "0804900": "LV0039000",  # Babītes -> Mārupes novads
    "0805200": "LV0023000",  # Carnikavas -> Ādažu novads
    "0806000": "LV0044000",  # Garkalnes -> Ropažu novads
    "0806900": "LV0048000",  # Krimuldas -> Siguldas novads
    "0807400": "LV0048000",  # Mālpils -> Siguldas novads
    "0807600": "LV0039000",  # Mārupes -> Mārupes novads
    "0808400": "LV0044000",  # Ropažu -> Ropažu novads
    "0809200": "LV0047000",  # Sējas -> Saulkrastu novads
    "0809600": "LV0044000",  # Stopiņu -> Ropažu novads
    # Saldus novads
    "0840200": "LV0046000", "0840601": "LV0046000",
    # Talsu novads
    "0880200": "LV0051000", "0885100": "LV0051000", "0887600": "LV0051000", "0888301": "LV0051000",
    # Tukuma novads
    "0900200": "LV0052000", "0901201": "LV0052000", "0905100": "LV0052000", "0905700": "LV0052000",
    # Valkas & Smiltenes novadi
    "0940200": "LV0053000", "0941600": "LV0049000", "0941800": "LV0054000",  # Strenču -> Valmieras novads
    # Valmieras novads
    "0960200": "LV0054000", "0961000": "LV0054000", "0961600": "LV0054000",
    "0964700": "LV0054000", "0967101": "LV0054000", "0967300": "LV0054000",
    # Ventspils novads
    "0980200": "LV0056000",
}

# Direct utility-page overrides verified by opening the official utility page/report.
DIRECT_OVERRIDES = {
    "0010000": dict(
        found_category="Surface water",
        confidence="high",
        evidence=(
            "2024 Sustainability and Annual Report water abstraction table (tūkst. m³): "
            "Daugavas upe (Rīgas HES) 19,537.7 (52.3% of 37,346.3 total); "
            "Baltezers/Baltezers I–II wellfields 10,098.8 (27.0%, artificially recharged with "
            "4,573.8 tūkst. m³ from Lake Mazais Baltezers); Zaķumuiža Q 3,072.6, Zaķumuiža D 3,958.9, "
            "Remberģi 678.3. Surface water alone is >50% (52.3% direct Daugava; 64.6% counting "
            "Mazais Baltezers infiltrated water)."
        ),
        source_name="SIA Rīgas ūdens",
        source_url="https://www.rigasudens.lv/app/uploads/2026/07/Rigas-udens_Ilgtspejas-un-gada-parskats-2024_0.pdf",
        year="2024",
        status="found",
        notes=(
            "utility-level; direct Daugava River (Riga HPP reservoir) share is 52.3% (19,537.7 / 37,346.3 tūkst. m³); "
            "artificial recharge from Lake Mazais Baltezers adds 4,573.8 tūkst. m³ (Baltezers wellfield total 10,098.8). "
            "Also confirmed by https://www.rigasudens.lv/par-mums/udens-ieguve/"
        ),
        water_body="Daugava (Riga HPP reservoir); Mazais Baltezers (artificial recharge, Baltezers)",
    ),
    "0050000": dict(
        found_category="Groundwater",
        confidence="high",
        evidence=(
            "Water supply relies on three artesian groundwater wellfields: Ziemeļi (12 artesian wells, "
            "76–160 m depth, 30,000 m³/d), Vingri (18 artesian wells, 24–42 m depth, 10,000 m³/d), and "
            "Kalkūni (3 artesian wells, 180–190 m depth, 690 m³/d) "
            "[Ūdensgūtne “Ziemeļi” ... 12 artēziskie urbumi; “Kalkūni” ... 3 artēziskie urbumi; "
            "“Vingri” ... 18 artēziskie urbumi]."
        ),
        source_name="SIA Daugavpils ūdens",
        source_url="https://daugavpils.udens.lv/udens-piegades-sistema/",
        year="2025",
        status="found",
        notes="utility-level; Daugavpils switched from Daugava River to artesian groundwater wellfields in 2001",
        water_body="",
    ),
    "0170000": dict(
        found_category="Groundwater",
        confidence="high",
        evidence=(
            "Water supply is drawn from 24 deep groundwater boreholes across two wellfields: "
            "Otaņķi (15 deep wells) and Aistere (9 deep wells) "
            "[Ūdensgūtves \"Otaņķi\" - 15 dziļurbumu akas; \"Aistere\" - 9 dziļurbumu akas]."
        ),
        source_name="SIA Liepājas ūdens",
        source_url="https://www.liepajas-udens.lv/par-mums/udensapgade/",
        year="2024",
        status="found",
        notes="utility-level; overrides DRU010 city-total abstraction which includes non-drinking-water surface abstraction (1,906.923 tūkst. m³)",
        water_body="",
    ),
    "0130000": dict(
        found_category="Groundwater",
        confidence="high",
        evidence=(
            "Drinking water in Jūrmala is prepared from 20 artesian wells at four water treatment plants: "
            "Dzintari, Jaundubulti, Kauguri and Ķemeri (2.7 million m³/year) "
            "[Jūrmalā ūdens sagatavošana no 20 artēziskiem urbumiem notiek četrās ūdens sagatavošanas iekārtās "
            "Dzintaros, Jaundubultos, Kauguros un Ķemeros]."
        ),
        source_name="SIA Jūrmalas ūdens",
        source_url="https://jurmalasudens.lv/udenspiegade/",
        year="2025",
        status="found",
        notes="utility-level; matches DRU010 2025 (99.9% groundwater)",
        water_body="",
    ),
    "0270000": dict(
        found_category="Groundwater",
        confidence="high",
        evidence=(
            "Since 2004, Ventspils water supply is drawn from 11 high-capacity artesian groundwater wells "
            "(up to 70 m deep) at the Ogsils wellfield in Tārgales pagasts "
            "[Ventspilij piegādājamais ūdens tiek iegūts no 11 lieljaudas pazemes artēziskajiem urbumiem "
            "(līdz pat 70 metrus dziļi) ... ūdensgūtnes vieta „Ogsils”]."
        ),
        source_name="PSIA Ūdeka (Ventspils)",
        source_url="https://www.udeka.lv/lv/udens-apgade",
        year="2026",
        status="found",
        notes="utility-level; matches DRU010 2025 (84.3% groundwater)",
        water_body="",
    ),
}

# Explicit groundwater permits from VVD aqu.csv (CC0-1.0) for municipalities where DRU010 total
# abstraction across all sectors is <50% groundwater due to fish farms / industry / power.
AQU_OVERRIDES = {
    # Cēsu novads (SIA "VINDA" + Cēsu novada pašvaldība)
    **{lau: (
        "Groundwater",
        "medium",
        "VVD water resource use permits for Cēsu novads public water supply specify groundwater abstraction: "
        "SIA \"VINDA\" [Pazemes ūdens ieguve – Cēsu novada Dzērbenes, Inešu, Jaunpiebalgas, Kaives, Taurenes, "
        "Vecpiebalgas un Zosēnu pagastu nodrošināšana ar ūdensapgādi] and Cēsu novada pašvaldība "
        "[Pazemes ūdens ieguve – Cēsu novada ciemu nodrošināšana ar ūdensapgādi].",
        "utility-level; VVD permit confirms groundwater for public supply (DRU010 2025 total shows 13,517.6 tūkst. m³ SW from non-drinking-water sectors)",
    ) for lau in ["0420200", "0421200", "0424701", "0425700", "0427300", "0427500", "0429300"]},
    # Salaspils novads (PSIA "Valgums-S")
    "0801200": (
        "Groundwater",
        "medium",
        "VVD water resource use permit for municipal utility PSIA \"Valgums-S\" specifies groundwater abstraction "
        "for Salaspils novads residents [Pazemes ūdens ieguve Salaspils novada iedzīvotāju nodrošināšanai ar ūdensapgādi].",
        "utility-level; VVD permit confirms groundwater (DRU010 2025 total shows 2,254.787 tūkst. m³ SW, matching NACE D35 energy/heating sector 2,259.823)",
    ),
    # Ikšķiles novads (SIA "Ikšķiles māja")
    "0740600": (
        "Groundwater",
        "medium",
        "VVD water resource use permit for municipal utility SIA \"Ikšķiles māja\" specifies groundwater abstraction "
        "for residents [Pazemes ūdens ieguve sadzīves vajadzībām - iedzīvotāju nodrošināšanai ar ūdens apgādi].",
        "utility-level; VVD permit confirms groundwater (Ogres novads DRU010 2025 total shows 17,600.0 tūkst. m³ SW from aquaculture/non-drinking-water sectors)",
    ),
    # Rēzeknes novads (SIA "Rēzeknes novada komunālserviss")
    **{lau: (
        "Groundwater",
        "medium",
        "VVD water resource use permits for municipal utility SIA \"Rēzeknes novada komunālserviss\" specify "
        "groundwater abstraction [Pazemes ūdens ieguve; Pazemes ūdeņu ieguve].",
        "utility-level; VVD permit confirms groundwater (DRU010 2025 total shows 16,058.9 tūkst. m³ SW, incl. AS Nagļi fish ponds)",
    ) for lau in ["0780200", "0781800"]},
    # Aizkraukles novads (Aizkraukles novada pašvaldība)
    "0320200": (
        "Groundwater",
        "low",
        "VVD water resource use permit for Aizkraukles novada pašvaldība specifies groundwater abstraction "
        "[Pazemes ūdens ieguve].",
        "utility-level; municipal permit specifies groundwater (DRU010 2025 total shows 2,843.75 tūkst. m³ SW from non-drinking-water sectors)",
    ),
}

# Suburban Riga novadi where Rīgas ūdens also serves part of the border zone (per 2024 Sustainability Report).
RIGAS_UDENS_SUBURBS = {
    "0800800": "note: SIA Rīgas ūdens also supplies water to part of Ķekavas novads",
    "0800600": "note: SIA Rīgas ūdens also supplies water to part of Ķekavas novads (post-2021 merger)",
    "0808400": "note: SIA Rīgas ūdens also supplies water to part of Ropažu novads",
    "0806000": "note: SIA Rīgas ūdens also supplies water to part of Ropažu novads (post-2021 merger)",
    "0809600": "note: SIA Rīgas ūdens also supplies water to part of Ropažu novads (post-2021 merger)",
    "0804400": "note: SIA Rīgas ūdens also supplies water to part of Ādažu novads",
    "0805200": "note: SIA Rīgas ūdens also supplies water to part of Ādažu novads (post-2021 merger)",
    "0807600": "note: SIA Rīgas ūdens also supplies water to part of Mārupes novads",
    "0804900": "note: SIA Rīgas ūdens also supplies water to part of Mārupes novads (post-2021 merger)",
}


def main():
    muni = pd.read_csv(MUNI_CSV, dtype={"LAU_ID": str})
    with open("/tmp/lv_dru010_meta.json") as f:
        meta = json.load(f)
    dru_names = dict(zip(meta["variables"][0]["values"], meta["variables"][0]["valueTexts"]))
    with open("/tmp/lv_dru010_2425.json") as f:
        data = json.load(f)
    dru_2025 = {}
    for item in data["data"]:
        code, yr = item["key"]
        if yr == "2025":
            dru_2025[code] = item["values"]

    def num(x):
        try:
            return float(x)
        except Exception:
            return 0.0

    rows = []
    for _, r in muni.iterrows():
        lau_id = r["LAU_ID"]
        name = r["LAU_NAME"]
        pop = "" if pd.isna(r["POP_2021"]) else str(int(round(r["POP_2021"])))
        dru_code = LAU_TO_DRU[lau_id]
        dru_name = dru_names[dru_code]
        vals = dru_2025[dru_code]
        n_sites, tot, sw, gw = vals[0], num(vals[1]), num(vals[2]), num(vals[3])
        gw_pct = (gw / tot * 100.0) if tot > 0 else 0.0

        row = {
            "country": "LV",
            "lau_id": lau_id,
            "municipality": name,
            "population": pop,
            "current_category": "",
            "current_value_type": "",
            "found_category": "",
            "confidence": "",
            "evidence": "",
            "source_name": "",
            "source_url": "",
            "year": "",
            "status": "",
            "notes": "",
            "water_body": "",
            "water_body_lat": "",
            "water_body_lon": "",
        }

        if lau_id in DIRECT_OVERRIDES:
            row.update(DIRECT_OVERRIDES[lau_id])
        elif lau_id in AQU_OVERRIDES:
            cat, conf, ev, note = AQU_OVERRIDES[lau_id]
            row.update(
                found_category=cat,
                confidence=conf,
                evidence=ev,
                source_name=AQU_SOURCE,
                source_url=AQU_URL,
                year="2026",
                status="found",
                notes=note,
            )
        elif tot > 0 and gw_pct >= 50.0:
            if sw == 0.0:
                conf = "high"
            elif gw_pct >= 95.0:
                conf = "medium"
            else:
                conf = "low"
            notes = (
                f"region-wide: OSP/CSB DRU010 (2025); pre-2021 LAU mapped to post-2021 {dru_name} ({dru_code}); "
                f"total abstraction across all NACE sectors ({gw_pct:.1f}% GW)"
            )
            if lau_id in RIGAS_UDENS_SUBURBS:
                notes += f"; {RIGAS_UDENS_SUBURBS[lau_id]}"
            row.update(
                found_category="Groundwater",
                confidence=conf,
                evidence=(
                    f"DRU010 (2025) for {dru_name} ({dru_code}): {n_sites} abstraction sites, "
                    f"total {tot:.3f} tūkst. m³ = groundwater {gw:.3f} tūkst. m³ ({gw_pct:.1f}%) + "
                    f"surface water {sw:.3f} tūkst. m³ ({100.0 - gw_pct:.1f}%)."
                ),
                source_name=DRU_SOURCE,
                source_url=DRU_URL,
                year="2025",
                status="found",
                notes=notes,
            )
        else:
            row.update(
                found_category="",
                confidence="",
                evidence=(
                    f"DRU010 (2025) for {dru_name} ({dru_code}): total abstraction across all sectors is "
                    f"{tot:.3f} tūkst. m³ (groundwater {gw:.3f} [{gw_pct:.1f}%], surface water {sw:.3f} "
                    f"[{100.0 - gw_pct:.1f}%]). Surface water appears driven by non-drinking-water sectors "
                    "(aquaculture/industry/energy), but no direct utility groundwater statement was verified."
                ),
                source_name=DRU_SOURCE,
                source_url=DRU_URL,
                year="2025",
                status="needs check",
                notes=(
                    f"region-wide: OSP/CSB DRU010 (2025); pre-2021 LAU mapped to post-2021 {dru_name} ({dru_code}); "
                    "DRU010 includes non-public-supply sectors (NACE E36 national SW is 25,357.607 tūkst. m³, "
                    "virtually all in Rīga)"
                ),
            )
        rows.append(row)

    header = [
        "country", "lau_id", "municipality", "population",
        "current_category", "current_value_type", "found_category", "confidence",
        "evidence", "source_name", "source_url", "year", "status", "notes",
        "water_body", "water_body_lat", "water_body_lon",
    ]
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=header)
        w.writeheader()
        w.writerows(rows)

    df = pd.DataFrame(rows)
    df["pop_num"] = pd.to_numeric(df["population"], errors="coerce").fillna(0)
    tot_pop = df["pop_num"].sum()
    found_pop = df.loc[df["status"] == "found", "pop_num"].sum()
    print(f"Wrote {len(df)} rows to {OUT_CSV}")
    print("Status counts:\n", df["status"].value_counts().to_string())
    print("Category counts:\n", df["found_category"].value_counts().to_string())
    print("Confidence counts:\n", df["confidence"].value_counts().to_string())
    print(f"Found population: {found_pop:,.0f} / {tot_pop:,.0f} ({found_pop / tot_pop * 100:.1f}%)")


if __name__ == "__main__":
    main()
