"""Extract the fuel and energy balance of Kazakhstan (BNS) into a long-form CSV.

Reads the unmodified English editions of the annual publication "Fuel and
energy balance of the Republic of Kazakhstan" (sheets 1, 2 and 3: physical
units, terajoules, thousand tonnes of oil equivalent) for the years published
as .xlsx workbooks (2021 onwards).

The row order and the wording of row labels change between editions, so rows
are located by their labels, not by position. Each record keeps the original
label and gets a section (supply, transformation input, transformation output,
energy-sector own use, final energy use by sector, non-energy use). Labels are
not harmonised across editions; that belongs in a crosswalk.

Cells with "-" (no case) and empty cells are skipped. Other symbols, such as
"X" (confidential) and "..." (no data), are written to the column "symbol".
In sheet 1 the unit is part of the column header; it is moved to the column
"unit" so that product names are the same in all three sheets.
"""

import csv
from pathlib import Path
import re

from openpyxl import load_workbook


SOURCE_DIR = Path("data/raw/bns/energy_balance")
OUTPUT = Path("data/processed/bns_energy_balance_{first}_{last}.csv")
SHEETS = {"1": "physical units", "2": "TJ", "3": "ktoe"}

# (pattern on the lower-case label, section, is the row the section total?)
SECTION_RULES = [
    (r"^1\.", "supply", None),
    (r"^2\.", "transformation", None),
    (r"^3\.", "final_consumption", None),
    (r"^transformation sector - (login|inputs)", "transformation_input", True),
    (r"(- exit|- outputs)", "transformation_output", True),
    (r"^consumption in (the )?energy sector", "energy_sector_own_use", True),
    (r"^losses during", "losses", True),
    (r"^available for final consumption", "available_for_final_consumption", True),
    (r"^final (energy consumption|consumption for energy purposes)", "final_energy", True),
    (r"^industry sector", "final_energy_industry", True),
    (r"^transport sector", "final_energy_transport", True),
    (r"^other( sectors)?$", "final_energy_other", True),
    (r"^final (non-energy consumption|consumption for non-energy purposes)", "non_energy_use", True),
    (r"^statist", "statistical_difference", True),
    (r"^inter-product transfers", "inter_product_transfers", True),
]


def text(value):
    return re.sub(r"\s+", " ", str(value)).strip() if value is not None else ""


def product_name(label):
    """Drop footnote markers such as "1)" at the end of a column header."""
    return re.sub(r"\s*\d\)\s*(?=,|$)", "", label).strip()


def split_unit(label):
    """Split "Motor gasoline, thousand tons" into the product and its unit."""
    match = re.match(r"^(.*?),?\s*((?:thous\w*\.?\s*tons?|million cubi[ck] meters(?: m)?|million kWh|GWh|TJ|thousand Gcal)\s*)$", label)
    if match and match.group(1):
        return match.group(1).strip(), match.group(2).strip()
    return label, ""


def section_of(label):
    lowered = label.lower()
    for pattern, section, is_total in SECTION_RULES:
        if re.search(pattern, lowered):
            return section, is_total
    return None, False


def balance_rows(path, year):
    book = load_workbook(path, read_only=True, data_only=True)
    records = []
    for sheet, unit_basis in SHEETS.items():
        rows = list(book[sheet].iter_rows(values_only=True))
        start = next(i for i, row in enumerate(rows) if text(row[0]).startswith("1."))
        groups, products = rows[start - 3], rows[start - 2]
        columns, group = {}, ""
        for index in range(1, max(len(groups), len(products))):
            group = text(groups[index] if index < len(groups) else None) or group
            product = text(products[index] if index < len(products) else None)
            if group or product:
                name, unit = split_unit(product_name(product or group))
                columns[index] = (split_unit(product_name(group))[0], name, unit if sheet == "1" else unit_basis)
        section = None
        for number, row in enumerate(rows[start:], start=start + 1):
            label = text(row[0])
            if not label:
                continue
            if re.match(r"^\d\)", label):
                break
            new_section, is_total = section_of(label)
            if new_section:
                section = new_section
            if is_total is None:
                continue
            for index, (group, product, unit) in columns.items():
                value = row[index] if index < len(row) else None
                if value is None or text(value) in ("", "-"):
                    continue
                numeric = isinstance(value, (int, float))
                if not numeric and not re.fullmatch(r"[XxХх]|\.{3}|…|0[.,]0", text(value)):
                    continue  # signatures and notes below the table
                records.append({
                    "source": "BNS fuel and energy balance",
                    "balance_year": year,
                    "unit_basis": unit_basis,
                    "section": section,
                    "row_level": "section_total" if is_total else "item",
                    "flow_label": label,
                    "product_group": group,
                    "product": product,
                    "unit": unit,
                    "value": float(value) if numeric else "",
                    "symbol": "" if numeric else text(value),
                    "source_file": path.name,
                    "source_sheet": sheet,
                    "source_row": number,
                })
    return records


records, years = [], []
for workbook in sorted(SOURCE_DIR.glob("bns_energy_balance_*_en.xlsx")):
    year = re.search(r"_(\d{4})_en", workbook.name).group(1)
    years.append(year)
    records.extend(balance_rows(workbook, year))

output = Path(str(OUTPUT).format(first=years[0], last=years[-1]))
output.parent.mkdir(parents=True, exist_ok=True)
with output.open("w", encoding="utf-8", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=records[0].keys())
    writer.writeheader()
    writer.writerows(records)

print(f"Wrote {len(records)} records for {', '.join(years)} to {output}")
