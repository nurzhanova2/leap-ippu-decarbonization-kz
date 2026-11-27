"""Build the branch plan of the energy part of the LEAP model for one base year.

The plan lists every data-holding branch to be created in LEAP, with its
base-year value and emission factors:

- Demand: fuel use by inventory category and fuel from CRT Table1.A(a), so
  that base-year combustion emissions equal the inventory; electricity and
  heat use by the same categories from the BNS energy balance;
- Transformation: electricity generation and heat production (CRT 1.A.1.a
  fuel input, balance output) and network losses;
- Non Energy: fugitive emissions (CRT 1.B) as effect loadings, in the same
  form as the existing IPPU branches.

Fuel of thermal plants is split between electricity and heat in proportion to
their output (energy-content allocation), so both modules have the same
efficiency. Thermal output is split between fuels in proportion to fuel input.
These are modelling assumptions, not source data.

Usage: python scripts/build_leap_energy_branch_plan.py [year] --inventory crt2026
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
YEAR = next((arg for arg in sys.argv[1:] if re.fullmatch(r"\d{4}", arg)), "2024")
PROCESSED = Path("data/processed")
COMBUSTION = PROCESSED / f"unfccc_energy_fuel_combustion_1990_{LAST_YEAR}{SUFFIX}.csv"
FUGITIVE = PROCESSED / f"unfccc_energy_fugitive_1990_{LAST_YEAR}{SUFFIX}.csv"
BASE_YEAR = PROCESSED / f"leap_energy_base_year_{YEAR}.csv"
CROSSWALK = Path("data/metadata/energy_balance_crt_crosswalk.csv")
OUTPUT = PROCESSED / f"leap_energy_branch_plan_{YEAR}{SUFFIX}.csv"

DEMAND = {  # CRT category -> (sector, subsector)
    "1.A.1.b": ("Energy industries own use", "Petroleum refining"),
    "1.A.1.c": ("Energy industries own use", "Solid fuels and other energy industries"),
    "1.A.2.a": ("Industry", "Iron and steel"),
    "1.A.2.b": ("Industry", "Non-ferrous metals"),
    "1.A.2.c": ("Industry", "Chemicals"),
    "1.A.2.d": ("Industry", "Pulp, paper and print"),
    "1.A.2.e": ("Industry", "Food, beverages and tobacco"),
    "1.A.2.f": ("Industry", "Non-metallic minerals"),
    "1.A.2.g": ("Industry", "Other industry"),
    "1.A.3.a": ("Transport", "Domestic aviation"),
    "1.A.3.b": ("Transport", "Road"),
    "1.A.3.c": ("Transport", "Rail"),
    "1.A.3.d": ("Transport", "Domestic navigation"),
    "1.A.3.e": ("Transport", "Pipelines and other"),
    "1.A.4.a": ("Other sectors", "Commercial and public services"),
    "1.A.4.b": ("Other sectors", "Residential"),
    "1.A.4.c": ("Other sectors", "Agriculture, forestry and fishing"),
    "1.A.5": ("Other sectors", "Not specified"),
}
FUEL_NAMES = {
    "Solid fuels": "Coal", "Liquid fuels": "Oil products", "Gaseous fuels": "Natural gas", "Biomass": "Biomass",
    "Other fossil fuels": "Other fossil fuels", "Gasoline": "Gasoline", "Diesel oil": "Diesel",
    "Gas/diesel oil": "Diesel", "Liquefied petroleum gases (LPG)": "LPG", "Jet kerosene": "Jet kerosene",
    "Aviation gasoline": "Aviation gasoline", "Residual fuel oil": "Residual fuel oil",
}
FUGITIVE_BRANCHES = [  # (branch, CRT codes summed, driver)
    ("Coal mining underground", ["1.B.1.a.i"], "underground coal production"),
    ("Coal mining surface", ["1.B.1.a.ii"], "surface coal production"),
    ("Solid fuel transformation and other", ["1.B.1.b", "1.B.1.c"], "coke production"),
    ("Oil", ["1.B.2.a"], "crude oil production"),
    ("Natural gas", ["1.B.2.b"], "natural gas production"),
    ("Venting", ["1.B.2.c.i"], "crude oil production"),
    ("Flaring", ["1.B.2.c.ii"], "crude oil production"),
]
GWP = {"co2": 1, "ch4": 28, "n2o": 265}


def read(path):
    with path.open(encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def number(value):
    return float(value) if value not in ("", None) else 0.0


plan = []


def add(tree, path, branch_type, fuel, variable, value, unit, crt="", factors=("", "", ""), source="", note=""):
    plan.append({
        "base_year": YEAR, "leap_tree": tree, "branch_path": path, "branch_type": branch_type, "fuel": fuel,
        "variable": variable, "value": round(value, 4) if isinstance(value, float) else value, "unit": unit,
        "crt_category": crt, "co2_t_per_tj": factors[0], "ch4_kg_per_tj": factors[1], "n2o_kg_per_tj": factors[2],
        "source": source, "note": note,
        "minor": "yes" if variable == "Final Energy Intensity" and isinstance(value, float) and value < 100 else "",
    })


# ---- Demand: fuels from the inventory ---------------------------------------
combustion = [row for row in read(COMBUSTION) if row["inventory_year"] == YEAR]
check = defaultdict(float)
plants = {}
for row in combustion:
    code, fuel = row["category_code"], row["fuel"]
    tj = number(row["consumption_tj"])
    if fuel == "Total" or not tj or fuel not in FUEL_NAMES:
        continue
    biogenic = fuel == "Biomass"
    factors = (
        "biogenic, memo item" if biogenic else round(number(row["ief_co2_t_per_tj"]), 4),
        round(number(row["ief_ch4_kg_per_tj"]), 4),
        round(number(row["ief_n2o_kg_per_tj"]), 4),
    )
    if code == "1.A.1.a":
        plants[FUEL_NAMES[fuel]] = (tj, factors)
    elif code in DEMAND:
        sector, subsector = DEMAND[code]
        name = "Diesel" if (code, fuel) == ("1.A.3.c", "Liquid fuels") else FUEL_NAMES[fuel]
        add("Demand", f"Demand\\{sector}\\{subsector}\\{name}", "technology", name,
            "Final Energy Intensity", tj, "TJ per unit of activity index", code, factors,
            f"{VERSIONS[VERSION]['source']}, {row['source_table']}",
            "Reported as liquid fuels; named diesel here (assumption consistent with its CO2 factor)"
            if name != FUEL_NAMES[fuel] else "Activity index of the subsector is 1 in the base year")
    else:
        continue
    check["co2"] += 0.0 if biogenic else number(row["co2_kt"])
    check["ch4"] += number(row["ch4_kt"])
    check["n2o"] += number(row["n2o_kt"])

# ---- Demand: electricity and heat from the balance ---------------------------
base = read(BASE_YEAR)
crosswalk = read(CROSSWALK)
sections = {"final energy use": ("final_energy_industry", "final_energy_transport", "final_energy_other"),
            "own use": ("energy_sector_own_use",)}
group_section = {"Industry": "final_energy_industry", "Transport": "final_energy_transport",
                 "Other sectors": "final_energy_other"}
carriers = defaultdict(float)
plant_own_use = defaultdict(float)
unallocated = defaultdict(float)
for row in base:
    if row["model_fuel"] not in ("Electricity", "Heat") or row["flow"] not in sections:
        continue
    if row["flow"] == "final energy use":
        section, label = group_section[row["branch_group"]], row["branch"]
    else:
        section, label = "energy_sector_own_use", row["branch_group"]
    target = next((entry["crt_category"] for entry in crosswalk
                   if entry["balance_section"] == section and re.search(entry["label_pattern"], label.lower())), None)
    if target in DEMAND:
        carriers[(target, row["model_fuel"])] += number(row["value_tj"])
    elif target == "1.A.1.a":
        plant_own_use[row["model_fuel"]] += number(row["value_tj"])
    else:
        unallocated[row["model_fuel"]] += number(row["value_tj"])
for (code, carrier), tj in sorted(carriers.items()):
    if tj:
        sector, subsector = DEMAND[code]
        add("Demand", f"Demand\\{sector}\\{subsector}\\{carrier}", "technology", carrier, "Final Energy Intensity", tj,
            "TJ per unit of activity index", code, source="BNS fuel and energy balance, sheet 2",
            note="No direct emissions; mapped to the inventory category with the author crosswalk")
for carrier, tj in plant_own_use.items():
    add("Demand", f"Demand\\Energy industries own use\\Power and heat plants\\{carrier}", "technology", carrier,
        "Final Energy Intensity", tj, "TJ per unit of activity index", "1.A.1.a",
        source="BNS fuel and energy balance, sheet 2", note="Own use of power and heat plants")
for subsector in sorted({path for path in {row["branch_path"].rsplit("\\", 1)[0] for row in plan}}):
    add("Demand", subsector, "category", "", "Activity Level", 1.0, "index (base year = 1)",
        note="Replace with a driver in scenarios")

# ---- Transformation -----------------------------------------------------------
def total(flow, fuel, groups=None):
    return sum(number(row["value_tj"]) for row in base
               if row["flow"] == flow and row["model_fuel"] == fuel and row["leap_module"] != "Demand"
               and (groups is None or any(word in row["branch_group"].lower() for word in groups)))


producers = ("plants", "boiler")
electricity = total("output", "Electricity", producers)
heat = total("output", "Heat", producers)
renewable = {name: sum(number(row["value_tj"]) for row in base if row["flow"] == "input" and row["model_fuel"] == name)
             for name in ("Hydro", "Wind", "Solar", "Biogas")}
thermal_electricity = electricity - sum(renewable.values())
fuel_input = sum(tj for tj, _ in plants.values())
efficiency = (thermal_electricity + heat) / fuel_input
module_output = {"Electricity": electricity, "Heat": heat}
for module, output, carrier in (("Electricity generation", thermal_electricity, "Electricity"),
                                ("Heat production", heat, "Heat")):
    for fuel, (tj, factors) in plants.items():
        share = tj / fuel_input
        path = f"Transformation\\{module}\\Processes\\{fuel}"
        add("Transformation", path, "process", fuel, "Historical Production", output * share, "TJ", "1.A.1.a", factors,
            f"{VERSIONS[VERSION]['source']}, Table1.A(a)s1; BNS fuel and energy balance, sheet 2",
            "Thermal output split between fuels by fuel input")
        add("Transformation", path, "process", fuel, "Efficiency", 100 * efficiency, "percent", "1.A.1.a",
            note="(thermal electricity + heat) / fuel input of 1.A.1.a; the same for both modules")
        add("Transformation", path, "process", fuel, "Process Share", 100 * output * share / module_output[carrier],
            "percent of module output")
        add("Transformation", path, "process", fuel, "Feedstock fuel use (check)", output * share / efficiency, "TJ",
            "1.A.1.a", note="Fuel attributed to this module; both modules together equal the inventory")
for name, tj in renewable.items():
    if tj:
        path = f"Transformation\\Electricity generation\\Processes\\{name}"
        add("Transformation", path, "process", name, "Historical Production", tj, "TJ",
            source="BNS fuel and energy balance, sheet 2")
        add("Transformation", path, "process", name, "Process Share", 100 * tj / electricity, "percent of module output")
        add("Transformation", path, "process", name, "Efficiency", 100.0, "percent")
net_imports = total("imports", "Electricity") + total("exports", "Electricity")
for carrier, output, extra in (("Electricity", electricity, net_imports), ("Heat", heat, 0.0)):
    losses = total("losses", carrier)
    add("Transformation", f"Transformation\\Transmission and distribution\\Processes\\{carrier}", "process", carrier,
        "Losses", 100 * losses / (output + extra), "percent of supply", source="BNS fuel and energy balance, sheet 2",
        note=f"Losses {losses:.0f} TJ; supply {output + extra:.0f} TJ (output plus net imports)")
add("Resources", "Resources\\Secondary\\Electricity", "resource", "Electricity", "Net imports", net_imports, "TJ",
    source="BNS fuel and energy balance, sheet 2")
for carrier, tj in unallocated.items():
    add("Demand", f"(not placed) own use not allocated to an inventory category\\{carrier}", "note", carrier,
        "Final energy use", tj, "TJ", source="BNS fuel and energy balance, sheet 2",
        note="Kept out of the model unless a branch is added for it")

# ---- Non Energy: fugitive emissions ------------------------------------------
fugitive = [row for row in read(FUGITIVE) if row["inventory_year"] == YEAR and row["row_level"] == "category"]
fugitive_total = defaultdict(float)
for branch, codes, driver in FUGITIVE_BRANCHES:
    for gas, label, unit, scale in (("co2", "Carbon Dioxide", "Metric Tonne", 1000.0),
                                    ("ch4", "Methane", "Kilogramme", 1_000_000.0),
                                    ("n2o", "Nitrous Oxide", "Kilogramme", 1_000_000.0)):
        kt = sum(number(row[f"{gas}_kt"]) for row in fugitive if row["category_code"] in codes)
        fugitive_total[gas] += kt
        if kt:
            add("Non Energy", f"Non Energy\\Fugitive\\{branch}\\{label}", "effect", "", "Non Energy Effect Loading",
                kt * scale, unit, "; ".join(codes), source=f"{VERSIONS[VERSION]['source']}, Table1.B.1 and Table1.B.2",
                note=f"{kt * GWP[gas]:.1f} kt CO2eq (AR5); scenario driver: {driver}")

with OUTPUT.open("w", encoding="utf-8", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=plan[0].keys())
    writer.writeheader()
    writer.writerows(plan)

co2eq = lambda gases: sum(gases[gas] * GWP[gas] for gas in GWP)
print(f"Wrote {len(plan)} records to {OUTPUT}")
print(f"Combustion covered: {co2eq(check):.1f} kt CO2eq; fugitive covered: {co2eq(fugitive_total):.1f} kt CO2eq")
print(f"Thermal electricity {thermal_electricity:.0f} TJ, heat {heat:.0f} TJ, fuel {fuel_input:.0f} TJ, efficiency {100 * efficiency:.2f}%")
