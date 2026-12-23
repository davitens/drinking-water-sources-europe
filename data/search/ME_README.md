# Montenegro (ME) — main drinking-water source per municipality

Output: `data/search/ME.csv` (25 rows, one per opština).
Municipality list: `data/search/ME/municipalities.csv`.

## What was done

Montenegro is not in the GISCO LAU 2021 file, so the list was built first. The country has
25 opština; the list uses **ISO 3166-2:ME** codes as `lau_id` (`ME-01` … `ME-25`), which are
stable, official and cover all 25. The geoBoundaries `MNE ADM1` (2017, 23 units) `shapeID` is
recorded per row in `municipalities.csv`; it is missing Tuzi (created 2018) and Zeta (created
2022), so it cannot be the primary key. Population is the final 2023 census, MONSTAT
release 133/2024 of 15.10.2024; the 25 values sum to 623,633, the published national total.

The search was dataset-first and found a national register, so no municipality needed a
village-by-village search:

1. **Odluka o određivanju izvorišta namijenjenih za regionalno i javno vodosnabdijevanje
   (javnim vodovodom) i utvrđivanju njihovih granica** — Official Gazette of Montenegro
   36/08, amended 143/21. A legal register that names, for each opština, the intakes used for
   public water supply (e.g. Nikšić: "Gornji Vidrovan, Donji Vidrovan, Poklonci"; Herceg Novi:
   "Opačica, akumulacija Trebišnjica"). Covers 24 of 25 municipalities; Zeta did not exist yet.
2. **Revizija i ažuriranje "Projekcije dugoročnog snabdijevanja vodom Crne Gore"** (Ministry of
   Sustainable Development and Tourism / AMPLITUDO, 2016, 601 pp.) — one chapter per
   municipality describing each intake, its type (karst spring, captage, well field, reservoir,
   river) and its yield in l/s. This is the source of the type statement for 21 rows.
3. Utility and municipal documents where they are more specific or newer: Vodovod Budva,
   Vodovod Pljevlja, VIK Ulcinj, Cetinje local energy plan 2024, Cetinje local environmental
   plan 2025–2028.

Every row therefore rests on a supply-side statement (which water is delivered to the
municipality), not on abstraction statistics. No national or regional average was used and no
value was interpolated.

## Counts

| Status | Rows |
|---|---|
| found | 24 |
| needs check | 1 (Pljevlja) |
| no source found | 0 |

| Category | Rows |
|---|---|
| Groundwater | 23 |
| Surface water | 1 (Herceg Novi) |
| Mixed | 1 (Pljevlja) |

| Confidence | Rows |
|---|---|
| high | 19 |
| medium | 5 (Budva, Herceg Novi, Plav, Tivat, Zeta) |
| low | 1 (Pljevlja) |

The result is what the geology implies: public supply is almost entirely karst springs and
spring-fed well fields. The single surface-dominated municipality is Herceg Novi, fed mainly
from the Trebišnjica reservoir (Bilećko jezero) through the Plat–Mojdež pipeline. The Pljevlja
system is the only genuinely mixed one: karst springs at Jugoštica, Breznica and Odžak plus the
Otilovići reservoir on the Ćehotina.

## Main datasets

| Dataset | URL | Unit | Use |
|---|---|---|---|
| Odluka o izvorištima (Sl. list CG 36/08, 143/21) | https://wapi.gov.me/download/a666511b-5489-4968-ba24-461d292e951f?version=1.0 | Municipality | Names the public-supply intakes of 24 opština |
| Revizija "Projekcije dugoročnog snabdijevanja vodom Crne Gore" (2016) | https://wapi.gov.me/download/35228998-60ae-481a-a8f3-e2fd1925e5d3?version=1.0 | Municipality / intake | Type and yield of each intake |
| MONSTAT census 2023, final results (release 133/2024) | https://monstat.org/uploads/files/popis%202021/saopstenja/SAOPSTENJE_Popis%20stanovnistva%202023%20I_cg.pdf | Municipality | Population |
| geoBoundaries MNE ADM1 (2017) | https://www.geoboundaries.org/api/current/gbOpen/MNE/ADM1/ | Municipality polygon | List cross-check (23 units, no ADM2 available) |

Utility / municipal sources used as the primary URL on individual rows:

- Vodovod Budva, Istorijat: https://vodovodbudva.me/home-1/istorijat/
- Vodovod Pljevlja, Objekti i postrojenja: https://www.vodovodpljevlja.com/about-us/buildings-and-facilities
- VIK Ulcinj, Vodovodni sistem: https://vik-ulcinj.me/vodovodni-sistem/
- Prijestonica Cetinje, Lokalni energetski plan 2024–2033: https://www.cetinje.me/cetinje/cms/public/image/dokumenta/cf2f25a75cc7bed11386b40f38074b4b.pdf

Helper files in `data/search/ME/`: `gb_mne_adm1.geojson` (downloaded boundary list; ODbL 1.0, so not kept in the
repository: `scripts/build_search.py` downloads it from geoBoundaries when missing),
`odluka_izvorista.pdf` (source register), `projekcija_2016.pdf` + `projekcija_2016.txt`
(601-page study and its text extract), `scripts/build_me_csv.py` (writes `ME.csv`).

## Remaining municipalities

None. All 25 are recorded.

## Merge warnings

- **`lau_id` is not a GISCO LAU code.** Montenegro has no LAU units in the GISCO 2021 layer, so
  the IDs are ISO 3166-2:ME (`ME-01`…`ME-25`). Any join to `GISCO_ID` will fail; the country
  needs the geoBoundaries ADM1 polygons (23 units) plus Tuzi and Zeta, or a national
  municipality layer. Serbia, Albania, Kosovo and Bosnia and Herzegovina will hit the same
  problem.
- **Tuzi and Zeta have no polygon in geoBoundaries MNE ADM1 2017** and no entry in the 2016
  study or the 2021 source register. Their rows are typed from the documents that describe the
  systems serving them (Tuzi: wells Tuzi/Milješ/Vuksanlekići/Dinoša from the Podgorica chapter;
  Zeta: Golubovci area fed from Podgorica and the Vuksanlekići well field). Zeta is
  `medium` confidence for that reason.
- **Pljevlja** is the only `needs check`: both karst springs and the Otilovići reservoir are in
  use, no annual split is published, and the balance flips with the hydrological year. It is
  recorded as `Mixed` / `low`.
- **Budva's "Rijeka Reževići"** is a spring, not a river intake, despite the name (a 347 m adit
  into the spring; yields 50–60 l/s at minimum). Do not re-type it as surface water from the
  name alone.
- **Coastal municipalities also import regional water** (Budva, Kotor, Tivat, Bar, Ulcinj;
  Tivat up to 90% in summer). The regional source is the Bolje sestre karst spring, so the
  category is unaffected — but a future "supply zone" layer should attribute that water to the
  spring, not to the coastal municipality's own intakes.
- **Well fields next to rivers** (Podgorica Ćemovsko polje and Mareza wells in the Morača
  alluvium; Ulcinj Lisna Bori on the Bojana) may include bank filtration. They are typed
  Groundwater because the sources call them springs/wells; a bank-filtration category would
  need the intake design, which these documents do not give.
- Populations are 2023 census finals (not 2021), so they differ from the GISCO `POP_2021`
  column used for AT/BE.
