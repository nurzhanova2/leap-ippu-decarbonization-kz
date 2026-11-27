"""Extract the Energy sector (IPCC 1) from Kazakhstan CRT workbooks.

The script reads the unmodified country-year workbooks and writes four
long-form CSV files:

- emissions by category (Table1), with CO2-eq calculated from CO2, CH4 and
  N2O using AR5 GWP100 values (CH4 = 28, N2O = 265);
- fuel combustion by category and fuel (Table1.A(a) sheets 1-4 and Table1.D):
  consumption in TJ, implied emission factors and emissions;
- reference approach by fuel (Table1.A(b)) and non-energy use (Table1.A(d));
- fugitive emissions with activity data (Table1.B.1 and Table1.B.2).

Numeric cells are written as numbers. Cells that hold a notation key (NO, NE,
NA, IE, C) are left empty and listed in the column "notation_keys" as
"column=KEY", so that "not occurring" is not confused with a reported zero.

--inventory crt2025 (default) writes files without a suffix; --inventory
crt2026 writes files with the suffix _crt2026. CRF 2023 has a different
layout and is not read by this script.
"""

import csv
from pathlib import Path
import re

from inventory_versions import VERSIONS, crt_workbooks, selected_version, workbook_year


VERSION = selected_version()
LAST_YEAR = VERSIONS[VERSION]["last_year"]
SUFFIX = VERSIONS[VERSION]["suffix"]
OUT_DIR = Path("data/processed")
AR5_CH4_GWP = 28
AR5_N2O_GWP = 265

COMBUSTION_CODE = re.compile(r"^(1\.A(?:\.\d+)?(?:\.[a-z])?(?:\.[ivx]+)?)\.?\s+(.*)$")
MEMO_CODE = re.compile(r"^(1\.D\.\d+(?:\.[a-z])?)\.?\s*(.*)$")
TABLE1_CODE = re.compile(r"^(1\.[A-D](?:\.\d+)?(?:\.[a-z])?)\.?\s*(.*)$")
FUGITIVE_CODE = re.compile(
    r"^(1\.\s*B\.\s*[12](?:\.\s*[a-d])?(?:\.\s*[ivx]+)?(?:\.\s*\d+)?)\.?\s+(.*)$"
)
END_OF_TABLE = ("Note:", "Information item", "Documentation", "(1)")


def text(value):
    return re.sub(r"\s+", " ", str(value)).strip() if value is not None else ""


def cells(values, columns):
    """Split the named cells of a row into numbers and notation keys."""
    record, keys = {}, []
    for name, index in columns.items():
        value = values[index] if index < len(values) else None
        if isinstance(value, (int, float)):
            record[name] = float(value)
        else:
            record[name] = ""
            if text(value):
                keys.append(f"{name}={text(value)}")
    record["notation_keys"] = "; ".join(keys)
    return record


def base(name):
    return {
        "source": VERSIONS[VERSION]["source"],
        "submission_date": VERSIONS[VERSION]["submission_date"],
        "inventory_year": workbook_year(name),
    }


def clean_label(label):
    """Drop footnote markers such as "(12)" and "(please specify)"."""
    label = re.sub(r"\s*\((?:\d+(?:,\s*\d+)*|please specify)\)", "", label)
    return label.strip()


def emission_rows(name, book):
    columns = {"co2_kt": 2, "ch4_kt": 3, "n2o_kt": 4, "nox_kt": 5, "co_kt": 6, "nmvoc_kt": 7, "so2_kt": 8}
    rows = []
    for values in book["Table1"].iter_rows(values_only=True):
        label = text(values[1] if len(values) > 1 else None)
        if label == "Total Energy":
            code, short = "1", label
        elif match := TABLE1_CODE.match(label):
            code, short = match.group(1), clean_label(match.group(2))
        else:
            continue
        record = cells(values, columns)
        gases = [record["co2_kt"], record["ch4_kt"], record["n2o_kt"]]
        total = ""
        if any(value != "" for value in gases):
            co2, ch4, n2o = (value or 0.0 for value in gases)
            total = co2 + AR5_CH4_GWP * ch4 + AR5_N2O_GWP * n2o
        rows.append({
            **base(name),
            "category_code": code,
            "category_label": short,
            "memo_item": "yes" if code.startswith("1.D") else "no",
            "co2_ch4_n2o_kt_co2eq_ar5": total,
            **record,
            "total_method": "calculated_AR5_from_Table1_CO2_CH4_N2O",
            "source_table": "Table1",
        })
    return rows


def combustion_rows(name, book):
    sheets = {
        "Table1.A(a)s1": ({"consumption_tj": 2, "ief_co2_t_per_tj": 4, "ief_ch4_kg_per_tj": 5,
                           "ief_n2o_kg_per_tj": 6, "co2_kt": 7, "ch4_kt": 8, "n2o_kt": 9}, COMBUSTION_CODE),
        "Table1.D": ({"consumption_tj": 2, "ief_co2_t_per_tj": 3, "ief_ch4_kg_per_tj": 4,
                      "ief_n2o_kg_per_tj": 5, "co2_kt": 6, "ch4_kt": 7, "n2o_kt": 8}, MEMO_CODE),
    }
    for sheet in ("Table1.A(a)s2", "Table1.A(a)s3", "Table1.A(a)s4"):
        sheets[sheet] = sheets["Table1.A(a)s1"]
    rows = []
    for sheet, (columns, pattern) in sheets.items():
        code = label = None
        for values in book[sheet].iter_rows(min_row=10, values_only=True):
            cell = text(values[1] if len(values) > 1 else None)
            if not cell:
                continue
            if cell.startswith(END_OF_TABLE):
                break
            if match := pattern.match(cell):
                code, label, fuel = match.group(1), clean_label(match.group(2)), "Total"
            elif code is None:
                continue
            else:
                fuel = clean_label(cell)
            rows.append({
                **base(name),
                "category_code": code,
                "category_label": label,
                "fuel": fuel,
                **cells(values, columns),
                "source_table": sheet,
            })
    return rows


def reference_rows(name, book):
    supply = {"production": 5, "imports": 6, "exports": 7, "international_bunkers": 8, "stock_change": 9,
              "apparent_consumption": 10, "conversion_factor_tj_per_unit": 11, "apparent_consumption_tj": 13,
              "carbon_emission_factor_t_c_per_tj": 14, "carbon_content_kt_c": 15, "carbon_stored_kt_c": 16,
              "net_carbon_emissions_kt_c": 17, "fraction_oxidised": 18, "co2_kt": 19}
    non_energy = {"neu_fuel_quantity_tj": 4, "neu_carbon_factor_t_c_per_tj": 5, "neu_carbon_excluded_kt_c": 6,
                  "neu_co2_excluded_kt": 7, "neu_co2_reported_kt": 8}
    rows = []
    for sheet, columns in (("Table1.A(b)", supply), ("Table1.A(d)", non_energy)):
        group = ""
        for values in book[sheet].iter_rows(min_row=10, values_only=True):
            values = list(values) + [None] * 20
            first, fuel = text(values[1]), text(values[3])
            if first.startswith(END_OF_TABLE):
                break
            if first:
                group = clean_label(re.sub(r"\(\d+(?:,\d+)*\)", "", first))
            record = cells(values, columns)
            if not fuel and not any(record[key] != "" for key in columns):
                continue
            rows.append({
                **base(name),
                "fuel_group": group,
                "fuel": clean_label(fuel) if fuel else "Total",
                "unit": text(values[4]) if sheet == "Table1.A(b)" else "TJ",
                **{key: "" for key in list(supply) + list(non_energy)},
                **record,
                "reported_under": text(values[9]) if sheet == "Table1.A(d)" else "",
                "source_table": sheet,
            })
    return rows


def fugitive_rows(name, book):
    solid = {"activity_value": 2, "ief_ch4": 3, "ief_co2": 4, "ch4_kt": 5, "co2_kt": 6,
             "ch4_recovered_or_flared_kt": 7, "co2_recovered_or_flared_kt": 8}
    oil_gas = {"activity_value": 4, "ief_co2": 5, "ief_ch4": 6, "ief_n2o": 7, "co2_kt": 8, "ch4_kt": 9, "n2o_kt": 10}
    fields = ["activity_value", "ief_co2", "ief_ch4", "ief_n2o", "co2_kt", "ch4_kt", "n2o_kt",
              "ch4_recovered_or_flared_kt", "co2_recovered_or_flared_kt"]
    rows = []
    for sheet, columns in (("Table1.B.1", solid), ("Table1.B.2", oil_gas)):
        code = ""
        for values in book[sheet].iter_rows(min_row=10, values_only=True):
            values = list(values) + [None] * 12
            cell = text(values[1])
            if not cell:
                continue
            if cell.startswith(END_OF_TABLE):
                break
            if match := FUGITIVE_CODE.match(cell):
                code, label, row_level = match.group(1).replace(" ", ""), clean_label(match.group(2)), "category"
            else:
                label, row_level = clean_label(cell), "item_under_category"
            if sheet == "Table1.B.1":
                description, unit, ief_unit = "Amount of fuel produced", "Mt", "kg/t"
                if "number of mines" in label:
                    description, unit, ief_unit = "Abandoned underground mines", "number of mines", "kt/mine"
                elif row_level == "item_under_category":
                    description, unit, ief_unit = "Not stated in the table", "not stated", "not stated"
            else:
                description, unit, ief_unit = clean_label(text(values[2])), text(values[3]), "kg/unit"
            record = cells(values, columns)
            rows.append({
                **base(name),
                "category_code": code,
                "category_label": label,
                "row_level": row_level,
                "activity_description": description,
                "activity_unit": unit,
                "ief_unit": ief_unit,
                **{key: "" for key in fields},
                **record,
                "source_table": sheet,
            })
    return rows


OUTPUTS = {
    "unfccc_energy_emissions": emission_rows,
    "unfccc_energy_fuel_combustion": combustion_rows,
    "unfccc_energy_reference_approach": reference_rows,
    "unfccc_energy_fugitive": fugitive_rows,
}

records = {stem: [] for stem in OUTPUTS}
for name, book in crt_workbooks(VERSION):
    for stem, reader in OUTPUTS.items():
        records[stem].extend(reader(name, book))

OUT_DIR.mkdir(parents=True, exist_ok=True)
for stem, rows in records.items():
    output = OUT_DIR / f"{stem}_1990_{LAST_YEAR}{SUFFIX}.csv"
    fieldnames = [key for key in rows[0] if key != "notation_keys"] + ["notation_keys"]
    with output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} records to {output}")
