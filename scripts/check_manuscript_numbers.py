"""Check the numbers, tables, figures and references of the manuscript and talk.

Documents: docs/manuscript_full_en.md and _ru.md, docs/presentation_speaker_script_en.md
and presentation_speaker_script.md.

Checks:
1. Numbers in the text: every number is found in the CSV files that the section
   is built from (SECTIONS and GROUPS), in a value derived from them (DERIVED),
   or in a documented list of values from other sources (EXTERNAL, with page);
   integers up to 20 are treated as counts. Unmatched numbers are reported.
2. Rows of Tables 1, 3, 4, 5, 8, 9, 10 and 13: all numbers of a row must match one
   CSV record together (row-level check).
3. Key claims: values computed from the CSV files, rounded as in the text, must
   appear in both language versions (KEY CLAIMS).
4. RU/EN parity: the same multiset of numbers in both language versions.
5. Tables and figures: captions numbered 1..n, every caption referred to in the
   text, every reference pointing to a caption, every figure file present.
6. References: every reference-list entry is cited in the text and matches an
   entry of docs/references.bib (DOI, URL or title); in-text author-year
   citations of listed authors have a matching year.

Numbers that are not data are removed before matching: years 1960-2100, IPCC
category codes, section, table, figure and page numbers, gas formulas (CO2,
AR5), versions, URLs and code spans.

Limitation: check 1 compares a number with a pool of values, so a wrong number
that happens to equal another value of the same files passes. Checks 2 and 3
are exact for the values they cover.

Run from the repository root:
    python scripts/check_manuscript_numbers.py
The exit code is 1 if any check fails.
"""

from __future__ import annotations

import csv
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

PROCESSED = Path("data/processed")
METADATA = Path("data/metadata")
BIB = Path("docs/references.bib")
DOCS = {
    "manuscript": (Path("docs/manuscript_full_en.md"), Path("docs/manuscript_full_ru.md")),
    "speaker script": (Path("docs/presentation_speaker_script_en.md"), Path("docs/presentation_speaker_script.md")),
}
GWP = {"CO2": 1.0, "CH4": 28.0, "N2O": 265.0}

# Values not in the CSV files, with their source (page of NID or literature).
EXTERNAL = {
    0.477: "IPCC 2006 dolomite factor, t CO2/t (NID 2025, p. 167)",
    0.44: "IPCC 2006 limestone / ceramics factor, t CO2/t (NID 2025, p. 167; NID 2026, p. 200)",
    8653.5: "limestone and dolomite total 2023, kt (NID 2026, Table 4.7, p. 205)",
    8857.2: "limestone and dolomite total 2024, kt (NID 2026, Table 4.7, p. 205)",
    0.519: "implied factor 2023 = CRT 2026 CO2 / NID 2026 activity",
    0.499: "implied factor 2024 = CRT 2026 CO2 / NID 2026 activity",
    8471.4: "clinker 2024 used in CRT 2026, kt (NID 2026, p. 191)",
    8106.3: "clinker 2024 in the BNS bulletin of January 2025, kt",
    12.3127: "Portland cement 2021, Mt (BNS; also in bns_vs_crt_2025 CSV in tonnes)",
    78.7: "flat-glass CO2 2024, kt (NID 2026, pp. 197-198)",
    1430.0: "HFC-134a GWP100, AR4 (Forster et al., 2007, Table 2.14, p. 212)",
    1300.0: "HFC-134a GWP100, AR5 (Myhre et al., 2013, Table 8.7, p. 714)",
    25.0: "CH4 GWP100, AR4",
    298.0: "N2O GWP100, AR4",
    22800.0: "SF6 GWP100, AR4",
    28.0: "CH4 GWP100, AR5",
    265.0: "N2O GWP100, AR5",
    15.0: "NDC unconditional target, % (Government of the Republic of Kazakhstan, 2023, p. 4)",
    6.0: "cement share of global CO2, % (Kermeli et al., 2019, p. 964)",
    10.0: "CCS not expected within 10-15 years (Holtz et al., 2025, p. 37)",
    85.0: "lime split 85/15 (NID 2025, p. 160)",
    3.5: "nitric acid plant pressure, atm (NID 2025, p. 175)",
}


# --------------------------------------------------------------------------
# Pool of values from CSV files
# --------------------------------------------------------------------------

def read_csv(path):
    with path.open(encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def to_float(text):
    try:
        value = float(text)
    except (TypeError, ValueError):
        return None
    return value if math.isfinite(value) else None


# CSV files by topic and the unit conversions applied to them
# (t -> kt: 1e-3, t -> kg: 1e3, t -> Mt: 1e-6).
GROUPS = {
    "historical": [("ippu_historical_summary_1990_2024_crt2026.csv", (1,)),
                   ("ippu_category_shares_1990_2024_crt2026.csv", (1,)),
                   ("ippu_historical_summary_1990_2023.csv", (1,))],
    "cycles": [("crt_2025_vs_crt_2026_total_ippu_comparison_1990_2023_crt2026.csv", (1,)),
               ("inventory_submissions_ippu_comparison_1990_2021_crt2026.csv", (1,))],
    "recalculations": [("crt_2025_vs_crt_2026_ippu_comparison_1990_2023_crt2026.csv", (1,)),
                       ("crt_ippu_subcategory_emissions_1990_2023_crt2025.csv", (1,)),
                       ("crt_ippu_subcategory_emissions_1990_2024_crt2026.csv", (1,))],
    "boundary": [("leap_scenario_parameters_crt2026.csv", (1, 1e-3, 1e3)),
                 ("leap_scenario_parameters.csv", (1, 1e-3)),
                 ("unfccc_ippu_emissions_1990_2024_crt2026.csv", (1,))],
    "carbonates": [("crt_2a4_subcategories_1990_2024_crt2026.csv", (1,)),
                   ("leap_2a4_variants.csv", (1,))],
    "statistics": [("ippu_process_comparability_2021.csv", (1, 1e-6)),
                   ("bns_vs_crt_2025_activity_comparison_2021.csv", (1, 1e-6)),
                   ("bns_activity_index_2024.csv", (1,)),
                   ("bns_index_2024_check_crt2026.csv", (1,))],
    "scenarios": [("leap_ippu_2a4_mineral_variant_crt2026.csv", (1,)),
                  ("leap_ippu_presented_vs_literature_by_branch_crt2026.csv", (1,)),
                  ("leap_ippu_scenarios_two_bases_2030_2050_crt2026.csv", (1,))],
    "literature": [("leap_sensitivity_factors.csv", (1,)),
                   ("scenario_levers_literature.csv", (1,))],
    "sensitivity": [("leap_ippu_sensitivity_summary_2030_2050_crt2026.csv", (1,)),
                    ("leap_ippu_sensitivity_decomposition_crt2026.csv", (1,)),
                    ("leap_ippu_sensitivity_tornado_2050_crt2026.csv", (1,)),
                    ("leap_ippu_sensitivity_growth_rates_crt2026.csv", (1,)),
                    ("leap_growth_variants.csv", (1,)),
                    ("leap_ippu_historical_activity_growth_2012_2024_crt2026.csv", (1,)),
                    ("unfccc_ippu_activity_data_1990_2024_crt2026.csv", (1,)),
                    ("leap_ippu_factor_growth_ratio_by_rate_crt2026.csv", (1,))],
}
SUMMARY = ["historical", "cycles", "boundary", "carbonates", "statistics", "scenarios", "literature", "sensitivity"]
# Manuscript section (number before the first dot of the heading, or "abstract") -> CSV groups.
SECTIONS = {
    "abstract": ["historical", "cycles", "boundary", "statistics", "scenarios", "sensitivity"],
    "1": ["historical", "cycles", "boundary"],
    "2.1": ["cycles"],
    "2.2": ["statistics"],
    "2.3": ["boundary"],
    "2.4": ["boundary", "cycles"],
    "2.5": ["boundary"],
    "2.6": ["boundary"],
    "2.7": ["carbonates", "boundary", "scenarios"],
    "2.8": ["literature", "boundary"],
    "2.9": ["sensitivity", "boundary"],
    "3.1": ["historical"],
    "3.2": ["historical"],
    "3.3": ["historical", "cycles", "recalculations"],
    "3.4": ["statistics"],
    "3.5": ["scenarios", "boundary"],
    "3.6": ["sensitivity", "literature", "scenarios"],
    "default": SUMMARY,
}


def file_values(name):
    path = PROCESSED / name if (PROCESSED / name).exists() else METADATA / name
    values = set()
    for row in read_csv(path):
        for cell in row.values():
            for token in re.findall(r"-?\d+(?:\.\d+)?(?:e-?\d+)?", str(cell or "")):
                value = to_float(token)
                if value is not None:
                    values.add(abs(value))
    return values


def group_index(groups):
    values = []
    for group in groups:
        for name, scales in GROUPS[group]:
            values.extend(v * s for v in file_values(name) for s in scales)
    return build_index(values)


def derived_values():
    """Values computed from the CSV files (ratios, differences, sums)."""
    out = {}

    def add(name, value):
        out[name] = abs(value)

    # Historical series and shares.
    for suffix in ("_1990_2024_crt2026", "_1990_2023"):
        hist = {r["inventory_year"]: float(r["total_ippu_kt_co2eq_ar5"])
                for r in read_csv(PROCESSED / f"ippu_historical_summary{suffix}.csv")}
        for a, b in (("1990", "1996"), ("1990", "2023"), ("1990", "2024"), ("1996", "2023"), ("1996", "2024"), ("2023", "2024")):
            if a in hist and b in hist:
                add(f"growth {a}-{b}{suffix}", (hist[b] / hist[a] - 1) * 100)
    # Recalculations CRT 2025 -> CRT 2026 by category and their shares.
    comp = read_csv(PROCESSED / "crt_2025_vs_crt_2026_ippu_comparison_1990_2023_crt2026.csv")
    diff = {(r["inventory_year"], r["category_code"]): float(r["total_difference_crt2026_minus_crt2025_kt_co2eq"]) for r in comp}
    for (year, code), value in diff.items():
        if code.startswith("2.C.1") and (year, "2") in diff and diff[(year, "2")]:
            add(f"share of recalculation {code} {year}", value / diff[(year, "2")] * 100)
    # Model boundary and scenarios.
    for suffix in ("_crt2026", ""):
        rows = read_csv(PROCESSED / f"leap_ippu_scenario_results_2024_2050{suffix}.csv")
        total = defaultdict(float)
        group = defaultdict(float)
        for r in rows:
            v = float(r["emissions_kt_co2eq_ar5"])
            total[(r["scenario"], r["year"])] += v
            group[(r["scenario"], r["year"], r["group"])] += v
        base = total[("Baseline", "2024")]
        add(f"boundary{suffix}", base)
        for (scenario, year), v in total.items():
            add(f"total {scenario} {year}{suffix}", v)
            add(f"avoided {scenario} {year}{suffix}", total[("Baseline", year)] - v)
            add(f"avoided % {scenario} {year}{suffix}", (total[("Baseline", year)] - v) / total[("Baseline", year)] * 100)
        for (scenario, year, g), v in group.items():
            add(f"avoided {g} {scenario} {year}{suffix}", group[("Baseline", year, g)] - v)
        params = read_csv(METADATA / f"leap_scenario_parameters{suffix}.csv")
        for p in params:
            emission = float(p["base_t"]) * GWP[p["gas"]] / 1000
            add(f"branch share {p['process']}{suffix}", emission / base * 100)
            add(f"branch base kg {p['process']}{suffix}", float(p["base_t"]) * 1000)
    # Boundary versus total IPPU.
    hist26 = {r["inventory_year"]: float(r["total_ippu_kt_co2eq_ar5"])
              for r in read_csv(PROCESSED / "ippu_historical_summary_1990_2024_crt2026.csv")}
    rows = read_csv(PROCESSED / "leap_ippu_scenario_results_2024_2050_crt2026.csv")
    base26 = sum(float(r["emissions_kt_co2eq_ar5"]) for r in rows if r["scenario"] == "Baseline" and r["year"] == "2024")
    rows25 = read_csv(PROCESSED / "leap_ippu_scenario_results_2024_2050.csv")
    base25 = sum(float(r["emissions_kt_co2eq_ar5"]) for r in rows25 if r["scenario"] == "Baseline" and r["year"] == "2024")
    add("boundary share 2024", base26 / hist26["2024"] * 100)
    add("excluded 2024", hist26["2024"] - base26)
    add("base difference", base25 - base26)
    add("base difference %", (base25 - base26) / base25 * 100)
    boundary23_26 = derived_boundary_2023_crt2026(read_csv(PROCESSED / "unfccc_ippu_emissions_1990_2024_crt2026.csv"))
    if boundary23_26:
        add("boundary 2023 crt2026", boundary23_26)
        add("boundary recalculation 2023", base25 - boundary23_26)
        add("boundary recalculation 2023 %", (base25 - boundary23_26) / base25 * 100)
        add("boundary change 2023-2024", base26 - boundary23_26)
        add("boundary change 2023-2024 %", (base26 / boundary23_26 - 1) * 100)
    # Three reporting cycles.
    three = read_csv(PROCESSED / "inventory_submissions_ippu_comparison_1990_2021_crt2026.csv")
    index = {(r["inventory_year"], r["metric"]): r for r in three}
    for year in ("2020", "2021"):
        t, c, abc = index[(year, "total_co2eq_as_reported")], index[(year, "total_co2")], index[(year, "co2_2A_2B_2C")]
        add(f"2D-2H CO2 change {year}", float(c["difference_crt_2025_minus_crf_2023"]) - float(abc["difference_crt_2025_minus_crf_2023"]))
        add(f"non-CO2 change {year}", float(t["difference_crt_2025_minus_crf_2023"]) - float(c["difference_crt_2025_minus_crf_2023"]))
    a4 = {k: float(index[("2021", "co2_2A4")][k]) for k in ("crf_2023", "crt_2026")}
    add("2.A.4 cumulative change 2021", (a4["crt_2026"] / a4["crf_2023"] - 1) * 100)
    add("HFC-134a GWP change", (1300 / 1430 - 1) * 100)
    add("count of years below 0.3%", sum(abs(float(r["difference_percent_of_crf_2023"])) < 0.3 for r in three if r["metric"] == "co2_2A_2B_2C"))
    # Subcategory recalculations CRT 2025 -> CRT 2026 (Table 10).
    def subcats(name):
        return {(r["inventory_year"], r["category_code"]): to_float(r["total_kt_co2eq_ar5"])
                for r in read_csv(PROCESSED / name) if to_float(r["total_kt_co2eq_ar5"]) is not None}
    s25 = subcats("crt_ippu_subcategory_emissions_1990_2023_crt2025.csv")
    s26 = subcats("crt_ippu_subcategory_emissions_1990_2024_crt2026.csv")
    for key in s25.keys() & s26.keys():
        if key[0] in ("1990", "2023"):
            add(f"recalculation {key[1]} {key[0]}", s26[key] - s25[key])
    # 2.A.4.d: mean of the last three inventory years (sensitivity variant).
    a4d = [float(r["co2_kt"]) for r in read_csv(PROCESSED / "crt_2a4_subcategories_1990_2024_crt2026.csv")
           if r["category_code"] == "2.A.4.d" and r["row_level"] == "subcategory" and r["inventory_year"] in ("2022", "2023", "2024")]
    add("2.A.4.d mean 2022-2024", sum(a4d) / len(a4d))
    # Shares within 2.A.4 (Table 4) and within 2.A (Section 4.3), CRT 2026.
    a4rows = read_csv(PROCESSED / "crt_2a4_subcategories_1990_2024_crt2026.csv")
    category = {r["inventory_year"]: float(r["co2_kt"]) for r in a4rows if r["row_level"] == "category"}
    for r in a4rows:
        if r["row_level"] == "subcategory" and to_float(r["co2_kt"]) and category.get(r["inventory_year"]):
            add(f"share in 2.A.4 {r['category_code']} {r['inventory_year']}", float(r["co2_kt"]) / category[r["inventory_year"]] * 100)
    subs26 = {(r["inventory_year"], r["category_code"]): to_float(r["total_kt_co2eq_ar5"])
              for r in read_csv(PROCESSED / "crt_ippu_subcategory_emissions_1990_2024_crt2026.csv")}
    for (year, code), value in subs26.items():
        if code.startswith("2.A.") and value and subs26.get((year, "2.A")):
            add(f"share in 2.A {code} {year}", value / subs26[(year, "2.A")] * 100)
    # Excluded CH4 from sinter (2.C.1), 2023 and 2024.
    emissions26 = {(r["inventory_year"], r["category_code"]): r for r in read_csv(PROCESSED / "unfccc_ippu_emissions_1990_2024_crt2026.csv")}
    for year in ("2023", "2024"):
        add(f"CH4 2.C.1 {year}", float(emissions26[(year, "2.C.1")]["ch4_kt"]) * GWP["CH4"])
    # Trend extrapolated to 2050 (Section 2.9): clinker activity multiplier.
    for r in read_csv(PROCESSED / "leap_ippu_sensitivity_growth_rates_crt2026.csv"):
        add(f"trend to 2050 {r['process']}", (1 + float(r["trend_rate_pct_per_year_2025_2030"]) / 100) ** (2050 - 2024))
    # Four largest branches of the boundary (Introduction).
    params = {p["process"]: float(p["base_t"]) / 1000 for p in read_csv(METADATA / "leap_scenario_parameters_crt2026.csv")}
    largest = sum(params[k] for k in ("Pig iron", "Cement clinker", "Other carbonate uses", "Ferroalloys (CO2)"))
    add("four largest branches %", largest / base26 * 100)
    # 2.A.4.a+b as a share of the base (Section 2.7).
    a4ab = sum(float(r["co2_kt"]) for r in read_csv(PROCESSED / "crt_2a4_subcategories_1990_2024_crt2026.csv")
               if r["inventory_year"] == "2024" and r["row_level"] == "subcategory" and r["category_code"] in ("2.A.4.a", "2.A.4.b"))
    add("2.A.4.a+b share of base %", a4ab / base26 * 100)
    # Portland cement and zinc differences, % of BNS.
    for r in read_csv(PROCESSED / "bns_vs_crt_2025_activity_comparison_2021.csv"):
        add(f"bns diff {r['bns_product']}", float(r["difference_percent_of_bns"]))
    return out


def derived_boundary_2023_crt2026(rows):
    """Model boundary in CRT 2026, 2023: total IPPU minus the excluded sources (Table 1)."""
    index = {(r["inventory_year"], r["category_code"]): r for r in rows}
    total = float(index[("2023", "2")]["total_ghg_kt_co2eq"])
    excluded = sum(float(index[("2023", c)]["total_ghg_kt_co2eq"]) for c in ("2.F", "2.D", "2.C.5", "2.G"))
    excluded += float(index[("2023", "2.C.1")]["ch4_kt"]) * GWP["CH4"] + float(index[("2023", "2.C.3")]["pfc_kt_co2eq"])
    return total - excluded


# --------------------------------------------------------------------------
# Number extraction
# --------------------------------------------------------------------------

def body_text(text):
    """Text without the reference list, code, links, headings and image lines."""
    text = re.split(r"\n## (?:References|Список литературы)\n", text)[0]
    lines = []
    for line in text.split("\n"):
        if line.startswith("#") or line.startswith("![") or line.startswith(">"):
            continue
        if re.match(r"^\|[-:| ]+\|$", line):
            continue
        lines.append(line)
    text = "\n".join(lines)
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.S)
    text = re.sub(r"`[^`]*`", " ", text)
    text = re.sub(r"\]\([^)]*\)", "]", text)
    text = re.sub(r"https?://\S+", " ", text)
    return text


def strip_non_data(text):
    patterns = [
        r"\b\d+\.[A-H](?:\.\d+)*(?:\.[a-e](?:\+[a-e])?)?\b(?:\([^)]*\))?",   # IPCC codes 2.A.4.d
        r"\b2\(I\)(?:s\d)?(?:\.A–H|\.A-H)?",                                  # CRT table names
        r"\b(?:Table|Tables|Figure|Figures|Section|Sections|Slide|Slides|Слайд|Слайды|табл\.|Табл\.|Таблица|Таблицы|рис\.|Рисунок|Рисунки|разд\.|раздел[а-я]*|слайд[а-я]*)\s*\d+(?:\.\d+)*(?:\s*(?:–|-|and|и|,)\s*\d+(?:\.\d+)*)*",
        r"\b(?:pp?|с|p)\.\s*\d+(?:\s*[–-]\s*\d+)?(?:\s*[,;]\s*(?:pp?\.\s*)?\d+(?:\s*[–-]\s*\d+)?)*",  # pages
        r"\bVol\.\s*\d+|\bтом\s*\d+",
        r"\b[A-Za-zА-Яа-я]+-?\d+[A-Za-z]*\b",                                 # CO2, AR5, L01, HFC-134a
        r"\b\d+/[A-Z]+\.\d+",                                                  # 18/CMA.1
        r"\b(?:No\.|№)\s*\d+",
        r"\b\d{4}\.\d+\.\d+\.\d+\b",                                           # software version
        r"\b\d+(?:\.\d+)?\s*°C",
        r"\(\d{4}[a-z]?(?:,\s*\d{4}[a-z]?)*\)",                                # (2026a)
        r",\s*\d{4}[a-z]?(?=[);,])",                                           # , 2026a)
        r"\b(?:19[6-9]\d|20\d\d)[a-z]\b",                                      # 2025a
        r"[¹²³]",
        r"\b(?:entries|записи)\s+L\d+–L\d+",
        r"\b\d+(?:–\d+)?\s*(?:years?|лет)\b(?=[^.]*\b(?:CCS|улавлив))",
    ]
    for pattern in patterns:
        text = re.sub(pattern, " ", text)
    return text


def sections(text):
    """Split a document into (section id, text); ids follow SECTIONS."""
    text = re.split(r"\n## (?:References|Список литературы)\n", text)[0]
    parts = re.split(r"\n(?=#{2,3} )", text)
    out = []
    for part in parts:
        heading = part.split("\n", 1)[0]
        m = re.match(r"#{2,3} (\d+(?:\.\d+)?)\.", heading)
        if m:
            sid = m.group(1)
        elif re.match(r"## (?:Abstract|Аннотация)", heading):
            sid = "abstract"
        else:
            sid = "default"
        out.append((sid, part))
    return out


THOUSANDS = "\x01"  # placeholder for a thousands separator removed from the text


def extract_numbers(text, language):
    text = strip_non_data(body_text(text))
    if language == "ru":
        text = re.sub(r"(?<=\d)[  ](?=\d{3}\b)", THOUSANDS, text)
        text = re.sub(r"(?<=\d),(?=\d)", ".", text)
    else:
        text = re.sub(r"(?<=\d),(?=\d{3}\b)", THOUSANDS, text)
    numbers = []
    for match in re.finditer(rf"(?<![\w.])[−+-]?\d+(?:{THOUSANDS}\d{{3}})*(?:\.\d+)?", text):
        separated = THOUSANDS in match.group(0)
        raw = match.group(0).replace(THOUSANDS, "")
        token = raw.replace("−", "-").lstrip("+")
        value = float(token)
        decimals = len(token.split(".")[1]) if "." in token else 0
        if decimals == 0 and 1960 <= abs(value) <= 2100 and not separated:
            continue                      # years (a number written with a thousands separator is not a year)
        numbers.append((abs(value), decimals, raw))
    return numbers


# --------------------------------------------------------------------------
# Matching
# --------------------------------------------------------------------------

def build_index(values):
    index = defaultdict(list)
    for x in values:
        index[round(x)].append(x)
    return index


def matches(value, decimals, index):
    tolerance = 0.5 * 10 ** (-decimals) + 1e-9
    for key in range(math.floor(value) - 1, math.ceil(value) + 2):  # index keys use round(), which rounds half to even
        for candidate in index.get(key, ()):
            if abs(candidate - value) <= tolerance:
                return True
    return False


def classify(value, decimals, csv_index, derived_index):
    if decimals == 0 and value <= 20:
        return "small integer (count)"
    if any(abs(ext - value) <= 0.5 * 10 ** (-decimals) + 1e-9 for ext in EXTERNAL):
        return "external"
    if matches(value, decimals, csv_index):
        return "CSV"
    if matches(value, decimals, derived_index):
        return "derived"
    return None


# --------------------------------------------------------------------------
# Row-by-row checks of the main tables
# --------------------------------------------------------------------------

def expected_rows():
    """Table number -> (columns used, list of expected tuples of absolute values)."""
    gwp_rows = read_csv(METADATA / "leap_scenario_parameters_crt2026.csv")
    branch = [float(p["base_t"]) * GWP[p["gas"]] / 1000 for p in gwp_rows]
    base = sum(branch)
    em = {(r["inventory_year"], r["category_code"]): r for r in read_csv(PROCESSED / "unfccc_ippu_emissions_1990_2024_crt2026.csv")}
    total = lambda code: float(em[("2024", code)]["total_ghg_kt_co2eq"])
    excluded = [total("2.F"), total("2.D"), total("2.C.5"), float(em[("2024", "2.C.1")]["ch4_kt"]) * GWP["CH4"],
                float(em[("2024", "2.C.3")]["pfc_kt_co2eq"]), total("2.G")]
    t1 = [(v, v / base * 100) for v in branch] + [(base, 100.0)] + [(v,) for v in excluded] + [(total("2") - base,)]
    t3 = sorted({tuple(float(p[k]) for k in ("moderate_f2030", "moderate_f2050", "ambitious_f2030", "ambitious_f2050"))
                 for p in gwp_rows})
    a4 = [r for r in read_csv(PROCESSED / "crt_2a4_subcategories_1990_2024_crt2026.csv") if r["inventory_year"] == "2024"]
    cat = [float(r["co2_kt"]) for r in a4 if r["row_level"] == "category"][0]
    t4 = [(float(r["activity_kt"]), float(r["implied_co2_ef_t_per_t"]), float(r["co2_kt"]), float(r["co2_kt"]) / cat * 100)
          for r in a4 if r["row_level"] in ("subcategory", "item") and to_float(r["activity_kt"]) and to_float(r["co2_kt"])] + [(cat, 100.0)]
    t5 = [tuple(float(r[k]) for k in ("f2030_low", "f2030_central", "f2030_high", "f2050_low", "f2050_central", "f2050_high"))
          for r in read_csv(METADATA / "leap_sensitivity_factors.csv")]
    three = {(r["inventory_year"], r["metric"]): r for r in read_csv(PROCESSED / "inventory_submissions_ippu_comparison_1990_2021_crt2026.csv")}
    t7 = []
    for year in range(1990, 2022):
        e, c = three[(str(year), "total_co2eq_as_reported")], three[(str(year), "co2_2A_2B_2C")]
        t7.append(tuple(float(x) for x in (e["crf_2023"], e["crt_2025"], e["crt_2026"], e["difference_percent_of_crf_2023"],
                                           c["difference_percent_of_crf_2023"], e["difference_percent_of_crt_2025"], c["difference_percent_of_crt_2025"])))
    def subcats(name):
        return {(r["inventory_year"], r["category_code"]): to_float(r["total_kt_co2eq_ar5"]) for r in read_csv(PROCESSED / name)}
    s25 = subcats("crt_ippu_subcategory_emissions_1990_2023_crt2025.csv")
    s26 = subcats("crt_ippu_subcategory_emissions_1990_2024_crt2026.csv")
    # Categories reported as zero in Table 2(I) have no row in the subcategory files.
    for name, target in (("unfccc_ippu_emissions_1990_2023.csv", s25), ("unfccc_ippu_emissions_1990_2024_crt2026.csv", s26)):
        for r in read_csv(PROCESSED / name):
            if r["source"].startswith("UNFCCC CRT") and (r["inventory_year"], r["category_code"]) not in target:
                target[(r["inventory_year"], r["category_code"])] = to_float(r["total_ghg_kt_co2eq"])
    t8 = []
    for code in {c for _, c in s25}:
        if None in (s25.get(("2023", code)), s26.get(("2023", code)), s25.get(("1990", code)), s26.get(("1990", code))):
            continue
        row = [s25[("2023", code)], s26[("2023", code)], s26[("2023", code)] - s25[("2023", code)],
               s25[("1990", code)], s26[("1990", code)]]
        diff90 = s26[("1990", code)] - s25[("1990", code)]
        t8.append(tuple(row + ([diff90] if abs(diff90) >= 0.05 else [])))
    hist = read_csv(PROCESSED / "leap_ippu_historical_activity_growth_2012_2024_crt2026.csv")
    t8h = [tuple(float(r[k]) for k in ("weight_2024_percent", "activity_first", "activity_2024",
                                       "cagr_pct", "loglinear_trend_pct")) for r in hist]
    bases = {(r["scenario"], r["year"]): r for r in read_csv(PROCESSED / "leap_ippu_scenarios_two_bases_2030_2050_crt2026.csv")}
    t13 = [tuple(float(bases[(sc, y)][k]) for y in ("2030", "2050")
                 for k in ("crt2025_proxy_base_kt", "crt2026_base_kt", "difference_kt", "difference_percent"))
           for sc in ("Baseline", "Moderate mitigation", "Ambitious mitigation")]
    return {1: ((3, 4), t1), 3: ((1, 2), t3), 4: ((1, 2, 3, 4), t4), 5: ((1, 2), t5), 8: ((1, 2, 3, 4, 5), t8h),
            9: ((1, 2, 3, 4, 5, 6, 7), t7), 10: ((1, 2), t8), 13: ((1, 2, 3, 4, 5, 6), t13)}


def table_rows(text, number):
    lines = text.split("\n")
    start = next((i for i, l in enumerate(lines) if re.match(rf"^\*\*(?:Table|Таблица) {number}\.", l)), None)
    if start is None:
        return []
    rows = []
    for line in lines[start + 1:]:
        if not line.strip():
            if rows:
                break
            continue
        if not line.startswith("|"):
            break
        rows.append(line)
    return [r for r in rows[2:] if not re.match(r"^\|[-:| ]+\|$", r)]


def check_tables(text, language):
    problems = []
    checked = 0
    for number, (columns, expected) in expected_rows().items():
        for row in table_rows(text, number):
            cells = row.strip().strip("|").split("|")
            cell_text = " ".join(cells[c] for c in columns if c < len(cells))
            values = [(v, d) for v, d, _ in extract_numbers(cell_text, language)]
            if not values:
                continue
            checked += 1
            ok = any(len(t) == len(values) and all(abs(abs(x) - v) <= 0.5 * 10 ** (-d) + 1e-9 for x, (v, d) in zip(t, values))
                     for t in expected)
            if not ok:
                problems.append(f"table {number} row does not match the CSV: {cells[0].strip()[:40]} {[v for v, _ in values]}")
    return checked, problems


# --------------------------------------------------------------------------
# Key claims: computed from CSV, rounded as in the text, must appear in EN and RU
# --------------------------------------------------------------------------

def key_claims():
    hist = {r["inventory_year"]: float(r["total_ippu_kt_co2eq_ar5"]) for r in read_csv(PROCESSED / "ippu_historical_summary_1990_2024_crt2026.csv")}
    hist25 = {r["inventory_year"]: float(r["total_ippu_kt_co2eq_ar5"]) for r in read_csv(PROCESSED / "ippu_historical_summary_1990_2023.csv")}
    shares = {(r["inventory_year"], r["category_code"]): r for r in read_csv(PROCESSED / "ippu_category_shares_1990_2024_crt2026.csv")}
    recalc = {r["inventory_year"]: float(r["total_difference_percent_of_crt2025"])
              for r in read_csv(PROCESSED / "crt_2025_vs_crt_2026_total_ippu_comparison_1990_2023_crt2026.csv") if r["category_code"] == "2"}
    three = {(r["inventory_year"], r["metric"]): r for r in read_csv(PROCESSED / "inventory_submissions_ippu_comparison_1990_2021_crt2026.csv")}
    t = lambda y, m, k: float(three[(y, m)][k])
    total, group = defaultdict(float), defaultdict(float)
    for r in read_csv(PROCESSED / "leap_ippu_scenario_results_2024_2050_crt2026.csv"):
        v = float(r["emissions_kt_co2eq_ar5"])
        total[(r["scenario"], r["year"])] += v
        group[(r["scenario"], r["year"], r["group"])] += v
    old_base = sum(float(r["emissions_kt_co2eq_ar5"]) for r in read_csv(PROCESSED / "leap_ippu_scenario_results_2024_2050.csv")
                   if r["scenario"] == "Baseline" and r["year"] == "2024")
    bns = {r["bns_product"]: float(r["difference_percent_of_bns"]) for r in read_csv(PROCESSED / "bns_vs_crt_2025_activity_comparison_2021.csv")}
    B, M, A = "Baseline", "Moderate mitigation", "Ambitious mitigation"
    avoided = lambda sc, y: total[(B, y)] - total[(sc, y)]
    metal = lambda sc, y: group[(B, y, "Metal industry")] - group[(sc, y, "Metal industry")]
    # Main scenarios (2.A.4 at f = 1.00) in both documents; the variant with the mineral-group
    # factors for 2.A.4 is quoted in the Q&A of the speaker script and in Sections 3.5 and 5.
    variant = {(r["scenario"], r["growth_variant"], r["year"]): r
               for r in read_csv(PROCESSED / "leap_ippu_2a4_mineral_variant_crt2026.csv")}
    v = lambda sc, y, k, g="zero": float(variant[(sc, g, y)][k])
    scenarios = {
        "manuscript": [("Moderate 2030", total[(M, "2030")], 0), ("Moderate 2050", total[(M, "2050")], 0),
                       ("Ambitious 2030", total[(A, "2030")], 0), ("Ambitious 2050", total[(A, "2050")], 0)],
    }
    scenarios["speaker script"] = scenarios["manuscript"] + [
        (f"Q&A: {name} 2050 with mineral-group factors for 2.A.4", v(sc, "2050", "total_2a4_mineral_kt"), 0)
        for name, sc in (("Moderate", M), ("Ambitious", A))]
    scenarios["manuscript"] += [(f"{name} 2050 with mineral-group factors for 2.A.4", v(sc, "2050", "total_2a4_mineral_kt"), 0)
                                for name, sc in (("Moderate", M), ("Ambitious", A))]
    common = [
        ("IPPU 1990", hist["1990"], 0), ("IPPU 1996", hist["1996"], 0), ("IPPU 2024", hist["2024"], 0),
        ("base 2024", total[(B, "2024")], 0),
        ("recalculation 1990 %", recalc["1990"], 1),
        ("CO2 2.A-2.C CRT 2025 vs CRF 2023, 2021 %", t("2021", "co2_2A_2B_2C", "difference_percent_of_crf_2023"), 2),
        ("CO2 2.A-2.C CRT 2025 vs CRF 2023, 2020 %", t("2020", "co2_2A_2B_2C", "difference_percent_of_crf_2023"), 2),
    ]
    speech = common + scenarios["speaker script"] + [
        ("decline 1990-1996 %", (1 - hist["1996"] / hist["1990"]) * 100, 0), ("2024 above 1990 %", (hist["2024"] / hist["1990"] - 1) * 100, 0),
        ("metal 2024", float(shares[("2024", "2.C")]["emissions_kt_co2eq_ar5"]), 0), ("metal share 2024", float(shares[("2024", "2.C")]["share_of_total_ippu_percent"]), 1),
        ("mineral 2024", float(shares[("2024", "2.A")]["emissions_kt_co2eq_ar5"]), 0), ("mineral share 2024", float(shares[("2024", "2.A")]["share_of_total_ippu_percent"]), 1),
        ("F-gas share 2024", float(shares[("2024", "2.F")]["share_of_total_ippu_percent"]), 0),
        ("chemical share 2024", float(shares[("2024", "2.B")]["share_of_total_ippu_percent"]), 1),
        ("CO2eq 2020 %", t("2020", "total_co2eq_as_reported", "difference_percent_of_crf_2023"), 2),
        ("CO2eq 2021 %", t("2021", "total_co2eq_as_reported", "difference_percent_of_crf_2023"), 2),
        ("recalculation 2023 %", recalc["2023"], 1),
        ("Portland cement vs clinker %", [v for k, v in bns.items() if "Портланд" in k][0], 0),
        ("zinc %", [v for k, v in bns.items() if "Цинк" in k][0], 0),
        ("boundary share 2024 %", total[(B, "2024")] / hist["2024"] * 100, 1),
        ("Moderate avoided 2030", avoided(M, "2030"), 0), ("Moderate avoided 2050", avoided(M, "2050"), 0),
        ("Ambitious avoided 2030", avoided(A, "2030"), 0), ("Ambitious avoided 2050", avoided(A, "2050"), 0),
        ("metal avoided Moderate 2050", metal(M, "2050"), 0), ("metal avoided Ambitious 2050", metal(A, "2050"), 0),
        ("abstract: IPPU 1990 (CRT 2025)", hist25["1990"], 0), ("abstract: base (CRT 2025 proxy)", old_base, 0),
    ]
    summary = {(r["case"], r["growth_variant"]): r for r in read_csv(PROCESSED / "leap_ippu_sensitivity_summary_2030_2050_crt2026.csv")}
    decomposition = {(r["year"], r["growth_set"][:6]): r for r in read_csv(PROCESSED / "leap_ippu_sensitivity_decomposition_crt2026.csv")}
    tornado = {r["parameter"]: r for r in read_csv(PROCESSED / "leap_ippu_sensitivity_tornado_2050_crt2026.csv")}
    speech += [
        ("backup: Moderate-growth trend 2050", float(summary[("Moderate-growth", "trend")]["total_2050"]), 0),
        ("backup: Moderate-growth 1.5% 2050", float(summary[("Moderate-growth", "constant_1_5")]["total_2050"]), 0),
        ("backup: factor range 2050", float(decomposition[("2050", "growth")]["factor_range"]), 0),
        ("backup: growth range, growth stops", float(decomposition[("2050", "growth")]["growth_range"]), 0),
        ("backup: growth range, plausible", float(decomposition[("2050", "plausi")]["growth_range"]), 0),
        ("backup: growth range, stress test", float(decomposition[("2050", "stress")]["growth_range"]), 0),
        ("backup: tornado reference", float(tornado["f: cement clinker"]["reference_2050"]), 0),
        ("backup: clinker swing", float(tornado["f: cement clinker"]["swing"]), 0),
        ("backup: iron and steel swing", float(tornado["f: iron and steel (4 branches)"]["swing"]), 0),
    ]
    manuscript = common + scenarios["manuscript"] + [
        ("Moderate avoided 2030", avoided(M, "2030"), 0), ("Moderate avoided 2050", avoided(M, "2050"), 0),
        ("Ambitious avoided 2030", avoided(A, "2030"), 0), ("Ambitious avoided 2050", avoided(A, "2050"), 0),
        ("CO2 2.A-2.C 2020 kt", t("2020", "co2_2A_2B_2C", "difference_crt_2025_minus_crf_2023"), 1),
        ("CO2 2.A-2.C 2021 kt", t("2021", "co2_2A_2B_2C", "difference_crt_2025_minus_crf_2023"), 1),
        ("total CO2 2020 %", t("2020", "total_co2", "difference_percent_of_crf_2023"), 2),
        ("total CO2 2021 %", t("2021", "total_co2", "difference_percent_of_crf_2023"), 2),
        ("2.A.4 change 2021 kt", t("2021", "co2_2A4", "difference_crt_2025_minus_crf_2023"), 1),
        ("largest CO2 2.A-2.C difference CRT 2025 vs CRF 2023 %", max((abs(float(r["difference_percent_of_crf_2023"])) for (y, m), r in three.items()
                                                                     if m == "co2_2A_2B_2C"), default=0), 2),
        ("2.A.4 2021 CRF", t("2021", "co2_2A4", "crf_2023"), 1), ("2.A.4 2021 CRT 2025", t("2021", "co2_2A4", "crt_2025"), 1),
        ("2.A.4 2021 CRT 2026", t("2021", "co2_2A4", "crt_2026"), 1),
        ("HFC 2020 %", t("2020", "hfc_co2eq_as_reported", "difference_percent_of_crf_2023"), 1),
        ("HFC 2021 %", t("2021", "hfc_co2eq_as_reported", "difference_percent_of_crf_2023"), 1),
        ("IPPU 2024 (1 decimal)", hist["2024"], 1),
    ]
    growth = {r["process"].split(" (")[0]: r for r in read_csv(PROCESSED / "leap_ippu_historical_activity_growth_2012_2024_crt2026.csv")}
    ratio = {r["label"].split()[0]: r for r in read_csv(PROCESSED / "leap_ippu_factor_growth_ratio_by_rate_crt2026.csv")}
    bases = [abs(float(r["difference_percent"])) for r in read_csv(PROCESSED / "leap_ippu_scenarios_two_bases_2030_2050_crt2026.csv")
             if r["scenario"] != "Baseline"]
    manuscript += [
        ("physical-output index growth 2012-2024 %", float(growth["Physical-output index 2012-2024"]["cagr_pct"]), 1),
        ("physical-output index trend 2012-2024 %", float(growth["Physical-output index 2012-2024"]["loglinear_trend_pct"]), 1),
        ("clinker growth 2012-2024 %", float(growth["Cement clinker"]["cagr_pct"]), 1),
        ("factor/growth ratio at the historical rate", float(ratio["historical"]["factor_to_growth_ratio"]), 1),
        ("break-even uniform growth rate %", float(ratio["break-even"]["uniform_rate_pct_2025_2050"]), 1),
        ("two bases: smallest change of the mitigation scenarios %", min(bases), 1),
        ("two bases: largest change of the mitigation scenarios %", max(bases), 1),
    ]
    return {"speaker script": speech, "manuscript": manuscript}


def check_key_claims(label, counts):
    problems = []
    claims = key_claims()[label]
    for name, value, decimals in claims:
        target = round(abs(value), decimals)
        for language in ("en", "ru"):
            if not any(d == decimals and abs(v - target) < 10 ** (-decimals) / 2 for (v, d) in counts[language]):
                problems.append(f"{language.upper()}: key claim '{name}' = {target} not found in the text")
    return len(claims), problems


# --------------------------------------------------------------------------
# Tables, figures and references
# --------------------------------------------------------------------------

def check_tables_figures(text, language):
    problems = []
    body = re.split(r"\n## (?:References|Список литературы)\n", text)[0]
    for kind, caption_re, ref_re in (
        ("table", r"^\*\*(?:Table|Таблица) (\d+)\.", r"(?:Table|табл\.|Табл\.|Таблица)\s+(\d+)(?![.\d(])|(?:Table|табл\.|Табл\.|Таблица)\s+(\d+)\.(?!\d)"),
        ("figure", r"^\*(?:Figure|Рисунок) (\d+)\.", r"(?:Figure|рис\.|Рисунок)\s+(\d+)(?![\d])"),
    ):
        captions = [int(n) for n in re.findall(caption_re, body, re.M)]
        if captions != list(range(1, len(captions) + 1)):
            problems.append(f"{kind} captions not numbered 1..n: {captions}")
        lines = [l for l in body.split("\n") if not re.match(caption_re, l)]
        refs = Counter()
        for m in re.finditer(ref_re, "\n".join(lines)):
            n = int(next(g for g in m.groups() if g))
            refs[n] += 1
        for n in captions:
            if refs[n] == 0:
                problems.append(f"{kind} {n} is not referred to in the text")
        for n in refs:
            if n not in captions:
                problems.append(f"reference to {kind} {n}, which has no caption")
    for path in re.findall(r"!\[[^\]]*\]\(\.\./([^)]+)\)", body):
        if not Path(path).exists():
            problems.append(f"missing figure file {path}")
    return problems


def bib_entries():
    text = BIB.read_text(encoding="utf-8")
    entries = []
    for block in re.split(r"\n@", "\n" + text)[1:]:
        key = block.split("{", 1)[1].split(",", 1)[0]
        doi = re.search(r"doi\s*=\s*\{([^}]+)\}", block)
        url = re.search(r"url\s*=\s*\{([^}]+)\}", block)
        title = re.search(r"title\s*=\s*\{(.+?)\},\s*\n", block, re.S)
        entries.append({
            "key": key,
            "doi": doi.group(1).lower() if doi else None,
            "url": url.group(1) if url else None,
            "title": normalise(title.group(1)) if title else "",
        })
    return entries


def normalise(text):
    return re.sub(r"[^a-zа-я0-9]", "", text.lower().replace("{", "").replace("}", ""))


CITATION_ALIASES = {
    "Bureau of National Statistics of the Republic of Kazakhstan": "BNS",
    "IEA, & Cement Sustainability Initiative": "IEA and Cement Sustainability Initiative",
}


def check_references(text):
    problems = []
    parts = re.split(r"\n## (?:References|Список литературы)\n", text)
    if len(parts) < 2:
        return ["no reference list"]
    body, refs = parts
    body = re.sub(r"\(https?://[^)]*\)", "", body)
    bib = bib_entries()
    surnames = set()
    for item in [l for l in refs.split("\n") if re.match(r"^[A-Z]", l)]:
        m = re.match(r"^(.+?)\. \((\d{4}(?:–\d{4})?[a-z]?)\)\.", item)
        if not m:
            problems.append(f"cannot parse reference: {item[:60]}")
            continue
        authors, year = m.group(1), m.group(2)
        doi = re.search(r"https://doi\.org/(\S+)", item)
        url = re.search(r"(https?://\S+)$", item)
        rest = normalise(item[m.end():])
        found = None
        for entry in bib:
            if doi and entry["doi"] == doi.group(1).lower().rstrip("."):
                found = entry
                break
            if not doi and url and entry["url"] and entry["url"].rstrip("/") == url.group(1).rstrip("/"):
                found = entry
                break
            if entry["title"] and entry["title"][:40] in rest:
                found = found or entry
        if not found:
            problems.append(f"reference not in references.bib: {item[:70]}")
        personal = re.match(r"^([^,]+), [A-ZÀ-Ž]\.", authors)
        if personal:
            name = personal.group(1)
            surnames.add((name.split()[-1], year[:4]))
        else:
            name = CITATION_ALIASES.get(authors, authors)
        pattern = re.escape(name) + r"[^\n]{0,80}?" + re.escape(year)
        if not re.search(pattern, body):
            problems.append(f"reference not cited in the text: {name} ({year})")
    known = {s for s, _ in surnames}
    cited = set(re.findall(r"([A-ZÀ-Ž][A-Za-zÀ-žé'\-]+)(?: et al\.| and [A-Z][a-z]+| & [A-Z][a-z]+|, [A-Z][a-z]+, et al\.)?,? \(?(\d{4})[a-z]?\b", body))
    for name, year in sorted(cited):
        if name in known and (name, year) not in surnames:
            problems.append(f"in-text citation without reference-list entry: {name} {year}")
    return problems


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------

def main():
    derived = derived_values()
    derived_index = build_index(derived.values())
    indexes = {}

    def index_for(sid, label):
        groups = SUMMARY if label != "manuscript" else SECTIONS.get(sid, SECTIONS.get(sid.split(".")[0], SECTIONS["default"]))
        key = tuple(groups)
        if key not in indexes:
            indexes[key] = group_index(groups)
        return indexes[key]

    failed = False
    for label, (en_path, ru_path) in DOCS.items():
        print(f"\n=== {label}: {en_path.name} / {ru_path.name}")
        counts = {}
        for path, language in ((en_path, "en"), (ru_path, "ru")):
            text = path.read_text(encoding="utf-8")
            result = Counter()
            unmatched = []
            all_numbers = []
            for sid, part in sections(text):
                csv_index = index_for(sid, label)
                for value, decimals, raw in extract_numbers(part, language):
                    all_numbers.append((value, decimals))
                    kind = classify(value, decimals, csv_index, derived_index)
                    result[kind or "UNMATCHED"] += 1
                    if kind is None:
                        unmatched.append(f"{raw} [{sid}]")
            counts[language] = Counter(all_numbers)
            print(f"{path.name}: {len(all_numbers)} numbers; " + ", ".join(f"{k} {v}" for k, v in sorted(result.items())))
            if unmatched:
                failed = True
                print("  unmatched:", ", ".join(unmatched))
        n_claims, claim_problems = check_key_claims(label, counts)
        print(f"  key claims computed from CSV: {n_claims}; " + ("all found in EN and RU" if not claim_problems else f"{len(claim_problems)} problem(s)"))
        for p in claim_problems:
            failed = True
            print("   -", p)
        diff_en = counts["en"] - counts["ru"]
        diff_ru = counts["ru"] - counts["en"]
        if diff_en or diff_ru:
            failed = True
            print("  RU/EN parity: EN only", dict(diff_en), "| RU only", dict(diff_ru))
        else:
            print(f"  RU/EN parity: identical ({sum(counts['en'].values())} numbers)")
        if label == "manuscript":
            for path, language in ((en_path, "en"), (ru_path, "ru")):
                text = path.read_text(encoding="utf-8")
                rows_checked, table_problems = check_tables(text, language)
                problems = table_problems + check_tables_figures(text, language) + check_references(text)
                print(f"  {path.name}: {rows_checked} rows of Tables 1, 3, 4, 5, 8, 9, 10, 13 checked against CSV records; "
                      f"numbering of tables/figures and references — {'OK' if not problems else str(len(problems)) + ' problem(s)'}")
                for p in problems:
                    failed = True
                    print("   -", p)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
