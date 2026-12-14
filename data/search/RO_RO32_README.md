# Romania — București-Ilfov (RO32): drinking-water source search

## Region and municipality list

NUTS 2 **RO32 = București-Ilfov**: the capital and Ilfov county. The list was built with a spatial join of the
GISCO LAU 2021 representative points to the GISCO NUTS 2021 level-2 polygon `RO32`
(`RO_RO32/build_municipalities.py`): **41 LAU units, 2,623,975 inhabitants** (POP_2021).

- The mission expected "about 100 LAU units and about 2.3 million". GISCO LAU 2021 has only **41** units for
  RO32: Bucharest is **one** unit (`Municipiul Bucureşti`, its six sectors are not separate LAUs) and Ilfov county
  has 40 (8 towns and 32 communes). The "about 100" figure matches the number of *villages* or includes the
  Bucharest sectors, which the LAU layer does not have.
- Population is GISCO `POP_2021`, as in the other Romanian files. It is higher than the 2021 census (Bucharest
  1.72 M in the census vs 2.16 M here); the figure is the one in `data/search/lau_2021_list.csv` and was not
  replaced.

## Counts

- Rows: **41** (one per LAU unit)
- `found`: **41**
- `needs check`: **0**
- `no source found`: **0**
- Sourced population: **2,623,975 = 100%** of the file's population

| Category | high | medium | low | total | population |
|---|---|---|---|---|---|
| Groundwater | 10 | 19 | 3 | 32 | 284,019 |
| Surface water | 3 | 2 | 1 | 6 | 2,263,952 |
| Mixed | 0 | 3 | 0 | 3 | 76,004 |
| **Total** | **13** | **24** | **4** | **41** | **2,623,975** |

- **12 rows** are marked `region-wide: DSP Ilfov ZAP register 2022` (the county public-health register of supply
  zones, read once for the whole county).
- **17 rows** are utility-level (`confidence = low` or `medium`, "utility-level" in `notes`): they rest on the
  Ilfov regional water project's statement about a whole supply system, not on a measurement for that commune.

## Main datasets

1. **DSP Ilfov, county drinking-water report 2022** — per supply zone (ZAP): zone name, localities, source
   category (`profunzime` / `suprafață` / `mixtă`), intake name ("Râul Argeș", "39 Foraje") and supplied
   population. 12 large zones + 23 small zones; Glina is the only small zone with a surface source.
   https://dspilfov.ro/assets/site/compartimente/evaluarea-factorilor-de-risc/raportcalitateapa2022.pdf
   (the 2021 report has the same structure: `raportcalitateapa2021.pdf` on the same page).
2. **DSP București, drinking-water report 2025** — Bucharest: 10 zones (6 large), "Sursa de apă ZAP mari: 100% de
   suprafață", "râurile Dâmbovița și Argeș", 1,879,831 consumers.
   https://www.dspb.ro/pdf/sanatate-publica/monitorizare-calitate-apa/Raport%20calitate%20apa%20potabila%202025.pdf
3. **DSP Ilfov water-safety plans 2023** (Otopeni, Chitila, Popești-Leordeni, Buftea, Corbeanca) — per-system
   description of the borehole fronts and of the connection to the Apa Nova Bucharest network.
   https://dspilfov.ro/compartimente/evaluarea-factorilor-de-risc
4. **Apă-Canal Ilfov / ADIA Ilfov regional water project, feasibility study (2018)** — groups the county's 22
   supply systems: 1 on the Bucharest network (Glina), 1 mixed (Pantelimon), 17 on their own deep boreholes
   (Brănești, Cernica, Poșta–Bălăceanca, Mogoșoaia, Bragadiru, Cornetu, Ciorogârla, Domnești, Clinceni, Măgurele,
   Balotești, Tunari, Periș, Ciolpani, Moara Vlăsiei, Grădiștea, Gruiu), 3 with no source (Petrăchioaia,
   Căldăraru–Tânganu, Jilava).
   https://primaria-clinceni.ro/wp-content/uploads/2018/08/01.SF_V1_Cap.1_Rev.09.pdf
5. **ANMAP, environmental impact report of the same project (2016)** — same grouping plus Afumați, Găneasa and
   Petrăchioaia as own-borehole systems and Jilava as mixed.
   https://anmap.gov.ro/documents/22999/18551586/RIM_AC%20Ilfov_APM%20Ilfov.pdf
6. **Euro Apavol (Veolia) feasibility study, 2023** — per-system source table for the communes outside the ADIA
   area (1 Decembrie/Copăceni, Berceni, Voluntari/Ștefăneștii/Dascălu, Dărăști).
   https://apavol.ro/wp-content/uploads/2023/08/Prezentare-Seminar-Studiu-Fezabilitate-8.08.2023.pdf
7. Commune-level documents: Domnești (ADIA: "5 foraje subterane, 180 m"), Ștefăneștii de Jos (2026 design brief:
   6 boreholes), Vidra (2025 environmental file: 4 boreholes), Dascălu (2023 news: 2 deep wells), Copăceni (2024:
   3 boreholes), Chiajna (Veolia 2024 water balance: source = Apa Nova network), Dragomirești-Vale (4 deep wells),
   Snagov (PDD: new deep boreholes), Nuci (no centralised supply; household wells). URLs are in the CSV and in
   `RO/leads.md`.
8. **World Bank, Bucharest urban-development study (2021)** — used as a cross-check for Bucharest: the old well
   fields are in conservation and "the main water sources of Bucharest City remain the Argeș and Dâmbovița
   rivers" (Arcuda ≈ 2/3, Roșu 25%, Crivina 8%).
   https://documents1.worldbank.org/curated/en/099810306272233777/pdf/P1695770381d650e10bb870b13074fdc52c.pdf

## What was not searched

Nothing was left unsearched: all 41 units have a documented source. The gaps are in **quality**, not coverage:

- **Corbeanca, Snagov, Jilava, Berceni** (`confidence = low`) rest on indirect wording (wellhead protection,
  "new deep boreholes", a treated-water main from the Jilava works) rather than a statement naming the intake.
- **Nuci** has no centralised supply; the row records that households use their own wells.
- The DSP Ilfov register is from **2022** and the regional-project documents from 2016–2018. Several communes are
  in the middle of the Bucharest-network extensions (1 Decembrie, Berceni, Copăceni, Dascălu, Ștefăneștii de Jos);
  where the works are finished the category may become `Mixed` or `Surface water`.

## Merge warnings

- **Population basis.** `population` is GISCO POP_2021 (Bucharest 2,158,169). The 2021 census gives 1.72 M for
  Bucharest, so the file's population sum (2.62 M) is higher than the ~2.3 M the mission expected.
- **Bucharest is one LAU unit.** Its six sectors are not separate rows; the DSP Bucharest report gives the six
  large zones per sector but the map geometry has no sector polygons.
- **Utility-level rows (17).** They apply an operator/system statement to the commune: Cernica, Brănești,
  Balotești, Afumați, Snagov, Clinceni, Tunari, Periș, Gruiu, Moara Vlăsiei, Cornetu, Ciorogârla, Găneasa,
  Ciolpani, Petrăchioaia, Grădiștea, Dărăști-Ilfov. Most come from the Ilfov regional project, which describes
  *systems* (several villages each).
- **Planned vs current supply.** The 2023 Euro Apavol study lists Berceni, Voluntari/Ștefăneștii/Dascălu and
  1 Decembrie as (to be) fed from the Bucharest network. The CSV keeps the *existing* local source where the
  commune's own document shows one (Ștefăneștii: 6 wells, 2026; Dascălu: 2 wells, 2023; 1 Decembrie: 7 wells,
  2022) and says so in `notes`. These four rows are the most contestable in the file.
- **Mixed rows** (Popești-Leordeni, Otopeni, Chitila) follow the public-health register's own category `mixtă`,
  which gives a list of intakes (Argeș + N boreholes) but no shares; they are not computed majorities.
- **Borehole counts differ between documents** (Chitila: 18 in the 2022 register, 4 in the 2023 safety plan;
  Popești-Leordeni: 14 vs 16). The evidence quotes the register; the plan's count is in `notes`.
- **No averages** were written into the CSV. The county-level synthesis (Bucharest 100% surface; Ilfov 36 zones,
  348,000 consumers, 13 large zones) is in the INSP national report and stays out of the rows.

## Five found rows rechecked (URL opened again, quote and category checked)

| Municipality | Category | Source | Check |
|---|---|---|---|
| Municipiul Bucureşti | Surface water / high | DSP București 2025 (PDF) | "Sursa de apă ZAP mari: 100% de suprafață" and "Sursa de apa: suprafață - râurile Dâmbovița și Argeș" present in the opened PDF; surface water is correct. |
| Oraş Voluntari | Surface water / medium | DSP Ilfov 2022 (PDF) | "ZAP 10: NUME : VOLUNTARI 1 ... categorie: profunzime ... (11 Foraje)" and "VOLUNTARI 2 ... suprafață ... (Râul Argeș)" present; 25,401 of 39,662 supplied = 64%, majority surface. |
| Comuna Chiajna | Surface water / medium | Primăria Chiajna, HCL 65/2025 | "Sursa fiind rețeaua Apa Nova București" present in the two supply-point descriptions; Apa Nova water is surface (Argeș/Dâmbovița). |
| Comuna Copăceni | Groundwater / medium | Primăria Copăceni, 2024 | "un sistem centralizat de alimentare cu apa ... constituita din 3 foraje hidrogeologice" present; boreholes = groundwater. |
| Comuna Vidra | Groundwater / high | Primăria Vidra, memoriu 2025 (PDF) | "sursa de alimentare cu apa bruta din subteran, prin intermediul a patru foraje F1 ... F2-4" present twice in the opened PDF; groundwater. |

## Files

- `data/search/RO_RO32.csv` — the search table.
- `data/search/RO_RO32/municipalities.csv` — the 41 LAU units (GISCO LAU 2021, POP_2021).
- `data/search/RO_RO32/build_municipalities.py` — spatial join to NUTS RO32.
- `data/search/RO_RO32/build_csv.py` — regenerates the CSV from the researched rows.
- `data/search/RO/leads.md` — the shared Romanian lead table (new RO32 leads appended).
