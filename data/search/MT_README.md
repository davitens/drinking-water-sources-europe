# Malta (MT) — drinking-water source search

## Summary

- **Localities (GISCO LAU 2021):** 68 (`data/search/MT/municipalities.csv`), 516,100 people.
- **Status:** 54 `found` (481,537 people, 93%), 14 `needs check` (Gozo).
- **Found:** the 54 localities on the island of Malta, all `Desalinated seawater`, confidence `low`, utility-level. The notes start with `region-wide: WSC Annual Report 2023`.
- Built by `python data/search/MT/apply_sources.py`.

## Source

The Water Services Corporation (WSC) is the "sole and exclusive entity to acquire, produce, distribute, and sell water" (Annual Report 2023, financial statements). Its whole public network is one blended supply. The same report says:

- "13.1 million cubic metres, approximately 36% of the potable water production, was abstracted from groundwater, whereas 64% was produced from the four seawater RO plants";
- the RO plants "are the primary source of water production for the Maltese Islands".

This is a supplier statement applied to every locality the supplier serves (CONTRIBUTING, bulk supplier). That is why the confidence is `low`. It is not a share measured for each locality. In the past WSC ran eight or nine quality zones: some northern localities (Pembroke, Swieqi, San Ġwann) were fed directly from RO plants, and central Malta relied more on groundwater (Ta' Qali). The Ta' Qali–Pembroke tunnel now blends the water in central reservoirs.

All 54 rows quote the same three passages. On 2026-12-21 all three were matched in a freshly downloaded copy of the report.

## Still open (14 `needs check`, Gozo)

The 64% national figure includes Gozo's own Ħondoq RO plant (2021, 9,000 m³/day). Before that plant, Gozo's tap water was mostly groundwater polished at Ta' Ċenċ, with the rest piped from Ċirkewwa. No current split for Gozo was found. Possible sources for one:
- the WSC 2024 annual report, which is behind a Cloudflare check on parlament.mt;
- a WSC statement on Gozo production.
