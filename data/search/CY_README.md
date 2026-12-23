# Cyprus (CY): drinking-water source search

615 GISCO LAU 2021 units (communities and municipalities; the units in the north have no population).
`CY.csv` is written by `CY/apply_sources.py`.

## How Cyprus is supplied

Drinking water for towns and most villages comes from the Water Development Department's (WDD) government water
works, sold in bulk to the water boards and district local government organisations (EOA). The works mix
desalination (about 80% nationally in March 2026, after years of drought), treated dam water (Tersefanou, Kornos,
Limassol, Asprokremmos, Kannaviou refineries) and boreholes. Shares change from year to year with dam storage.

## First pass (2026-12-22): 37 units, about 443,000 people

| Area | Units | Kind | Conf. | Source |
|---|---|---|---|---|
| Free Famagusta | Paralimni, Ayia Napa (medium); Deryneia, Sotira, Liopetri, Frenaros, Avgorou, Achna, Acheritou (low) | Desalinated seawater | | WDD: Dhekelia "covers for the drinking water requirements of the Free Famagusta area" |
| Nicosia urban area | Nicosia, Strovolos, Lakatamia, Aglantzia, Engomi, Latsia, Ayios Dometios, Geri | Desalinated seawater | low | WDD: Dhekelia and Larnaca "satisfy a great part" of Nicosia district needs. District-level |
| Larnaca urban area | Larnaca, Aradippou, Livadia, Dromolaxia-Meneou, Oroklini | Desalinated seawater | low | WDD: the Larnaca plant "satisfies to a great extent" Larnaca's needs. District-level |
| Paphos, Kouklia to Peyia | Paphos, Geroskipou, Chloraka, Empa, Peyia, Tala, Konia, Kissonerga, Mesogi, Timi, Tremithousa, Mandria, Kouklia, Lemba, Acheleia | Surface water | low | Asprokremmos refinery: 30,000 of 43,000 m3/day district demand (~70%) |

## Still open

- **Limassol:** the WDD page and EOA Limassol disagree (desalination "a great part" versus "mainly from the two dams").
- **Rural communities:** many have their own boreholes or springs (Troodos, Pitsilia, Tylliria). They need community-level statements.
- **WDD annual reports:** the old moi.gov.cy links return 404. If the reports are found on gov.cy, their per-system volumes could replace the district-level rows.

## Second pass (2026-12-23): 39 units, about 452,000 people (53.8% of the file's population)

| Status | Units | Population |
|---|---|---|
| found | 39 | 451,894 |
| needs check | 576 (180 of them without population, in the north) | 388,513 |
| no source found | 0 | |

| Category | Units |
|---|---|
| Desalinated seawater | 24 (medium 2, low 22) |
| Surface water | 15 (low) |

New rows: **Tseri** and **Anthoupoli** (Desalinated seawater, low). EOA Nicosia names them among the areas supplied
from "Nicosia reservoirs" filled by the WDD pipeline (Cyprus Mail, 28 Aug 2025), so the WDD Nicosia statement used for
the other Nicosia water-board municipalities applies to them (district-level).

Notes added, status still `needs check`:

- **EOA Lemesos area** (Limassol, Kato Polemidia and the districts and communities its
  [water supply page](https://eoalemesos.org.cy/en/water-supply-service) names, about 160,000 people): the kind stays
  open. WDD: Episkopi and Vassilikos desalination "satisfy a great part" of Limassol district needs; EOA Lemesos's
  president (Filenews, 9 Mar 2026): the city is supplied "mainly from the two dams of Kourris and Germasogeia", while
  listing 55,000 m3/day of desalination against 80,000 m3/day supplied. A share would have to be computed from these
  capacities, against the utility's own "mainly" statement, so no category was set.
- **Western Nicosia** (Agrokipia, Anageia, Astromeritis, Denia, Ergates, Mammari, Orounta): EOA Nicosia says they
  "still depend on boreholes and small reservoirs". No majority, and the small reservoirs may be the Klirou and
  Tamassos dams with their rapid filtration plants, so the kind is unclear.

### Why 80% was not reached

About 160,000 of the 388,500 people still open live in the Limassol area, where the two official sources disagree
(above). Most of the rest live in villages that the WDD says often "have their own sources of drinking water which
they use depending on the water status" (gov.cy, Governmental Water Supply Systems), and no list of which community
uses which source was found. The leads checked are in `CY/leads.md`.

What would resolve it:

- EOA Lemesos's (or the WDD Limassol GWSS's) volumes by source for a recent year.
- The WDD's supply table per local water supply authority (more than 180 are supplied); the annual reports on gov.cy
  (2019-2022) give production per plant only. The 2023 and later reports were not on the gov.cy page.
- EOA Nicosia and EOA Larnaca lists of their water supply areas (not found online).

National context (not used in any row): government water works supplied 112.6 MCM for domestic use in 2024, of which
74.9 desalination, 34.6 dams and 3.1 boreholes ([WDD statistics](https://www.gov.cy/media/sites/168/2026/02/Diathesi_Domestic_2024_grk.xls)).

## Reuse terms

| reuse | found rows | Source |
|---|---|---|
| not allowed | 24 | WDD Desalination Plants page (gov.cy footer "© Republic of Cyprus, 2026", no reuse terms) |
| not allowed | 15 | Cyprus Mail (terms: content "for your personal use and information only", no commercial use) |
