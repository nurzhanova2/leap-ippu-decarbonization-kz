"""Extract national energy-demand drivers for Kazakhstan into one long-form CSV.

Reads the unmodified workbooks of the Bureau of National Statistics (BNS) in
data/raw/bns/drivers/ and the processed UN WPP 2024 file, and writes
data/processed/energy_demand_drivers_kz.csv. Run from the repository root:

    python3 scripts/extract_energy_drivers.py

Only national rows ("Республика Казахстан" / "Қазақстан Республикасы") are
taken; regional rows are skipped. BNS layouts drift between editions, so rows
and columns are located by their labels (year headers, section titles, the
national row), not by cell addresses. Units are read from the workbook (the
"Метаданные" sheet, the unit cell above the table, or the row label) and
translated with UNITS; a unit that is not in UNITS is written as it stands in
the file, and a missing one as "not stated".

Conventions
- year: the year label printed in the source table. For bulletins dated
  "as of 1 January Y" that have no year column, year = Y - 1 (end of year),
  which is how the BNS time series label the same figures; the stated date is
  kept in reference_date_note.
- Cells with "-", "...", "x" (confidential) and empty cells are skipped.
- A footnote mark on a year header ("2009*", "20252)") or inside a value cell
  ("3 856,52)" = 3856.5 with footnote 2) is removed and reported in
  reference_date_note. Numbers stored as text are converted and flagged.
- Several editions of the housing bulletin overlap; the latest edition wins.
- GDP tables keep only annual columns (quarterly cumulative columns are
  skipped). Industry labels are translated; the Russian label is kept in
  original_label, and the classification is in source_sheet.

Skipped inputs: .xls, .doc, .docx, .rar and .zip files (no reader in the
standard library or openpyxl).
"""

import csv
from pathlib import Path
import re

from openpyxl import load_workbook


SOURCE_DIR = Path("data/raw/bns/drivers")
UN_WPP = Path("data/processed/un_wpp_2024_kazakhstan_medium_1950_2101.csv")
OUTPUT = Path("data/processed/energy_demand_drivers_kz.csv")
BNS = "Bureau of National Statistics of Kazakhstan (BNS)"
FIELDS = [
    "indicator", "indicator_label_en", "breakdown", "unit", "year", "value",
    "reference_date_note", "source_organisation", "source_file", "source_sheet",
    "original_label",
]

# Unit strings as written in the workbooks (lower case, no spaces, no final dot).
UNITS = {
    "человек": "persons",
    "млн.теңге": "million KZT", "млн.тенге": "million KZT", "млнтеңге": "million KZT",
    "млн.рублей": "million rubles",
    "млндолларовсша": "million USD",
    "теңгеза1долларсша": "KZT per USD",
    "теңге": "KZT",
    "долларысша": "USD",
    "в%кпредыдущемугоду": "% of previous year",
    "в%ксоответствующемупериодупредыдущегогода": "% of corresponding period of previous year",
    "в%китогу": "% of total",
    "в%кввп": "% of GDP",
    "впроцентах": "%",
    "миллионтонно-километров": "million tonne-km",
    "миллионпассажиро-километров": "million passenger-km",
    "тысячатонн": "thousand tonnes",
    "тысячачеловек": "thousand persons",
    "единица": "units", "единиц": "units",
    "тыс.единиц": "thousand units",
    "километр": "km", "км": "km",
    "млн.кв.м": "million m2",
    "кв.м": "m2", "м²": "m2",
}

# (prefix of the lower-case label, English). The longest matching prefix wins.
INDUSTRIES = [
    ("производство товаров", "Goods production"),
    ("производство услуг", "Services production"),
    ("сельское, лесное и рыбное хозяйств", "Agriculture, forestry and fishing"),
    ("сельское хозяйство, охота, лесоводство; рыболовство, рыбоводство", "Agriculture, hunting and forestry; fishing and fish farming"),
    ("сельское хозяйство, охота, лесоводство", "Agriculture, hunting and forestry"),
    ("рыболовоство, рыбоводство", "Fishing and fish farming"),
    ("промышленность", "Industry"),
    ("горнодобывающая промышленность и разработка карьеров", "Mining and quarrying"),
    ("горнодобывающая промышленность", "Mining"),
    ("обрабатывающая промышленность", "Manufacturing"),
    ("производство и распределение элктроэнергии, газа и воды", "Electricity, gas and water supply"),
    ("снабжение электроэнергией", "Electricity, gas, steam, hot water and air conditioning supply"),
    ("водоснабжение", "Water supply; waste collection, treatment and disposal, remediation"),
    ("строительство", "Construction"),
    ("оптовая и рознична", "Wholesale and retail trade; repair of motor vehicles and motorcycles"),
    ("торговля, ремонт автомобилей", "Trade; repair of motor vehicles and household goods"),
    ("торговля и сфера обращения", "Trade and distribution"),
    ("транспорт и складирование", "Transportation and storage"),
    ("транспорт и связь", "Transport and communications"),
    ("транспорт", "Transport"),
    ("связь", "Communications"),
    ("предоставление услуг по проживанию и питанию", "Accommodation and food services"),
    ("гостиницы и рестораны", "Hotels and restaurants"),
    ("информация и связь", "Information and communication"),
    ("информационно-вычислительное обслуживание", "Information and computing services"),
    ("финансовая и страховая деятельность", "Financial and insurance activities"),
    ("финансовая деятельность", "Financial activities"),
    ("финансы, кредит, страхование", "Finance, credit and insurance"),
    ("операции с недвижимым имуществом, аренда и услуги потребителям", "Real estate activities, renting and services to consumers"),
    ("операции с недвижимым имуществом", "Real estate activities"),
    ("профессиональная, научная и техническая", "Professional, scientific and technical activities"),
    ("деятельность в области административного", "Administrative and support service activities"),
    ("государственное управление и оборона", "Public administration and defence; compulsory social security"),
    ("государственное управление", "Public administration"),
    ("образование", "Education"),
    ("здравоохранение и социальное обслуживание населения", "Human health and social work activities"),
    ("здравоохранение и социальные услуги", "Health care and social services"),
    ("здравоохранение, физическая культура и социальное обеспечение", "Health care, physical culture and social security"),
    ("искусство, развлечения и отдых", "Arts, entertainment and recreation"),
    ("культура и искусство", "Culture and arts"),
    ("наука и научное обслуживание", "Science and scientific services"),
    ("предоставление прочих видов услуг", "Other service activities"),
    ("предоставление прочих услуг", "Other services"),
    ("прочие коммунальные, социальные и персональные услуги", "Other community, social and personal services"),
    ("прочие", "Other"),
    ("деятельность домашних хозяйств", "Activities of households as employers and producers for own use"),
    ("услуги по ведению домашнего хозяйства", "Household services"),
    ("геология и разведка недр", "Geology and subsoil exploration, geodetic and hydrometeorological services"),
    ("жилищное хозяйство", "Housing services"),
    ("коммунальное хозяйство", "Communal services"),
    ("непроизводственные виды бытового обслуживания", "Non-production consumer services"),
    ("общественные объединения", "Public associations"),
    ("итого по отраслям", "Total of industries"),
    ("всего по отраслям", "Total of industries"),
    ("косвенно-измеряемые услуги финансового посредничества", "Financial intermediation services indirectly measured (FISIM)"),
    ("валовая добавленная стоимость", "Gross value added"),
    ("чистые налоги на продукты и импорт", "Net taxes on products and imports"),
    ("чистые налоги на продукты", "Net taxes on products"),
    ("налоги на продукты и импорт", "Taxes on products and imports"),
    ("налоги на продукты", "Taxes on products"),
    ("субсидии на продукты и импорт", "Subsidies on products and imports"),
    ("субсидии на продукты", "Subsidies on products"),
    ("валовой внутренний продукт", "Gross domestic product"),
    # SNA aggregates
    ("валовая прибыль и валовой смешанный доход", "Gross operating surplus and gross mixed income"),
    ("валовой национальный доход", "Gross national income"),
    ("валовой располагаемый доход", "Gross disposable income"),
    ("валовое сбережение", "Gross saving"),
]
INDUSTRIES.sort(key=lambda pair: -len(pair[0]))

MODES = {
    "по всем видам транспорта": "all modes",
    "железнодорожный": "rail",
    "автомобильный": "road (incl. urban electric transport)",
    "трубопроводный": "pipeline",
    "воздушный": "air",
    "морской": "sea", "морским": "sea",
    "внутренний водный": "inland water",
}
ROAD_SUBMODES = {
    "автобусным": "bus", "такси": "taxi", "троллейбусным": "trolleybus",
    "трамвайным": "tram", "прочие виды": "other (cable cars and other)",
}
PIPELINE_CARGO = {"газ": "gas", "нефть": "oil"}
FUELS = {
    "бензин": "petrol",
    "дизельное топливо": "diesel",
    "газобалонное": "gas (gas-cylinder vehicles)",
    "смешанное": "mixed (petrol with gas or electricity)",
    "электрическое": "electric",
    "не указан вид топлива": "fuel type not specified",
}
VEHICLES = {
    "всего автотранспортных средств": "all motor vehicles",
    "легковые автомобили": "passenger cars",
    "грузовые автомобили": "trucks",
    "автобусы": "buses",
}
LICENCE_CATEGORIES = {
    "Всего": "all categories",
    "A1": "A1 (light motorcycles up to 125 cm3)",
    "A": "A (motorcycles)",
    "B1": "B1 (tricycles and quadricycles)",
    "B": "B (cars up to 3.5 t and 8 passenger seats)",
    "C1": "C1 (goods vehicles over 3.5 t up to 7.5 t)",
    "C": "C (goods vehicles over 3.5 t)",
    "D1": "D1 (buses with 9-16 passenger seats)",
    "D": "D (buses with more than 8 passenger seats)",
    "E, BE, CE, C1E, DE": "E, BE, CE, C1E, DE (trailers and vehicle combinations)",
}
AREAS = {"все население": "total", "городское население": "urban", "сельское население": "rural"}
AMENITIES = [
    ("центральным отоплением", "central heating"),
    ("центральным горячим водоснабжением", "central hot water supply"),
    ("газом", "gas (incl. LPG)"),
    ("напольными электроплитами", "floor-standing electric cookers"),
]
ROOMS = {
    "однокомнатных": "1 room", "двухкомнатных": "2 rooms", "трехкомнатных": "3 rooms",
    "четырехкомнатных": "4 rooms", "пятикомнатных": "5 rooms", "шести и более": "6 rooms or more",
}
ROLLING_STOCK = {
    "локомотивы - всего": "locomotives",
    "паровозы": "steam locomotives",
    "электровозы": "electric locomotives",
    "тепловозы": "diesel locomotives",
    "автомотрисы - всего": "railcars",
    "пассажирские вагоны": "passenger coaches",
    "багажные вагоны": "baggage cars",
    "грузовые вагоны, принадлежащие железной дороге - всего": "freight wagons owned by the railway",
    "крытые вагоны": "covered wagons",
    "полувагоны": "open wagons (gondolas)",
    "вагоны – платформы": "flat wagons",
    "цистерны": "tank wagons",
    "рефрижераторы": "refrigerator wagons",
    "прочие вагоны": "other wagons",
}
GAS_USERS = {
    "домашние хозяйства": "households",
    "промышленные предприятия": "industrial enterprises",
    "предприятия сектора услуг": "service-sector enterprises",
    "сельскохозяйственные предприятия": "agricultural enterprises",
    "котельные": "boiler houses",
    "прочие потребители": "other consumers",
    "всего": "total",
    "бытовые потребители (домашние хозяйства)": "households",
}

records = []
unmapped = set()
_books = {}


def text(value):
    return re.sub(r"\s+", " ", str(value)).strip() if value is not None else ""


def low(value):
    return text(value).lower()


def bare(label):
    """Label without footnote marks such as "*", "1)" or "2), 3)"."""
    return re.sub(r"[\s,]*(\d\)|\*)+[\s,\d\)\*]*$", "", text(label)).strip()


def unit_en(raw):
    if not text(raw):
        return "not stated"
    # Some editions print the unit in Kazakh and Russian in one cell; the recognised part wins.
    for part in [str(raw)] + re.split(r"\s{2,}|\n", str(raw).strip())[::-1]:
        key = re.sub(r"\s+", "", part).lower().rstrip(".")
        if key in UNITS:
            return UNITS[key]
    return text(raw)


def number(value):
    """Return (number, remark) or (None, "") for symbols and empty cells."""
    if isinstance(value, bool) or value is None:
        return None, ""
    if isinstance(value, (int, float)):
        return value, ""
    raw = text(value).replace(" ", " ")
    plain = re.fullmatch(r"-?\d[\d ]*(?:[.,]\d+)?", raw)
    marked = re.fullmatch(r"(\d[\d ]*,\d)(\d)\)", raw)
    if plain or marked:
        digits = (marked.group(1) if marked else raw).replace(" ", "").replace(",", ".")
        parsed = float(digits) if "." in digits else int(digits)
        remark = (f"source cell '{raw}' carries footnote {marked.group(2)})" if marked
                  else "value stored as text in source")
        return parsed, remark
    return None, ""


def year_of(value):
    """Return (year, footnote mark) for an annual year header, else None."""
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        return (int(value), "") if 1900 <= value <= 2100 and value == int(value) else None
    match = re.fullmatch(r"((?:19|20)\d{2})\s*(?:год|г\.?)?\s*([\d\),\*\s]*)", text(value))
    return (int(match.group(1)), match.group(2).replace(" ", "")) if match else None


def year_columns(row):
    return {i: y for i, y in ((i, year_of(v)) for i, v in enumerate(row)) if y}


def is_national(row):
    return any(low(v).startswith(("республика казахстан", "қазақстан республикасы")) for v in row[:2])


def label_of(row):
    return next((text(v) for v in row[:2] if isinstance(v, str) and text(v)), "")


def has_numbers(row):
    return any(isinstance(v, (int, float)) and not isinstance(v, bool) for v in row[1:])


def book(name):
    if name not in _books:
        _books[name] = load_workbook(SOURCE_DIR / name, read_only=True, data_only=True)
    return _books[name]


def sheet_rows(name, sheet):
    return [tuple(row) for row in book(name)[sheet].iter_rows(values_only=True)]


def data_sheets(name):
    skip = ("метаданные", "условные обозначения", "обложка", "содержание")
    return [s for s in book(name).sheetnames if not low(s).startswith(skip)]


def metadata_unit(name):
    sheet = next((s for s in book(name).sheetnames if low(s) == "метаданные"), None)
    if sheet:
        for row in sheet_rows(name, sheet):
            if low(row[0] if row else "").startswith("единица измерения") and len(row) > 1:
                return unit_en(row[1])
    return "not stated"


def cell_unit(rows, limit=6, pattern=r"единиц|км|кв\. ?м|тенге|теңге"):
    """Unit written in a cell of its own above the table."""
    for row in rows[:limit]:
        for value in row:
            if isinstance(value, str) and len(text(value)) < 25 and re.search(pattern, low(value)):
                return unit_en(value)
    return "not stated"


def translate(label, table):
    key = low(bare(label))
    if isinstance(table, dict):
        if key in table:
            return table[key]
    else:
        for prefix, english in table:
            if key.startswith(prefix):
                return english
    unmapped.add(text(label))
    return text(label)


def add(indicator, label_en, breakdown, unit, year, value, note, source_file, sheet, original,
        mark="", remark="", organisation=BNS):
    notes = [note]
    if mark:
        notes.append(f"year header marked '{mark}' in source")
    if remark:
        notes.append(remark)
    records.append(dict(zip(FIELDS, [
        indicator, label_en, breakdown, unit, year, value, "; ".join(n for n in notes if n),
        organisation, source_file, sheet, original,
    ])))


def add_series(row, columns, **kwargs):
    """Write one record per year column of a table row."""
    for index, (year, mark) in columns.items():
        value, remark = number(row[index] if index < len(row) else None)
        if value is not None:
            add(year=year, value=value, mark=mark, remark=remark, **kwargs)


def header_index(rows, minimum=3):
    return next(i for i, row in enumerate(rows) if len(year_columns(row)) >= minimum)


# --- Population -----------------------------------------------------------

def population(name, indicator, label_en, note):
    unit = metadata_unit(name)
    for sheet in data_sheets(name):
        if not re.match(r"\d{4}-\d{4}", sheet):
            continue  # district-level sheet
        rows = sheet_rows(name, sheet)
        start = header_index(rows)
        columns, area = year_columns(rows[start]), None
        for row in rows[start + 1:]:
            label = label_of(row)
            if not has_numbers(row):
                area = AREAS.get(low(label))  # None for the blocks by sex
            elif is_national(row) and area:
                add_series(row, columns, indicator=indicator, label_en=label_en, breakdown=area,
                           unit=unit, note=note, source_file=name, sheet=sheet,
                           original=f"{label} ({text(next(k for k in AREAS if AREAS[k] == area)).capitalize()})")


def un_population():
    with UN_WPP.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            year = int(row["Time"])
            if 2024 <= year <= 2050:
                for column, suffix, note in (("TPopulation1Jan", "1jan", "as of 1 January"),
                                             ("TPopulation1July", "1jul", "mid-year (1 July)")):
                    # Unit is not stated in the CSV; thousand persons is the WPP 2024 column definition.
                    add(f"population_un_wpp_medium_{suffix}", "Population, UN WPP 2024 medium variant",
                        "total", "thousand persons", year, float(row[column]),
                        note + "; projection, medium variant; unit not stated in the CSV, taken from the WPP column definition",
                        UN_WPP.name, "", column, organisation="UN DESA Population Division")


# --- GDP ------------------------------------------------------------------

def gdp_production(name, indicator, label_en):
    for sheet in data_sheets(name):
        rows = sheet_rows(name, sheet)
        start = header_index(rows)
        columns = year_columns(rows[start])
        unit_cells = [(i, text(v)) for row in rows[:start + 1] for i, v in enumerate(row)
                      if isinstance(v, str) and len(text(v)) < 60 and re.search(r"млн|%", v)]
        for row in rows[start:]:
            label = text(row[0]) if row and isinstance(row[0], str) else ""
            if label.startswith("*"):
                break
            if not label or not has_numbers(row):
                continue
            for index, (year, mark) in columns.items():
                value, remark = number(row[index] if index < len(row) else None)
                if value is None:
                    continue
                if len(unit_cells) == 1:
                    unit = unit_en(unit_cells[0][1])
                else:  # one unit per group of columns, e.g. rubles for 1990-1992
                    left = [u for i, u in unit_cells if i <= index]
                    unit = unit_en(left[-1]) if left else "not stated"
                add(indicator, label_en, translate(label, INDUSTRIES), unit, year, value, "annual",
                    name, sheet, label, mark=mark, remark=remark)


def gdp_per_capita(name):
    wanted = [
        ("курс доллара", "exchange_rate_kzt_per_usd", "Exchange rate, KZT per USD", "annual average rate (averaging not stated in the file)"),
        ("валовой внутренний продукт в текущих ценах, млн долларов", "gdp_current_prices_usd", "GDP at current prices, USD", "annual"),
        ("валовой внутренний продукт на душу населения, теңге", "gdp_per_capita_kzt", "GDP per capita, national currency", "annual"),
        ("валовой внутренний продукт на душу населения, доллары", "gdp_per_capita_usd", "GDP per capita, USD", "annual"),
        ("ифо валового внутреннего продукта на душу населения", "gdp_per_capita_volume_index", "GDP per capita, volume index", "annual"),
        ("дефлятор валового внутреннего продукта на душу населения", "gdp_per_capita_deflator", "GDP per capita, deflator", "annual"),
    ]
    for sheet in data_sheets(name):
        rows = sheet_rows(name, sheet)
        start = header_index(rows)
        columns = year_columns(rows[start])
        for row in rows[start + 1:]:
            label = text(row[0]) if row else ""
            for prefix, indicator, label_en, note in wanted:
                if not low(label).startswith(prefix):
                    continue
                unit = unit_en(label.rsplit(",", 1)[-1])
                for index, (year, mark) in columns.items():
                    value, remark = number(row[index] if index < len(row) else None)
                    if value is None:
                        continue
                    # The metadata sheet says that 1990-1992 are calculated in rubles.
                    in_rubles = unit == "KZT" and year <= 1992
                    add(indicator, label_en, "", "rubles" if in_rubles else unit, year, value,
                        note + ("; row is labelled tenge, the metadata sheet says 1990-1992 are in rubles" if in_rubles else ""),
                        name, sheet, label, mark=mark, remark=remark)


def sna_aggregates(name):
    for sheet in data_sheets(name):
        rows = sheet_rows(name, sheet)
        start = header_index(rows)
        columns, unit = year_columns(rows[start]), cell_unit(rows)
        for row in rows[start + 1:]:
            label = text(row[0]) if row else ""
            if label and has_numbers(row):
                add_series(row, columns, indicator="sna_aggregates_current_prices",
                           label_en="System of National Accounts aggregates at current prices",
                           breakdown=translate(label, INDUSTRIES), unit=unit, note="annual",
                           source_file=name, sheet=sheet, original=label)


# --- Housing --------------------------------------------------------------

def sheet_title(rows):
    return " ".join(text(v) for row in rows[:4] for v in row if isinstance(v, str))


def housing_edition(name):
    """Collect the records of one edition; returns (data year, records)."""
    found, before = [], len(records)
    cover = " ".join(text(v) for s in book(name).sheetnames if low(s) == "обложка"
                     for row in sheet_rows(name, s) for v in row if v is not None)
    as_of = re.search(r"на 1 января (\d{4}) года", cover)
    data_year = int(as_of.group(1)) - 1 if as_of else None
    stated = f"end of year (bulletin: as of 1 January {data_year + 1})" if as_of else "end of year (no dated cover sheet; year is the last column of the floor-area table of the same edition)"
    for sheet in data_sheets(name):
        rows = sheet_rows(name, sheet)
        title = sheet_title(rows)
        if "Общая площадь и обеспеченность жильем" in title:
            start = header_index(rows)
            columns, unit, area = year_columns(rows[start]), cell_unit(rows), None
            data_year = data_year or max(y for y, _ in columns.values())
            for row in rows[start + 1:]:
                label = low(row[0] if row else "")
                area = ("total" if label.startswith("жилищный фонд - всего") else
                        "urban" if label.startswith("городской жилищный фонд") else
                        "rural" if label.startswith("сельский жилищный фонд") else area)
                if label.startswith(("жилищный фонд - всего", "городской жилищный фонд", "сельский жилищный фонд")):
                    add_series(row, columns, indicator="housing_stock_floor_area",
                               label_en="Housing stock, total floor area", breakdown=area, unit=unit,
                               note="end of year", source_file=name, sheet=sheet, original=text(row[0]))
                elif label.startswith("обеспеченность") and area:
                    add_series(row, columns, indicator="housing_floor_area_per_resident",
                               label_en="Housing provision, total floor area per resident", breakdown=area,
                               unit=unit_en(text(row[0]).rsplit(",", 1)[-1]), note="end of year",
                               source_file=name, sheet=sheet, original=text(row[0]))
        elif "Динамика жилищного фонда" in title:
            head = next(i for i, row in enumerate(rows) if any("Общая площадь" in text(v) for v in row))
            for index, cell in enumerate(rows[head]):
                kind = ("housing_stock_floor_area", "Housing stock, total floor area") if "Общая площадь" in text(cell) else \
                       ("housing_floor_area_per_resident", "Housing provision, total floor area per resident") if "Обеспеченность" in text(cell) else None
                if not kind:
                    continue
                for row in rows[head + 1:]:
                    year, (value, remark) = year_of(row[0]), number(row[index] if index < len(row) else None)
                    if year and value is not None:
                        add(kind[0], kind[1], "total", unit_en(text(cell).rsplit(",", 1)[-1]), year[0], value,
                            "end of year", name, sheet, text(cell), mark=year[1], remark=remark)
        elif "Динамика благоустройства" in title:
            start = header_index(rows)
            columns, area = year_columns(rows[start]), None
            for row in rows[start + 1:]:
                label = low(row[0] if row else "")
                if label.startswith("удельный вес общей площади"):
                    area = ("total" if "всего" in label else "urban" if "городск" in label else
                            "rural" if "сельск" in label else None)
                    continue
                amenity = next((en for ru, en in AMENITIES if label.startswith(ru)), None)
                if amenity and area:
                    add_series(row, columns, indicator="housing_floor_area_share_equipped",
                               label_en="Share of housing floor area equipped with the amenity",
                               breakdown=f"{area} | {amenity}", unit="%",
                               note="end of year; unit from the section label 'в процентах'",
                               source_file=name, sheet=sheet, original=text(row[0]))
        elif "Распределение по числу комнат" in title and "Количество жилых помещений" in title and data_year:
            head = next((row for row in rows[:8] if any(low(v) == "всего" for v in row)), None)
            national = next((row for row in rows if is_national(row)), None)
            if head and national:
                for index, cell in enumerate(head):
                    if low(cell) != "всего":
                        continue
                    neighbour = low(head[index + 1]) if index + 1 < len(head) else ""
                    area = "urban" if "городск" in neighbour else "rural" if "сельск" in neighbour else "total"
                    value, remark = number(national[index])
                    if value is not None:
                        add("dwellings_count", "Number of dwellings (apartments and individual houses)", area,
                            cell_unit(rows), data_year, value, stated, name, sheet,
                            text(cell) + (f" / {text(head[index + 1])}" if area != "total" else ""), remark=remark)
    found = records[before:]
    del records[before:]
    return data_year or 0, found


def housing():
    best = {}
    editions = sorted(housing_edition(path.name) for path in SOURCE_DIR.glob("bns_housing_stock_*.xlsx"))
    for _, found in editions:  # later editions overwrite earlier ones
        for record in found:
            best[(record["indicator"], record["breakdown"], record["year"])] = record
    records.extend(best.values())


def dwellings_by_rooms(name):
    for sheet in data_sheets(name):
        rows = sheet_rows(name, sheet)
        unit, area, columns, kinds = cell_unit(rows), "all settlements", {}, ()
        for i, row in enumerate(rows):
            label = low(label_of(row))
            if year_columns(row) and len(year_columns(row)) >= 3:
                columns, kinds = year_columns(row), rows[i + 1]
            elif label.startswith("в городских населенных пунктах"):
                area = "urban"
            elif label.startswith("в сельских населенных пунктах"):
                area = "rural"
            elif is_national(row):
                for index, kind in enumerate(kinds):
                    kind_en = {"индивидуальных": "individual houses", "многоквартирных": "apartment buildings"}.get(low(kind))
                    year = max((i for i in columns if i <= index), default=None)
                    value, remark = number(row[index] if index < len(row) else None)
                    if kind_en and year is not None and value is not None:
                        add("dwellings_count_by_type_and_rooms", "Number of dwellings by building type and number of rooms",
                            f"{area} | {kind_en} | {translate(sheet, ROOMS)}", unit, columns[year][0], value,
                            "end of year (not stated in the file; the 2025 column equals the housing bulletin as of 1 January 2026)",
                            name, sheet, f"{text(sheet)}; {text(kind)}", mark=columns[year][1], remark=remark)


# --- Vehicles -------------------------------------------------------------

FLEET_NOTE = ("end of year (date not stated in the sheet; the figures equal the BNS bulletins "
              "'as of 1 January' of the following year); registered vehicles, Ministry of Internal Affairs data")


def vehicle_fleet(name):
    sheet = next(s for s in book(name).sheetnames if low(s).startswith("наличие автотранспорта"))
    rows = sheet_rows(name, sheet)
    start = header_index(rows)
    columns, unit, vehicle, owner = year_columns(rows[start]), cell_unit(rows), None, ""
    for row in rows[start + 1:]:
        label = text(row[0]) if row else ""
        if re.match(r"\d\)", label):
            break
        if low(label) in VEHICLES:
            vehicle, owner = VEHICLES[low(label)], ""
        elif low(label).startswith("из них") and "индивидуальных владельцев" in low(label):
            owner = " | owned by individuals"
        elif is_national(row) and vehicle:
            add_series(row, columns, indicator="vehicle_fleet", label_en="Registered motor vehicles",
                       breakdown=vehicle + owner, unit=unit, note=FLEET_NOTE, source_file=name, sheet=sheet,
                       original=f"{next(k for k in VEHICLES if VEHICLES[k] == vehicle).capitalize()}"
                                + ("; из них - у индивидуальных владельцев" if owner else ""))
    sheet = next(s for s in book(name).sheetnames if "по виду топлива" in low(s))
    rows = sheet_rows(name, sheet)
    unit, years, fuels = cell_unit(rows), {}, ()
    for i, row in enumerate(rows):
        filled = [v for v in row if v is not None and text(v)]
        if filled and all(year_of(v) for v in filled):
            years, fuels = year_columns(row), rows[i + 1]
        elif is_national(row) and years:
            for index, fuel in enumerate(fuels):
                year = max((i for i in years if i <= index), default=None)
                value, remark = number(row[index] if index < len(row) else None)
                if text(fuel) and year is not None and value is not None:
                    add("passenger_cars_by_fuel", "Registered passenger cars by fuel type",
                        translate(fuel, FUELS), unit, years[year][0], value, FLEET_NOTE, name, sheet,
                        text(fuel), mark=years[year][1], remark=remark)
            years = {}


def vehicle_bulletin(name):
    """Bulletin 'Number of motor vehicles as of 1 January Y': stock tables only."""
    cover = " ".join(text(v) for s in book(name).sheetnames if low(s) == "обложка"
                     for row in sheet_rows(name, s) for v in row if v is not None)
    as_of = re.search(r"на 1 января (\d{4}) года", cover)
    if not as_of:
        return
    year, note = int(as_of.group(1)) - 1, f"end of year (bulletin: as of 1 January {as_of.group(1)}); registered vehicles"
    unit = "not stated"
    for sheet in data_sheets(name):
        rows = sheet_rows(name, sheet)
        title = sheet_title(rows)
        national = next((row for row in rows if is_national(row)), None)
        if "поставленных на учет" in title:
            break  # the second half of the bulletin is new registrations in the month
        if not national:
            continue
        if re.search(r"(Наличие|Количество) зарегистрированных автотранспортных средств", title):
            unit = cell_unit(rows)
            head = next((row for row in rows[:6] if any(text(v) in LICENCE_CATEGORIES and text(v) != "Всего" for v in row)), None)
            if head:  # table by driving-licence category (no split into cars, trucks and buses)
                total = next(row for row in rows[:6] if any(text(v) == "Всего" for v in row))
                for labels in (total, head):
                    for index, cell in enumerate(labels):
                        value, remark = number(national[index] if index < len(national) else None)
                        if text(cell) in LICENCE_CATEGORIES and value is not None:
                            add("registered_vehicles_by_licence_category", "Registered motor vehicles by vehicle category",
                                LICENCE_CATEGORIES[text(cell)], unit, year, value, note, name, sheet, text(cell), remark=remark)
        elif "По типу используемого топлива" in title:
            i = next(i for i, row in enumerate(rows) if any(low(bare(v)) in FUELS for v in row))
            fuels, kinds = rows[i], rows[i + 1]
            for index, kind in enumerate(kinds):
                at = max((j for j, v in enumerate(fuels) if text(v) and j <= index), default=None)
                value, remark = number(national[index] if index < len(national) else None)
                if low(kind) in VEHICLES and at is not None and value is not None:
                    add("vehicle_fleet_by_type_and_fuel", "Registered passenger cars, trucks and buses by fuel type",
                        f"{VEHICLES[low(kind)]} | {translate(fuels[at], FUELS)}", unit, year, value,
                        note + "; unit cell is on the first sheet of the table", name, sheet,
                        f"{text(kind)}; {text(fuels[at])}", remark=remark)


# --- Transport ------------------------------------------------------------

def transport(name, indicator, label_en):
    unit = metadata_unit(name)
    for sheet in data_sheets(name):
        mode = translate(sheet, MODES)
        rows = sheet_rows(name, sheet)
        start = header_index(rows)
        columns = year_columns(rows[start])
        for row in rows[start + 1:]:
            label = label_of(row)
            key = low(bare(label))
            submode = next((en for ru, en in ROAD_SUBMODES.items() if key.startswith(ru)), None)
            if is_national(row):
                breakdown = mode
            elif mode.startswith("road") and submode and "пассаж" in low(sheet_title(rows)):
                breakdown = f"road | {submode}"
            elif mode == "pipeline" and key in PIPELINE_CARGO:
                breakdown = f"pipeline | {PIPELINE_CARGO[key]}"
            else:
                continue
            add_series(row, columns, indicator=indicator, label_en=label_en, breakdown=breakdown, unit=unit,
                       note="annual; unit from the 'Метаданные' sheet", source_file=name, sheet=sheet, original=label)


def pipeline_length(name, indicator, label_en):
    unit = metadata_unit(name)
    for sheet in data_sheets(name):
        rows = sheet_rows(name, sheet)
        columns = year_columns(rows[header_index(rows)])
        for row in rows:
            if is_national(row):
                add_series(row, columns, indicator=indicator, label_en=label_en, breakdown="", unit=unit,
                           note="reference date not stated in the file; unit from the 'Метаданные' sheet",
                           source_file=name, sheet=sheet, original=label_of(row))


def rail_rolling_stock(name):
    sheet = next(s for s in book(name).sheetnames if low(s) == "железнодорожный")
    rows = sheet_rows(name, sheet)
    start = header_index(rows)
    columns, unit, parent = year_columns(rows[start]), metadata_unit(name), ""
    for row in rows[start + 1:]:  # first table of the sheet only
        label = text(row[0]) if row else ""
        if not label or low(label).startswith(("значение", "подвижной состав")):
            break
        if not has_numbers(row) and not any(text(v) == "-" for v in row[1:]):
            continue  # "в том числе:"
        english = translate(label, ROLLING_STOCK)
        if "всего" in low(label) or english in ("passenger coaches", "baggage cars"):
            parent = english
            breakdown = english
        else:
            breakdown = f"{parent} | {english}"
        add_series(row, columns, indicator="rail_rolling_stock", label_en="Railway rolling stock",
                   breakdown=breakdown, unit=unit,
                   note="reference date not stated for this table; unit from the 'Метаданные' sheet",
                   source_file=name, sheet=sheet, original=label)


# --- Gas and heat ---------------------------------------------------------

def consumers(name, indicator, label_en, note):
    """Tables with consumer categories above a row of repeated years."""
    for sheet in data_sheets(name):
        rows = sheet_rows(name, sheet)
        start = header_index(rows)
        columns, unit = year_columns(rows[start]), cell_unit(rows)
        heads = [row for row in rows[max(0, start - 2):start] if any(low(v) in GAS_USERS for v in row)]
        national = next(row for row in rows[start + 1:] if is_national(row))
        for index, (year, mark) in columns.items():
            category = None
            for head in heads:  # the lowest header row that covers the column wins
                at = max((j for j, v in enumerate(head) if low(v) in GAS_USERS and j <= index), default=None)
                category = head[at] if at is not None else category
            value, remark = number(national[index] if index < len(national) else None)
            if category is not None and value is not None:
                add(indicator, label_en, GAS_USERS[low(category)], unit, year, value, note, name, sheet,
                    text(category), mark=mark, remark=remark)


def gas_network(name):
    for sheet, indicator, note in (("Протяженность на начало года", "gas_street_network_length_start_of_year", "start of year"),
                                   ("Протяженность на конец года", "gas_street_network_length_end_of_year", "end of year")):
        rows = sheet_rows(name, sheet)
        start = header_index(rows)
        columns, unit, area = year_columns(rows[start]), cell_unit(rows), None
        blocks = {"всего": "total", "городская местность": "urban", "сельская местность": "rural"}
        for row in rows[start + 1:]:
            label = label_of(row)
            if low(label) in blocks:
                area = blocks[low(label)]
            elif is_national(row) and area:
                add_series(row, columns, indicator=indicator, label_en="Length of the street gas distribution network",
                           breakdown=area, unit=unit, note=note, source_file=name, sheet=sheet,
                           original=f"{text(rows[1][0])}; {next(k for k in blocks if blocks[k] == area).capitalize()}")


# --- Household survey 2022 (English edition) ------------------------------

def household_survey(name):
    note = "survey year 2022; sample survey of households extrapolated to the general population"
    rows = sheet_rows(name, "2.1")
    areas = {1: "total", 2: "urban", 3: "rural"}
    head = " ".join(low(v) for row in rows[3:5] for v in row[1:4])
    assert head.split() == "total by type of terrain urban area rural area".split(), head
    kind = None
    for row in rows[5:]:
        label = text(row[0]) if row else ""
        if not has_numbers(row):
            kind = (("household_fuel_energy_consumption_total", "Household consumption of fuel and energy, total for the year",
                     "") if label.startswith("By type of fuel") else
                    ("household_fuel_energy_consumption_per_household", "Household consumption of fuel and energy, average per household",
                     "; the denominator (all households or users of the fuel) is not stated in the table")
                    if label.startswith("Average") else None)
        elif kind:
            fuel, unit = (part.strip() for part in label.rsplit(",", 1))
            for index, area in areas.items():
                value, remark = number(row[index])
                if value is not None:
                    add(kind[0], kind[1], f"{fuel} | {area}", unit, 2022, value, note + kind[2], name, "2.1", label, remark=remark)
    rows = sheet_rows(name, "3.2")
    assert "per 100 km, in liters" in text(rows[5][0]), rows[5]
    in_kw = any(text(row[0]).startswith("* in kW") for row in rows if row)
    vehicle = None
    for row in rows[6:]:
        label = text(row[0]) if row else ""
        if label.startswith("*") or not label:
            continue
        if not has_numbers(row):
            vehicle = label
            continue
        starred = label.endswith("*")
        for index, area in areas.items():
            value, remark = number(row[index])
            if value is not None:
                add("household_vehicle_fuel_use_per_100km", "Average fuel consumption of household vehicles per 100 km",
                    f"{vehicle} | {label.rstrip('*')} | {area}",
                    "kW per 100 km (as written in the source footnote)" if starred and in_kw else "litres per 100 km",
                    2022, value, note, name, "3.2", f"{vehicle}; {label}", remark=remark)


# --- Run ------------------------------------------------------------------

population("bns_population_by_year_ru.xlsx", "population_start_of_year", "Population at the start of the year", "as of 1 January")
population("bns_population_mid_year_ru.xlsx", "population_mid_year", "Average annual (mid-year) population",
           "annual average (mean of the population at the start and the end of the year)")
un_population()
gdp_production("bns_gdp_production_current_prices_ru.xlsx", "gdp_production_current_prices",
               "GDP by production approach at current prices, by industry")
gdp_production("bns_gdp_production_volume_index_ru.xlsx", "gdp_production_volume_index",
               "GDP by production approach, volume index, by industry")
gdp_production("bns_gdp_production_structure_ru.xlsx", "gdp_production_structure",
               "Structure of GDP by production approach, by industry")
gdp_per_capita("bns_gdp_per_capita_usd_ru.xlsx")
sna_aggregates("bns_sna_aggregates_annual_ru.xlsx")
housing()
dwellings_by_rooms("bns_dwellings_count_timeseries_ru.xlsx")
vehicle_fleet("bns_vehicle_fleet_ru.xlsx")
for workbook in sorted(SOURCE_DIR.glob("bns_vehicle_count_as_of_*-01-01_ru.xlsx")):
    vehicle_bulletin(workbook.name)
transport("bns_freight_turnover_ru.xlsx", "freight_turnover", "Freight turnover by transport mode")
transport("bns_passenger_turnover_ru.xlsx", "passenger_turnover", "Passenger turnover by transport mode")
transport("bns_freight_carried_ru.xlsx", "freight_carried", "Freight carried by transport mode")
transport("bns_passengers_carried_ru.xlsx", "passengers_carried", "Passengers carried by transport mode")
rail_rolling_stock("bns_rolling_stock_by_mode_ru.xlsx")
pipeline_length("bns_trunk_gas_pipeline_length_ru.xlsx", "trunk_gas_pipeline_length", "Length of trunk gas pipelines on enterprise balance sheets")
pipeline_length("bns_trunk_oil_pipeline_length_ru.xlsx", "trunk_oil_pipeline_length", "Length of trunk oil pipelines on enterprise balance sheets")
consumers("bns_natural_gas_consumers_timeseries_ru.xlsx", "natural_gas_consumers", "Natural gas consumers by category",
          "reference date not stated in the file")
gas_network("bns_gas_street_network_length_timeseries_ru.xlsx")
consumers("bns_heat_consumers_timeseries_ru.xlsx", "heat_network_subscribers", "Subscribers connected to heat networks by category",
          "reference date not stated in the file; excludes enterprises using heat for own needs (source footnote)")
household_survey("bns_household_fuel_energy_consumption_2022_en.xlsx")

keys = [(r["indicator"], r["breakdown"], r["year"]) for r in records]
duplicates = sorted({key for key in keys if keys.count(key) > 1}) if len(set(keys)) != len(keys) else []
if duplicates:
    raise SystemExit(f"Duplicate (indicator, breakdown, year) keys: {duplicates[:10]}")

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
with OUTPUT.open("w", encoding="utf-8", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=FIELDS)
    writer.writeheader()
    writer.writerows(records)

years = [r["year"] for r in records]
print(f"Wrote {len(records)} records for {len({r['indicator'] for r in records})} indicators, "
      f"{min(years)}-{max(years)}, to {OUTPUT}"
      + (f"; {len(unmapped)} labels left untranslated: {sorted(unmapped)}" if unmapped else ""))
