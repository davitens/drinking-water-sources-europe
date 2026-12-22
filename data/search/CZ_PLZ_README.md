# Czechia, Plzeňský kraj (CZ_PLZ): municipalities left at "time box", from the PRVK cards

Output: `data/search/CZ_PLZ.csv`, 89 municipalities (about 45,000 people), all `found` and `low`: 77 `Groundwater`
and 12 `Surface water`. In `CZ.csv` these 144 Plzeňský municipalities are `no source found` with the note
"not searched (time box)", because the first crawl never reached their web-app cards.

Build (the HTML pages are not committed):

```bash
# lists:   https://prvk.plzensky-kraj.cz/prvk/karty/prehled?id=<n> for the 15 ORP ids, saved as o<n>.html
# cards:   https://prvk.plzensky-kraj.cz/prvk/karty/nahled?id=<uuid>, saved as <uuid>.html
# systems: https://prvk.plzensky-kraj.cz/prvk/nadobecni-systemy/prehled (4 pages) as list*.html, and each
#          .../nadobecni-systemy/nahled?id=<uuid> as s_<uuid>.html
python data/search/CZ/read_plz_cards.py <lists> <cards> <systems>
```

## How the rows were read

- **Municipality cards.** The text read is "Popis stávajícího stavu" in C.2, typed with `CZ/classify_cards.kinds`.
  Sentences about farm or company supplies, holiday homes and wells out of service are dropped first. A card with no
  public supply is Groundwater (household wells).
- **Group systems.** A card that names a group system is replaced by the municipality's people connected on that
  system (2015), as listed on the group-system card.
  - The system's kind comes from its own "Základní informace o SV": only groundwater intakes means Groundwater; only
    river, reservoir or brook means Surface water.
  - SV Plzeňská aglomerace: "Zdrojem pitné vody pro SV je řeka Úhlava". Surface water.
  - SV Plzeň; Starý Plzenec - Blovice takes its water from ÚV Plzeň, so it gets the same kind.
  - Systems with both kinds stay untyped: SV Rokycany - Hrádek - Strašice (wells plus two brooks), SV Nýrsko -
    Domažlice - Holýšov and SV Tachov - Bor - Planá. So do systems whose card describes no source.
- **Weighting.** A kind needs more than 50% of the people connected, untyped parts counted.

## Merge warnings

- **Old system figures.** System membership and people connected are from 2015. Cards are the current web-app
  versions.
- **Utility-level rows.** Rows typed from a group system carry "utility-level" in `notes`.
- **Left open.** 55 of the 144 stay open: on mixed or undescribed systems, both kinds, ambiguous names, or with no
  card (Nicov, Nehodiv).

## Checks

- `validate_countries.py` (ALL) and `--require-leads CZ_PLZ`: OK.
- Recheck: the page each row cites was downloaded again, and every evidence quote was looked up in the fresh text (see
  the PR).
