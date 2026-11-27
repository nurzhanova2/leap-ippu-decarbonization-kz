"""Arrange one year of the BNS energy balance as base-year input for LEAP.

Reads data/processed/bns_energy_balance_2021_2025.csv and writes one long-form
CSV in which every balance row is placed in the LEAP structure it belongs to:

- Demand: final energy use by sector and fuel, and non-energy use;
- Transformation: fuel inputs, outputs and own use by process;
- Losses, Resources (production, imports, exports, stock change) and the
  statistical difference.

Balance products are mapped to model fuels with
data/metadata/leap_energy_fuel_mapping.csv. Each record carries the value in
TJ and, where the balance gives it, in physical units. The balance is used as
published: nothing is adjusted to the inventory.

Usage: python scripts/build_leap_energy_base_year.py [year]   (default 2024)
"""

import csv
from collections import defaultdict
from pathlib import Path
import re
import sys


YEAR = next((arg for arg in sys.argv[1:] if re.fullmatch(r"\d{4}", arg)), "2024")
BALANCE = Path("data/processed/bns_energy_balance_2021_2025.csv")
FUELS = Path("data/metadata/leap_energy_fuel_mapping.csv")
OUTPUT = Path(f"data/processed/leap_energy_base_year_{YEAR}.csv")

# section -> (LEAP module, branch group, flow)
STRUCTURE = {
    "final_energy_industry": ("Demand", "Industry", "final energy use"),
    "final_energy_transport": ("Demand", "Transport", "final energy use"),
    "final_energy_other": ("Demand", "Other sectors", "final energy use"),
    "non_energy_use": ("Demand", "Non-energy use", "non-energy use"),
    "transformation_input": ("Transformation", "", "input"),
    "transformation_output": ("Transformation", "", "output"),
    "energy_sector_own_use": ("Transformation", "", "own use"),
    "losses": ("Transformation", "Losses", "losses"),
    "supply": ("Resources", "", "supply"),
    "inter_product_transfers": ("Resources", "", "supply"),
    "statistical_difference": ("Statistical difference", "", "statistical difference"),
}
SUPPLY_FLOWS = [
    (r"^production", "Production"),
    (r"^imports?", "Imports"),
    (r"^exports?", "Exports"),
    (r"bunker", "International bunkers"),
    (r"^stock changes?", "Stock change"),
    (r"^total primary energy consumption", "Total primary energy consumption"),
    (r"^inter-product", "Inter-product transfers"),
]


def process_name(label):
    """Shorten a balance row label to a branch name."""
    label = re.sub(r"\s*-\s*(electricity generation|heat production)$", "", label)
    label = re.sub(r"\s*\((transformation|own use[^)]*|industry|other sectors)\)$", "", label)
    return label[0].upper() + label[1:]


with FUELS.open(encoding="utf-8") as handle:
    fuels = {row["balance_product"]: row for row in csv.DictReader(handle)}

first_difference_row = {}
values = defaultdict(lambda: {"tj": 0.0, "physical": 0.0, "unit": "", "rows": set()})
with BALANCE.open(encoding="utf-8") as handle:
    for row in csv.DictReader(handle):
        if row["balance_year"] != YEAR or row["unit_basis"] == "ktoe" or not row["value"]:
            continue
        if row["product"] == "Total" or row["section"] not in STRUCTURE:
            continue
        if row["flow_label"].lower().startswith("of which"):
            continue  # already included in the row above
        if row["product"] not in fuels:
            raise SystemExit(f"Balance product without a model fuel: {row['product']!r}")
        module, group, flow = STRUCTURE[row["section"]]
        is_total = row["row_level"] == "section_total"
        if module == "Resources":
            branch = next((name for pattern, name in SUPPLY_FLOWS if re.search(pattern, row["flow_label"].lower())), None)
            if branch is None:
                continue  # opening and closing stocks
            group, flow = branch, branch.lower()
            branch = ""
        elif module == "Statistical difference" or group == "Losses":
            if not is_total:
                continue
            branch = ""
        elif is_total:
            continue  # keep items only; totals are the sum of items
        else:
            branch = process_name(row["flow_label"])
            if module == "Transformation":
                group, branch = branch, ""
        fuel = fuels[row["product"]]
        if module == "Statistical difference":
            # the balance prints this row twice (after supply and at the end)
            if first_difference_row.setdefault(row["unit_basis"], row["source_row"]) != row["source_row"]:
                continue
        key = (module, group, branch, flow, fuel["model_fuel"], fuel["fuel_group"])
        entry = values[key]
        if row["unit_basis"] == "TJ":
            entry["tj"] += float(row["value"])
            entry["rows"].add(row["source_row"])
        else:
            entry["physical"] += float(row["value"])
            entry["unit"] = row["unit"]

records = []
for (module, group, branch, flow, fuel, fuel_group), entry in sorted(values.items()):
    records.append({
        "balance_year": YEAR,
        "leap_module": module,
        "branch_group": group,
        "branch": branch,
        "flow": flow,
        "model_fuel": fuel,
        "fuel_group": fuel_group,
        "value_tj": round(entry["tj"], 3),
        "value_physical": round(entry["physical"], 3) if entry["unit"] else "",
        "physical_unit": entry["unit"],
        "source": "BNS fuel and energy balance, sheets 1 and 2",
        "source_rows_sheet_2": "; ".join(sorted(entry["rows"], key=int)),
    })

with OUTPUT.open("w", encoding="utf-8", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=records[0].keys())
    writer.writeheader()
    writer.writerows(records)

print(f"Wrote {len(records)} records to {OUTPUT}")
