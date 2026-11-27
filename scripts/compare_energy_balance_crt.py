"""Compare fuel use in the BNS energy balance with CRT fuel combustion (1.A).

For each year covered by both sources the script sums balance rows (TJ) by CRT
category and fuel group, using data/metadata/energy_balance_crt_crosswalk.csv,
and sets them against fuel consumption reported in CRT Table1.A(a).

Only fuels are compared: electricity and heat columns of the balance are left
out. Gas is shown twice: as published in the balance (TJ) and recalculated
from the balance volume with the CRT conversion factor, because the two
sources use different calorific values.

The crosswalk is an author mapping; it is not taken from the NID.
"""

import csv
from collections import defaultdict
from pathlib import Path
import re
import sys

from inventory_versions import VERSIONS, selected_version


VERSION = selected_version("crt2026")
SUFFIX = VERSIONS[VERSION]["suffix"]
LAST_YEAR = VERSIONS[VERSION]["last_year"]
PROCESSED = Path("data/processed")
BALANCE = PROCESSED / "bns_energy_balance_2021_2025.csv"
COMBUSTION = PROCESSED / f"unfccc_energy_fuel_combustion_1990_{LAST_YEAR}{SUFFIX}.csv"
REFERENCE = PROCESSED / f"unfccc_energy_reference_approach_1990_{LAST_YEAR}{SUFFIX}.csv"
CROSSWALK = Path("data/metadata/energy_balance_crt_crosswalk.csv")
YEARS = [arg for arg in sys.argv[1:] if re.fullmatch(r"\d{4}", arg)] or ["2023", "2024"]
OUTPUT = PROCESSED / f"bns_energy_balance_vs_crt_fuel_combustion_{YEARS[0]}_{YEARS[-1]}{SUFFIX}.csv"
FUEL_GROUPS = ["Solid fuels", "Liquid fuels", "Gaseous fuels", "Biomass"]
COMPARED = [
    "1.A.1.a", "1.A.1.b", "1.A.1.c", "1.A.2.a", "1.A.2.b", "1.A.2.c", "1.A.2.d", "1.A.2.e", "1.A.2.f",
    "1.A.2.g", "1.A.3.a", "1.A.3.b", "1.A.3.c", "1.A.3.d", "1.A.3.e", "1.A.4.a", "1.A.4.b", "1.A.4.c", "1.A.5",
]


def read(path):
    with path.open(encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def balance_fuel_group(row):
    group, product = row["product_group"].lower(), row["product"].lower()
    if group.startswith("coal"):
        return "Solid fuels"
    if group.startswith("oil"):
        return "Liquid fuels"
    if group.startswith(("gas", "natural gas")):
        return "Gaseous fuels"
    if group.startswith("renewable") and any(word in product for word in ("biofuel", "charcoal", "ethanol", "wood")):
        return "Biomass"
    return None  # electricity, heat, totals


def crt_fuel_group(fuel):
    lowered = fuel.lower()
    for group in FUEL_GROUPS:
        if lowered.startswith(group.lower().split()[0]):
            return group
    if any(word in lowered for word in ("gasoline", "kerosene", "diesel", "oil", "petroleum", "liquid")):
        return "Liquid fuels"
    return None  # other fossil fuels, peat


crosswalk = read(CROSSWALK)
balance = [row for row in read(BALANCE) if row["row_level"] == "item" and row["value"]]
combustion = read(COMBUSTION)
gas_factor = {
    row["inventory_year"]: float(row["conversion_factor_tj_per_unit"])
    for row in read(REFERENCE)
    if row["fuel"] == "Natural gas (dry)" and row["conversion_factor_tj_per_unit"]
}

records = []
for year in YEARS:
    names = {}
    published = defaultdict(float)
    gas_volume = defaultdict(float)
    for row in balance:
        if row["balance_year"] != year or row["unit_basis"] == "ktoe":
            continue
        fuel_group = balance_fuel_group(row)
        if fuel_group is None:
            continue
        target = next(
            (entry for entry in crosswalk
             if entry["balance_section"] == row["section"]
             and re.search(entry["label_pattern"], row["flow_label"].lower())),
            None,
        )
        if target is None:
            continue
        key = (target["crt_category"], target["comparison_line"], fuel_group)
        names[key] = target["mapping_basis"]
        if row["unit_basis"] == "TJ":
            published[key] += float(row["value"])
        elif fuel_group == "Gaseous fuels":
            gas_volume[key] += float(row["value"])

    reported = defaultdict(float)
    for row in combustion:
        if row["inventory_year"] != year or row["category_code"] not in COMPARED or row["fuel"] == "Total":
            continue
        fuel_group = crt_fuel_group(row["fuel"])
        if fuel_group and row["consumption_tj"]:
            reported[(row["category_code"], fuel_group)] += float(row["consumption_tj"])
    labels = {row["category_code"]: row["category_label"] for row in combustion}

    lines = [(code, labels[code]) for code in COMPARED]
    lines += sorted({key[:2] for key in published if key[0] not in COMPARED})
    for code, line in lines:
        for fuel_group in FUEL_GROUPS:
            key = (code, line, fuel_group)
            if code in COMPARED:
                key = next((k for k in published if k[0] == code and k[2] == fuel_group), key)
            balance_tj = published.get(key, 0.0)
            adjusted = balance_tj
            if fuel_group == "Gaseous fuels":
                adjusted = gas_volume.get(key, 0.0) * gas_factor[year]
            crt_tj = reported.get((code, fuel_group), 0.0) if code in COMPARED else ""
            if not balance_tj and not crt_tj:
                continue
            difference = adjusted - crt_tj if crt_tj != "" else ""
            records.append({
                "year": year,
                "crt_category": code,
                "comparison_line": labels.get(code, line),
                "fuel_group": fuel_group,
                "balance_tj_published": round(balance_tj, 3),
                "balance_tj_gas_at_crt_factor": round(adjusted, 3),
                "crt_tj": round(crt_tj, 3) if crt_tj != "" else "",
                "difference_tj": round(difference, 3) if difference != "" else "",
                "difference_percent_of_crt": round(100 * difference / crt_tj, 2) if crt_tj else "",
                "crt_inventory": VERSIONS[VERSION]["source"],
                "mapping_basis": names.get(key, ""),
            })

with OUTPUT.open("w", encoding="utf-8", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=records[0].keys())
    writer.writeheader()
    writer.writerows(records)

print(f"Wrote {len(records)} records to {OUTPUT}")
