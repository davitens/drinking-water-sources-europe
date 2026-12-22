# Finland (FI): kunta without a VEETI value

## Scope

`scripts/build_fi.py` types each kunta from the residents connected to the networks registered in it (VEETI 2024). It leaves out 39 kunta, about 800k people:

- Espoo, Vantaa and Kauniainen, because HSY files its networks under Helsinki.
- Kunta whose utilities reported no or few connected residents for 2024.
- The 16 Åland kunta, which aren't in VEETI.

This search covers those 39. The table is built by `python data/search/FI/apply_sources.py`, which downloads VEETI itself.

## Method

Each kunta takes the 2024 water mix of the utility running its main network, meaning the largest supplied volume among the utilities with drinking-water networks registered in the kunta.

**Mix:** own intake volumes by water type, plus water bought, followed through three rounds of resale, the same way as `build_fi.py`.

**Water types:** 1 is surface water and 2 groundwater. Type 3 is artificial groundwater, which counts as surface water. Types 4-6 have no published label, so they count as unknown and stay in the denominator. A kind above 50% wins. Confidence is `medium`, with "utility-level" in the notes.

**Espoo, Vantaa, Kauniainen:** HSY lists them as member cities, and HSY's 2024 mix is 99% surface water from Lake Päijänne. The HSY pages are JavaScript-rendered, so the quotes were read in a browser on 2026-12-22.

## Result

| | Kunta | People |
|---|---|---|
| `found` Surface water | 4 (Espoo, Vantaa, Kauniainen, Pirkkala) | |
| `found` Groundwater | 12 | |
| `found` total | 16 | 691,284 |
| `needs check` | 23 | |

**Recheck (2026-12-22):** every found row was recomputed from a fresh VEETI download by the script, and the HSY quotes were reopened in the browser.

## Still open

- **No 2024 volumes in VEETI:** Akaa, Jämijärvi, Savukoski, Hailuoto, Honkajoki and Pertunmaa. Hattula has no network registered in the kunta.
- **Åland:** 16 kunta. Ålands Vatten wasn't checked in the time box.

## Åland (2026-12-22)

All 16 Åland municipalities are now typed from the VASAM/Jomala table of Åland's larger waterworks (12.11.2024). The table gives each waterworks' source and its distribution area. `FI/apply_sources.py` refetches the PDF and asserts each quote.

| Waterworks (source) | Municipalities | Kind |
|---|---|---|
| Dalkarby (Dalkarby träsk, Markusbölefjärden, Långsjön; Ålands Vatten) | Mariehamn, Jomala, Finström, Lemland (medium); Lumparland, Hammarland, Geta, Eckerö (low) | Surface water |
| Bocknäs (Lavsböle träsk), Tjenan (Toböle träsk), Sundets (Borgsjön) | Saltvik, Sund (medium); Vårdö (low) | Surface water |
| Kökar (Oppsjön) | Kökar | Surface water |
| Brändö groundwater works | Brändö | Groundwater |
| Föglö (Baltic Sea) | Föglö | Desalinated seawater |
| Archipelago groundwater works | Kumlinge, Sottunga (low) | Groundwater |

Still open: Akaa, Hattula, Hailuoto, Savukoski, Pertunmaa, Honkajoki and Jämijärvi. None has a utility reporting 2024 volumes in VEETI.
