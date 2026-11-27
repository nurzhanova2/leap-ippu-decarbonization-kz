# Data acquisition and preparation log

Русская версия: [data_acquisition_log.md](data_acquisition_log.md).

## 28 September 2026 — collection, extraction and quality control

### Purpose

To establish a reproducible evidence base for RQ1–RQ4: preserve original sources, document transformations, extract IPPU emissions and activity data, and test whether published production statistics and inventory activity data have matching definitions.

### Original files acquired

| ID | File | Source and coverage | SHA-256 | Status |
|---|---|---|---|---|
| BNS-01 | `data/raw/bns/bns_industrial_production_1990_2025.xlsx` | BNS industrial production, 1990–2025 | `89bdb3cfa1125cace2b2655e66008c7b0b4d38be14e9dc4c3c9f92dd06fb9852` | acquired, unchanged |
| BNS-02 | `data/raw/bns/bns_physical_production_2021.xlsx` | BNS physical output, annual 2021 | `82240dc60edc5a2ad5abbd08d3a28972784f7b59868f840f2846e8e9f32d4e35` | acquired, unchanged |
| BNS-03 | `data/raw/bns/bns_physical_production_2023.xlsx` | BNS physical output, Jan–Dec 2023 | `d3c9dc32e146feba663a0a5c52ac5635671043dd2373626f6d4439540db6717c` | acquired, unchanged |
| CRT-25 | `data/raw/unfccc_crt_2025/KAZ-CRT-2025-V1.0-20250415-143602_awaiting%20submission.zip` | UNFCCC CRT, 1990–2023 | `ae47103e4f444def2aa9a44132a222747a2d9e465c85c23318656e4ef32372f0` | acquired and extracted |
| CRF-23 | `data/raw/unfccc_crf_2023/kaz-2023-crf-15apr23_AR4 (1).zip` | UNFCCC CRF, 1990–2021 | `71f757d1dd24d4abbfabd8ea77f09762d2eaf1e6e1354c754ef6beebdd94ec75` | acquired and extracted |
| NIR-23 | `data/raw/unfccc_reports/kaz-2023-nir-15apr23.zip` | Kazakhstan NIR 2023 | `fd31b08519d870b66cde5366b079fe6fc9e2cd7675aeb16bd6944ba886f05e15` | acquired; priority IPPU method sections reviewed |
| NID-25 | `data/raw/unfccc_reports/NID RK 2025 (2).pdf` | Kazakhstan NID 2025, 1990–2023 | `736fefc315f7565e82c10cab5cee82a63a3bda67d95c3d351dc09dcf40dceecc` | acquired; priority IPPU method sections reviewed |

### Derived datasets

| File | Contents | Interpretation status |
|---|---|---|
| `data/processed/unfccc_ippu_emissions_1990_2023.csv` | 2,534 reported IPPU-emission records | ready for historical analysis |
| `data/processed/unfccc_ippu_activity_data_1990_2023.csv` | 572 reported activity-data records | ready, subject to process-boundary checks |
| `data/processed/crf_2023_vs_crt_2025_ippu_comparison_1990_2021.csv` | 800 matched CRF–CRT observations | ready; GWP framework noted |
| `data/processed/bns_ippu_activity_data_1990_2023.csv` | 136 BNS observations | product-to-IPCC matching incomplete |
| `data/processed/bns_ippu_activity_data_2021_annual.csv` | 21 candidate products, 2021 | ready for controlled comparison |
| `data/processed/bns_ippu_activity_data_2023_annual.csv` | 21 candidate products, 2023 | ready for controlled comparison |
| `data/processed/bns_vs_crt_2025_activity_comparison_2021.csv` | seven screened 2021 comparisons | interpretation recorded below |
| `data/processed/leap_ippu_scenario_results_2024_2050.csv` | annual corrected LEAP scenario results | ready for article use within the stated boundary |

Original files were not edited. Extraction scripts read XLSX files and write separate CSV outputs, retaining product labels, units, values and BNS notation.

### Key quality-control findings

1. The initial 2021 BNS extractor used a fixed column. It was corrected to locate the uniquely labelled `2021` column; figures based on the earlier column must not be used.
2. CRT total IPPU emissions are 22,741.283 kt CO2eq in 1990, 12,257.786 in 1996 and 26,772.704 in 2023. In overlapping years, CRF and CRT total values differ by −0.118% (2020) and −1.958% (2021). An approximately 10% rise in CRT values is therefore unsupported.
3. CRF 2023 uses AR4 and CRT 2025 uses AR5 GWP values. CO2eq differences cannot be treated as inventory revision alone.
4. The apparent 41% cement difference compares BNS Portland cement with CRT clinker. NID 2025 confirms BNS clinker of 7,295.7 kt in 2021, equal to CRT activity data.
5. The apparent 72.8% zinc difference is a boundary mismatch: CRT 2.C.6 covers zinc from Waelz cakes in Waelz kilns (81.861 kt in 2021); BNS reports total raw zinc output (300.886 kt). These figures are not directly comparable.

### Interpretation rule and remaining work

Differences must first be classified as a unit, product-definition, process-boundary or methodology issue. Only residual differences between genuinely comparable measures may be discussed as possible activity-data inconsistency.

Core collection and priority NID/NIR method review are complete. The remaining non-blocking enrichment tasks are longer BNS series for clinker and steel, disaggregated primary-aluminium data, and optional public corroboration of the Kazzinc Waelz stream. They are listed in [Remaining data collection](data_collection_remaining_en.md).

## 3 October 2026 — corrected LEAP calculation

The user provided `Kazakhstan_IPPU_LEAP_results_corrected.xlsx`, the results workbook for the `Kazakhstan IPPU Decarbonization` area of the model implemented in LEAP 2026.5.0.1. Its Metadata sheet states that the results were computed using LEAP’s deterministic `Interp()` algorithm from the imported expressions; `scripts/analyze_leap_scenarios.py` reproduces them in Python. The unmodified file is retained under `data/raw/leap/` (SHA-256 `fd0e4648c9272366d164a2e2de1f45b2d5f529e4930db4eb484f78a58e62c299`) and registered in the source registry.

The workbook records a 2024 base year (Current Accounts use the latest inventory year, CRT 2025 for 2023, as a proxy), end year 2050, the `Non Energy Effect Loading` variable, linear `Interp()` expressions and AR5 100-year GWPs. Before the recalculation, two non-CO2 inputs were corrected: ferroalloy CH4, 36.894 t rather than 36,894 t; and nitric-acid N2O, 592.4 t rather than 592,400 t. The resulting CO2eq totals are 23,551.9 kt for Baseline in 2030 and 2050; 20,714.9 and 14,826.9 kt for Moderate; and 17,156.6 and 7,735.8 kt for Ambitious. The full table and figures are in the [scenario protocol](leap_scenarios_2023_2050_en.md).

## 18 October 2026 — LEAP units, parameters and wording

- In the LEAP import workbook the ferroalloy CH4 (branch 361) and nitric-acid N2O (branch 354) branches carry the template unit `Kilogramme`, but their values had been entered in tonnes (36.894 and 592.4). They are now written in kg: 36,894 and 592,400. CO2 branches remain in `Metric Tonne`. The workbook was regenerated with `scripts/fill_leap_import_template.py`; only these two branches changed.
- Base values and f2030/f2050 factors were moved to `data/metadata/leap_scenario_parameters.csv`, which both scenario scripts now read. The scenario-results CSV and Figures 4–5 are byte-identical to the previous versions.
- Documentation now states that the model is implemented in LEAP 2026.5.0.1 and computed using LEAP’s deterministic `Interp()` expressions (results reproduced in Python), and that 2024 Current Accounts use the latest inventory year (CRT 2025, 2023) as a proxy. The checks are listed in the [scenario protocol](leap_scenarios_2023_2050_en.md#verification).

## 27 November 2026 — sources for the Energy sector (IPCC 1)

The project is being extended from IPPU to the Energy sector (fuel combustion 1.A and fugitive emissions 1.B). The energy model is not built yet; this step only collects and extracts data.

**Extracted from files already held.** `scripts/extract_energy_crt.py --inventory crt2026` reads CRT 2026 (1990–2024) and writes four files to `data/processed/`:

| File | CRT tables | Content |
|---|---|---|
| `unfccc_energy_emissions_1990_2024_crt2026.csv` | Table1 | CO2, CH4, N2O and CO2eq (AR5: 28 and 265) by category 1.A, 1.B, 1.D |
| `unfccc_energy_fuel_combustion_1990_2024_crt2026.csv` | Table1.A(a)s1–s4, Table1.D | fuel consumption (TJ), implied emission factors and emissions by category and fuel |
| `unfccc_energy_reference_approach_1990_2024_crt2026.csv` | Table1.A(b), Table1.A(d) | production, imports, exports, stock change and apparent consumption by fuel; non-energy use |
| `unfccc_energy_fugitive_1990_2024_crt2026.csv` | Table1.B.1, Table1.B.2 | fugitive emissions and activity data |

Running the script without `--inventory` gives the same files for CRT 2025 (1990–2023, no suffix). Cells holding the notation keys NO, NE, NA or IE are left empty and listed in the `notation_keys` column.

Check: the CO2eq of categories 1, 1.A, 1.B and their first-level subcategories equals Summary2 in all 35 years. The 2024 sector total is 290,056.5 kt CO2eq (1.A 250,804.9; 1.B 39,251.6). In the CRT itself the total fuel-consumption cell of 1.A.3.b.iv is empty for 1991–2022.

**Downloaded on 27 November 2026.** 138 source files in new subfolders of `data/raw/`; the URL, date, size and SHA-256 of each are in `data/metadata/energy_source_manifest.csv`, and the source groups are in `data/metadata/source_registry.csv`.

| Folder | Content |
|---|---|
| `data/raw/bns/energy_balance/` | BNS fuel and energy balance: xlsx for 2021–2025 (Russian and English editions), RAR archives for 1999–2020 (2003 and 2005 missing), dynamic series |
| `data/raw/ipcc/` | 2006 IPCC Guidelines, Volume 2, chapters 1–4 |
| `data/raw/official/power/` | Ministry of Energy forecast balances of electricity and capacity for 2025–2031 and 2026–2032, KEGOC annual reports 2022–2025, BNS power-plant and heat statistics |
| `data/raw/official/energy_policy/` | gas-sector development plan 2025–2029, oil-refining concept to 2040, Ministry of Energy reports, Government-meeting briefing notes |
| `data/raw/bns/drivers/` | population, GDP, housing stock, vehicle fleet, freight and passenger turnover, gas networks, household fuel-consumption surveys of 2018 and 2022 |
| `data/raw/un_wpp_2024/` | UN WPP 2024, medium variant; Kazakhstan rows are in `data/processed/un_wpp_2024_kazakhstan_medium_1950_2101.csv` |
| `data/raw/literature/iea_kazakhstan_2022/` | IEA, Kazakhstan 2022 Energy Sector Review |

`scripts/extract_energy_balance.py` converts the English editions of the balance for 2021–2025 into `data/processed/bns_energy_balance_2021_2025.csv`. Rows are located by label because the row order and wording change between editions; labels are not harmonised across editions.

**Limitations and observations.**

- Legal acts were saved from zakon.uchet.kz because adilet.zan.kz cannot be downloaded automatically. Replace them with the official text before citing.
- Not found: a standalone official table of capacity by plant type and fuel (the figures are in the KEGOC reports), a standalone approved outlook for coal and oil production, and the text of the national project on coal generation (2026).
- The balance archives for 1999–2020 are not unpacked or parsed; the xls, doc and rar files in the `power` and `drivers` folders were not opened.
- In the balance editions, section totals do not always equal the sum of their rows: 2021, transformation input and energy-sector own use; 2022, transformation input and transport (rows give 360,613 TJ against a total of 322,318 TJ). There are no such differences for 2023–2025.
- Gas: primary consumption in the balance and apparent consumption in CRT 2026 match in volume (2022–2023) or are close (2024: 25,043.7 and 25,343.6 million m³), but the balance is higher in terajoules: its ratio of TJ to volume is 39.9–41.9 TJ per million m³ (the 2024 edition states a calorific value of 41.07), while the CRT uses 34.78.

### First comparison of the balance with the inventory (2023 and 2024)

`scripts/compare_energy_balance_crt.py` sums balance rows by 1.A category and fuel group, using the author crosswalk `data/metadata/energy_balance_crt_crosswalk.csv`, and compares them with fuel consumption in Table1.A(a) of CRT 2026. The result is `data/processed/bns_energy_balance_vs_crt_fuel_combustion_2023_2024_crt2026.csv`. Only fuels are compared; gas is also recalculated from the balance volume with the CRT conversion factor. The crosswalk has not been checked against the NID.

For 2024, chemicals, pulp and paper, food, non-metallic minerals, other industry, road and rail transport, domestic navigation, the commercial sector and households agree within 5%. The following differ: power and heat plants (the balance is 16.5% lower without autoproducers, which the balance does not assign to industries), other energy industries (−28.2%), petroleum refining (+27.5%), iron and steel (+13.3%), non-ferrous metals (−7.9%), other transportation (−91.1%) and agriculture (−65.2%). Category 1.A.5 has no fuel rows in the balance. The sharp fall of fuel use in non-ferrous metals between 2023 and 2024 (68.3 and 4.6 PJ in the CRT) is also present in the balance (68.6 and 4.2 PJ). Biomass: 2.2 PJ in the balance against 44.9 PJ in the CRT.

### Demand drivers and the power sector (27 November 2026)

- `scripts/extract_energy_drivers.py` → `data/processed/energy_demand_drivers_kz.csv`: 37 indicators for 1990–2050 from BNS files and UN WPP 2024 (population, GDP by industry, housing stock, vehicle fleet, transport, gas networks, the 2022 household survey). Indicators stated "as of 1 January of year Y" are stored under year Y−1; the original date is kept in the `reference_date_note` column. Series with breaks: vehicle fleet (growth of about 20% in 2023 with no explanation in the source), road freight and passenger turnover (change of method in 2010), population (census revisions in 2009 and 2021).
- `data/processed/power_sector_kz_sourced_values.csv`: 1,899 values for the electricity and heat sector, transcribed from the KEGOC annual reports for 2022–2025, the Ministry of Energy orders on the forecast balances for 2025–2031 and 2026–2032, BNS files and Government briefing notes. Each value carries its file, page or cell and the way it was checked: 1,583 were checked against the page image, 181 come from xlsx cells and 135 from the text layer only. Units and number formats are kept as in the source. Differences between sources are kept as separate rows with a note. The file was compiled by hand; there is no script for it in the repository.
- These sources do not give: generation by fuel in absolute terms, available capacity by plant type, efficiencies and capacity factors, a retirement schedule, or a load curve.
