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
