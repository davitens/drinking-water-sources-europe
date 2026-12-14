#!/usr/bin/env python3
"""Derive the per-zone source mixes used in round 3 of build_gb.py's ZONES dict.

    python data/search/GB_WRZ/wrz3_sources.py [cache-dir]

Documents (all opened for this pass):

- Affinity Water, WRMP24 planning tables ("Water Resources Planning Tables 2024", signed
  18 Oct 2024), sheet "1. Base Year Licences":
  https://affinitywater.uk.engagementhq.com/4398/widgets/107738/documents/104533
  Table 1a (individual licences) and Table 1b (grouped licences) give, per licence,
  "Source type" (GW / SW:river / SW:reservoir) and "DYAA deployable output (Ml/d)".
  For a group, only the child rows ("Input (item in group)") carry the per-source type;
  the group row's own "GW"/"SW" label is not a source type, so it is skipped here.
  Result: AFWMS1, AFWCN2, AFWLE3, AFWST5 are 100% GW own sources; AFWPN4 is 87% SW
  (Iver, 225.0 Ml/d); AFWWY6 is 87% SW (Chertsey/Egham/Walton river sources).

- Anglian Water, WRMP24 data tables, sheet "1. Base Year Licences":
  https://www.anglianwater.co.uk/siteassets/household/corporate/wrmp24/wrmp24-data-tables.xlsx
  Used only to count the named sources and their "Source type". The DYAA DO is written
  once per zone ("See above" on the following rows), so it cannot weight the sources;
  the per-zone WRZ summaries are used for AWSLNC and AWSNTB instead. Note the table's
  source-type labels are not always right (Rutland Water is labelled GW), so it is only
  used where every source in the zone has the same label (AWSHPL).

- South West Water, dWRMP24 Appendix 1: Supply Forecasting, section 3.6 and Table 6:
  https://www.southwestwater.co.uk/siteassets/documents/about-us/wrmp/revised-wrmp/
  sww-dwrmp24-appendix-1-supply-forecast.pdf
  Table 6 separates the desalination-only deployable output from the total, which gives
  the desalination/groundwater split for the Isles of Scilly.

Nothing is downloaded into the repository; pass the directory holding the three documents
(default /tmp/opencode/pdfs).
"""
import collections
import re
import sys
from pathlib import Path

import openpyxl

CACHE = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/opencode/pdfs")


def base_year_licences(path, zones):
    """Sum DYAA deployable output by source type, per zone, from sheet '1. Base Year Licences'."""
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = wb["1. Base Year Licences"]
    rows = list(ws.iter_rows(values_only=True))

    # Section boundaries: 'Table 1a: ...' to the row before the next 'Table 1...'.
    sections, current = {}, None
    for i, row in enumerate(rows, 1):
        title = row[1]
        if isinstance(title, str) and title.startswith("Table 1"):
            current = title.split(":")[0]
            sections[current] = [i, None]
        elif current:
            sections[current][1] = i

    totals = collections.defaultdict(lambda: collections.defaultdict(float))
    sources = collections.defaultdict(list)
    for name in ("Table 1a", "Table 1b"):
        first, last = sections[name]
        for row in rows[first:last - 1]:
            derivation, source_type, wrz, do, label = row[2], row[5], row[6], row[7], row[4]
            if not (isinstance(wrz, str) and isinstance(source_type, str)
                    and isinstance(do, (int, float))):
                continue
            if derivation == "Group":          # group total, not a source type
                continue
            wrz = wrz.strip()
            totals[wrz][source_type.strip()] += do
            sources[wrz].append((label, source_type.strip(), do))

    for zone in zones:
        by_type = totals[zone]
        total = sum(by_type.values())
        print(f"{zone}: " + ", ".join(f"{k} {v:.1f}" for k, v in sorted(by_type.items()))
              + f" Ml/d (total {total:.1f}, GW {100 * by_type.get('GW', 0) / total:.1f}%)")
        for label, source_type, do in sorted(sources[zone], key=lambda s: -s[2])[:5]:
            print(f"    {label or '(unnamed)'}: {source_type} {do:.2f}")
    return totals


def anglian_source_counts(path, zones):
    """Count named sources per zone and source type (DYAA DO is only on the first row)."""
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = wb["1. Base Year Licences"]
    counts = collections.defaultdict(collections.Counter)
    licensed = collections.defaultdict(lambda: collections.defaultdict(float))
    for row in ws.iter_rows(values_only=True):
        wrz, source_type, quantity = row[6], row[5], row[9]
        if isinstance(wrz, str) and isinstance(source_type, str):
            counts[wrz.strip()][source_type.strip()] += 1
            if isinstance(quantity, (int, float)):
                licensed[wrz.strip()][source_type.strip()] += quantity
    for zone in zones:
        print(f"{zone}: " + ", ".join(f"{k} {v}" for k, v in sorted(counts[zone].items()))
              + " sources; annual licensed quantity "
              + ", ".join(f"{k} {v:.1f}" for k, v in sorted(licensed[zone].items())) + " Ml/d")


def scilly_split(path):
    """Read the desalination-only and total DYAA deployable output from Table 6."""
    text = path.read_text(errors="replace")
    total = re.search(r"DYAA\s+ADO\s+ADO\s+([\d.]+)", text)
    no_gw = re.search(r"DYAA No Groundwater\s+ADO\s+None\s+([\d.]+)", text)
    if not (total and no_gw):
        print("Scilly: Table 6 not found")
        return
    t, d = float(total.group(1)), float(no_gw.group(1))
    print(f"SWWIOS: desalination-only {d:.2f} of {t:.2f} Ml/d DYAA = {100 * d / t:.0f}% desalination, "
          f"{100 * (t - d) / t:.0f}% groundwater")


if __name__ == "__main__":
    print("Affinity Water WRMP24 planning tables:")
    base_year_licences(CACHE / "affinity_tables.xlsx",
                       ["AFWMS1", "AFWCN2", "AFWLE3", "AFWPN4", "AFWST5", "AFWWY6"])
    print("\nAnglian Water WRMP24 data tables:")
    anglian_source_counts(CACHE / "aw_tables.xlsx", ["AWSLNC", "AWSNTB", "AWSHPL", "AWSSHB"])
    print("\nSouth West Water dWRMP24 Appendix 1:")
    scilly_split(CACHE / "sww_app1.txt")
