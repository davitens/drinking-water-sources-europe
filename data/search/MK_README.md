# North Macedonia (MK) — main drinking-water source per municipality

Output: `data/search/MK.csv` (80 rows, one per LAU unit).
Municipality list: `data/search/MK/municipalities.csv` (from `data/raw/gisco_lau/
LAU_RG_01M_2021_4326.shp`, `CNTR_CODE == 'MK'`, 80 units).
Builder: `data/search/MK/build_mk.py` (writes the CSV; no manual edits to the CSV).

## Municipality list and population

The 80 LAU units of the GISCO 2021 file are exactly the 80 municipalities of the
Law on Territorial Organisation (including the ten municipalities of the City of
Skopje; the City of Skopje as a separate unit of local self-government is not a
separate LAU and has no row).

`lau_id` is the GISCO `LAU_ID` (e.g. `MK00101`), so it joins to `GISCO_ID` directly.

Population is the **2021 census** total resident population (State Statistical
Office, T-01 "Total resident population, households and dwellings by
municipalities, Census 2021"), not `POP_2021` from the GISCO file. The GISCO column
sums to 2,063,419 for MK, i.e. it carries an estimate rather than the census; the
census values sum to exactly 1,836,713, the published national total. Using the
census keeps the MK file internally consistent.

## What was done

### Dataset-first pass — result: no public per-municipality source register exists

Checked and rejected (all 2026-12-10):

| Candidate | What it actually contains |
|---|---|
| MakStat PxWeb table **630** "Public water supply system by water sources" (`makstat.stat.gov.mk`) | Water × year only — **national** totals by groundwater, springs, watercourse, reservoir, lake, imports. Updated to 2025. Gives the national split (springs 63.4% of 2023 abstraction) but has no municipal dimension. |
| MakStat tables 600, 625, 631, 670 | Abstraction/delivery/wastewater totals; no municipal source-type field. |
| **ERC** (Energy and Water Services Regulatory Commission) annual reports and the [list of water service providers](https://www.erc.org.mk/odluki/LISTA%20SO%20DAVATELI%20NA%20VODNI%20USLUGI%20VO%20RSM%20-%2026.09.2025.pdf) | Names all 79 providers and the municipalities they serve, plus tariffs. **No source type.** Used here only to identify the provider of a municipality. |
| **Institute of Public Health** annual drinking-water reports (2024, 2025) | Aggregate compliance and access statistics by urban/rural and by "central / village / own / other" supply. No per-municipality source type. |
| MoEPP water-permit register / "Programa za upravuvanje so vodite" | Individual permit applications as PDFs, not a queryable table; only a handful are online. |
| River basin management plans (Vardar, Strumica, Prespa) | The MoEPP links (`moepp.gov.mk/wp-content/uploads/2015/01/…`) returned **404** on 2026-12-10. |
| JICA "Integrated Water Resources Development and Management Master Plan" (1999), 6 volumes on `openjicareport.jica.go.jp` | Scanned; the cadastres of springs and wells (Прилог Q/R) are in a volume that is not online (the `_03`, `_08`… files are 404). Volume text OCR'd and checked: national/regional, not a per-municipality supply table. |
| Eurostat `env_watabs_rb`, EEA WISE SoE Water Quantity | MK is not in Eurostat; EEA reporting for MK is national. |
| geoBoundaries / GADM | Not needed — GISCO covers MK. |

So the per-municipality evidence came from documents, not from a ready dataset.

### Sources that did carry municipality-level statements

1. **[Water Strategy of the Republic of Macedonia (draft), MoEPP, 2009](https://faolex.fao.org/docs/pdf/mac201976.pdf)**
   (FAOLEX mirror, 232 pp.). Section 3.2.1 states, for the towns by name, whether
   they are supplied from springs, groundwater or treated surface water, and which
   are combined. Section 3.1.3.1 describes, water-management division by water
   management division, which aquifers and springs are used for supply and names the
   towns (Rašče/Skopje, Studenčica/Kičevo–M. Brod–Kruševo–Prilep, Lukar/Kavadarci–
   Negotino, Rosoki/Debar, the Ohrid–Struga springs, the Gevgelija/Bogdanci wells,
   Ovče Pole wells at Lozovo, the Pelagonia wells, the Strumica artesian wells). This
   is the backbone of the file: **47 rows**.
2. **[Mircovski & Spasovski (2005), "Water supply from the karst aquifers in the
   Republic of Macedonia"](https://eprints.ugd.edu.mk/4136/1/water_rasources_v.mircovski.pdf)**
   — per-town karst intakes with yields (Skopje/Rašče, Kavadarci+Negotino/Lukar,
   Ohrid/Biljanini Izvori+Bej Bunar, Gevgelija/Konska alluvium, Valandovo, the
   Vevcani spring). Used as a second source for 5 rows.
3. **[JP Vodovod i Kanalizacija Skopje — "Sistem za vodosnabduvanje na grad
   Skopje"](https://vodovod-skopje.com.mk/mk-MK/article/SISTEMZAVODOSNABDUVANjENAGRADSKOPJE)**
   — "the water needs of the City of Skopje are almost entirely met from the Rašče
   spring" (two captages, 6 m³/s), with the Nerezi (4 wells) and Lepenec (3 wells)
   well fields used in summer. Applied to the ten City of Skopje municipalities at
   **low** confidence (utility-level attribution).
4. **[JP Vodovod Ohrid, annual report 2024](https://www.vodovod-ohrid.com.mk/info/Godi2024.pdf)**
   — springs Letnica, Biglišta, Ponik, Sv. Ilija 64 l/s; wells Studenčišta +
   Biljanini Izvori 135 l/s; Orman wells 80 l/s; Lake Ohrid only in summer (200 l/s
   installed). The only municipality with a quantified source split.
5. **[KJP Vodovod Kočani, annual report 2023](https://vodovodkocani.com.mk/wp-content/uploads/2025/10/Izvestaj-za-rabotewe-na-KJP-Vodovod-za-2023-1.pdf)**
   — 12 operating boreholes in Grdovski Orman, ~228 l/s, plus a treatment plant.
6. **[GIM (Građevinski institut Makedonija), protection zones of public water-supply
   sources](https://gim.mk/portfolio/%D0%B7%D0%B0%D1%88%D1%82%D0%B8%D1%82%D0%BD%D0%B8-%D0%B7%D0%BE%D0%BD%D0%B8-%D0%BD%D0%B0-%D0%B8%D0%B7%D0%B2%D0%BE%D1%80%D0%B8%D1%88%D1%82%D0%B0-%D0%B7%D0%B0-%D0%B2%D0%BE%D0%B4%D0%BE%D1%81%D0%BD%D0%B0)**
   — names the Dulo spring (Čučer-Sandevo), the Pelince well (Staro Nagoričane), the
   Kriva Palanka wells, the Lukar spring (Kavadarci) and the Studenčica spring
   (7 municipalities). Used for 5 rows.
7. **[Рацин, 21.11.2026, "Изобилство извори на Шар Планина, а полошките села немаат
   вода за пиење"](https://racin.mk/makedonija/izobilstvo-izvori-na-shara-a-poloshkite-sela-nemaat-voda-za-piene)**
   — springs and captages feeding Tearce and Bogovinje; used at low confidence.
8. Macedonian Wikipedia, Opština Plasnica (Studenčica regional water supply) — medium.

Nothing was interpolated, and no municipality got a category from a neighbouring
municipality. Where only the **water-management division** text applies (an areal
hydrogeological description, not a supply statement), the row is `needs check` with
the division text quoted in `evidence` and the reason in `notes`.

## Counts

| Status | Rows |
|---|---|
| found | 49 |
| needs check | 26 |
| no source found | 5 |

| Category (found rows) | Rows |
|---|---|
| Groundwater | 38 |
| Surface water | 6 |
| Mixed | 5 |
| (blank — needs check / no source) | 31 |

| Confidence (found rows) | Rows |
|---|---|
| high | 8 |
| medium | 28 |
| low | 13 |

Groundwater 38 of 49 is what the geology and the strategy imply: public supply is
dominated by karst springs (Rašče, Studenčica, Lukar, Rosoki, Biljanini Izvori,
Vrutok) and by alluvial well fields (Skopje, Gevgelija, Kočani, Strumica valley).
The six surface-water municipalities are Berovo, Sveti Nikole, Strumica, Bitola,
Kratovo and Kumanovo: all are treated river/reservoir systems. Five are genuinely
mixed: Veles, Kavadarci, Negotino, Vinica, Delčevo.

High confidence (8): Kočani, Kičevo, Makedonski Brod, Ohrid, Gevgelija, Radoviš,
Kruševo, Prilep — each has a utility document or a strategy sentence naming the
municipality's main intake.

## Remaining municipalities (31)

`needs check` (26) — the regional description exists, but no intake is named for the
municipality: Gradsko, Demir Kapija, Rosoman, Zrnovci, Karbinci,
Češinovo-Obleševo, Debarca, Centar Župa, Vasilevo, Novo Selo, Dolneni,
Krivogaštani, Mogila, Novaci, Brvenica, Vrapčište, Želino, Jegunovce,
Mavrovo i Rostuše, Lipkovo, Aračinovo, Zelenikovo, Ilinden, Petrovec, Sopište,
Studeničani.

`no source found` (5): Čaška, Makedonska Kamenica, Pehčevo, Konče, Rankovce.

Also in `data/search/MK/remaining_municipalities.txt`.

Cheapest ways to close them, in order: (a) the regional Public Health Centre
(ЦЈЗ) annual drinking-water reports for Skopje, Veles, Štip, Bitola, Prilep,
Tetovo, Ohrid and Strumica, which tabulate each supply object with its source
type — not published as a single file, so each centre has to be asked or its PDF
found; (b) the municipal LEAP (ЛЕАП) documents and the municipal "Програма за
работа" of the small utilities; (c) the water-management-division chapters of the
Water Strategy are already quoted in `evidence` and could be turned into a
labelled regional value if the merge team decides a division-level statement is
acceptable (it is not a supply statement, so it was not used here).

## Merge warnings

- **`lau_id` is the GISCO LAU code** (`MK00101` … `MK00817`), so a direct join on
  `GISCO_ID` works. All 80 units are covered exactly once.
- **Population is the 2021 census**, not GISCO `POP_2021` (which sums to 2.06 M and
  is an estimate). If the Europe build expects `POP_2021` everywhere, MK will differ
  by up to ~12% per municipality.
- **31 rows have no `found_category`.** 26 are `needs check` (regional description
  only) and 5 are `no source found`. They should stay grey; do not fill them from a
  national average without labelling it.
- **Utility-level rows:** the ten City of Skopje municipalities (Aerodrom, Butel,
  Gazi Baba, Gjorče Petrov, Karpoš, Kisela Voda, Saraj, Centar, Čair, Šuto Orizari)
  are all `Groundwater` / **low** because the Skopje utility statement covers the
  city as a whole, not each municipality. Saraj is only partly on the city system.
- **Regional-system rows:** Kičevo, Makedonski Brod, Kruševo and Prilep all draw on
  the same Studenčica spring; sharing an intake is correct here and is not a
  duplicate.
- **The 2009 Water Strategy is a draft** and predates the current source
  arrangements in Tetovo, Kumanovo and Štip. Where a newer utility document exists
  (Skopje, Ohrid, Kočani, GIM) it was preferred and the difference is noted in the
  row.
- **Veles, Kavadarci, Negotino, Vinica and Delčevo are `Mixed`** because the
  country's own strategy lists them under two classes in the same paragraph, not
  because a 50/50 split was measured. Veles is listed in both the groundwater and
  the surface-water sentence; Kavadarci/Negotino are "combined spring and surface"
  in the strategy while the hydrogeological paper says "mainly" the Lukar spring.
- **Bitola is typed Surface water** on the strength of the strategy and because its
  intake is the Streževo dam/accumulation on the Šemnica (72–76 m dam, 112–117
  million m³). The reservoir is fed by karst springs, so a "spring" reading is
  defensible; the note in the row says so.
- **Ohrid is typed Groundwater**, not Mixed: the utility reports 279 l/s from
  springs and wells against lake water used only in summer (200 l/s installed), so
  groundwater is above half on an annual basis. The row quotes the utility's own
  figures; if a summer-only view is wanted, it becomes Mixed.
- **Kumanovo, Kratovo, Sveti Nikole, Probištip and Štip** are affected by the
  Zletovica surface-water system. Kumanovo/Kratovo/Sveti Nikole are typed Surface
  water and Štip/Probištip Groundwater (their existing well fields), which is the
  position of the 2009 strategy; the Zletovica scheme changed the balance after it.
- **Dojran** abstracts from wells in the shore of Lake Dojran, which is groundwater,
  not lake water; the CŽS has flagged naturally occurring arsenic in those wells.
- **No desalination and no bank-filtration rows.** Several well fields sit in river
  alluvium (Skopje Nerezi/Lepenec on the Lepenec, Kočani in the Bregalnica valley,
  Gevgelija on the Konska) and may include bank filtration, but no document
  describes the intake design, so they are typed Groundwater.
