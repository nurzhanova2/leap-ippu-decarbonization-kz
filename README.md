<div align="center">

# LEAP-Based modeling of Decarbonization pathways in the IPPU sector of Kazakhstan

### Historical evidence, exploratory LEAP pathways and reproducible research materials

**Language:** [Русский](README_ru.md) · [English](README.md)

Zarina Nurzhanova¹, Ayagoz Khamzina¹, Nurkhat Zhakiyev²˒¹  
¹ Astana IT University, Astana, Kazakhstan  
² Harvard University, Cambridge, USA

[![Status — journal manuscript drafted](https://img.shields.io/badge/status-journal%20manuscript%20drafted-2e7d32)](docs/manuscript_full_en.md)
[![Coverage — Kazakhstan, 1990–2024](https://img.shields.io/badge/coverage-Kazakhstan%2C%201990–2024-1565c0)](docs/manuscript_full_en.md)
[![Sector — IPCC 2 IPPU](https://img.shields.io/badge/sector-IPCC%202%20IPPU-6a1b9a)](data/metadata/bns_ippu_category_crosswalk.csv)
[![LEAP — expressions verified](https://img.shields.io/badge/LEAP-expressions%20verified-2e7d32)](docs/leap_scenarios_2023_2050_en.md)

</div>

> [!IMPORTANT]
> **Journal version.** The analysis uses Kazakhstan's 2026 inventory submission (CRT 2026, 1990–2024), compares it with the CRF 2023 and CRT 2025 reporting cycles, and builds a LEAP model with a 2024 base of 22,088 kt CO2eq (85.6% of IPPU emissions in 2024). The full manuscript draft is available in English and Russian: [manuscript_full_en.md](docs/manuscript_full_en.md) · [manuscript_full_ru.md](docs/manuscript_full_ru.md). The conference version on CRT 2025 is kept unchanged as an archive (see [below](#archived-conference-version-crt-2025)). Results are reported only for the explicitly defined process-emissions boundary.

## Why this project

Emissions from *Industrial Processes and Product Use* (IPPU) are a material, but not always directly comparable, component of Kazakhstan’s national greenhouse-gas inventory. This project brings together official UNFCCC submissions and BNS production statistics to:

```text
collect sources → extract series → verify definitions → compare data → set 2024 base year → test exploratory pathways
```

Global integrated assessment models (IAMs) represent industrial process emissions coarsely, by aggregate sectors rather than by the process-level activity data reported in national inventories. Following the accepted IAMC 2026 abstract, the project assesses the reliability and comparability of these activity data — against national statistics and across three reporting cycles — as a basis for process-level LEAP modelling. The answer lies in matching the product and the boundary.

The project separates verified historical evidence from scenario assumptions. It reports a transparent selected process-emissions boundary, not a forecast for the entire national IPPU sector.

## What is ready (journal version)

| Component | Coverage | Status |
|---|---|---|
| Historical IPPU emissions | CRT 2026, 1990–2024 | complete |
| Three reporting cycles | CRF 2023 (AR4) → CRT 2025 → CRT 2026 (AR5), 1990–2021; CRT 2025 → CRT 2026 also for 2022–2023 | complete |
| Activity-data comparability | clinker, lime, iron and steel, ferroalloys, aluminium, zinc | complete |
| LEAP scenarios, 2024–2050 | Baseline, Moderate, Ambitious on the CRT 2026 inventory 2024 base | computed with LEAP Interp() expressions |
| LEAP import workbook | CRT 2026 Current Accounts and scenario expressions | expressions, units and AR5 totals verified |
| Literature-based factors | low, central and high factors by process | complete |
| Activity growth and sensitivity | five growth variants, one-at-a-time analysis | complete |
| References | 49 entries with DOI where available | checked against Crossref, source PDFs or verified abstracts |
| Full manuscript | authors, abstract, sections 1–5, 12 tables, 7 figures | draft, English and Russian |
| Number check | manuscript and speaker script against CSV, RU/EN parity, tables, figures and references | `scripts/check_manuscript_numbers.py` |
| Research design | research questions, scope and contribution for CRT 2026 | updated |

## Core methodological rule

> [!WARNING]
> A numerical difference does not by itself demonstrate poor data quality. Units, product definitions, process boundaries and inventory methodology must be checked first.

For example, Portland-cement output cannot be directly compared with clinker activity data, and total BNS raw-zinc output cannot be directly compared with the narrow Waelz-process zinc flow reported in CRT. These cases are documented in the [NID/NIR review](docs/process_methodology_review_en.md).

## Quick start

### 1. Navigate the project

| To… | Read |
|---|---|
| read the journal manuscript | [full manuscript](docs/manuscript_full_en.md) |
| check the references | [BibTeX library](docs/references.bib) and [check log](data/metadata/references_check.csv) |
| understand the research questions and contribution | [research design](research_design_en.md) |
| verify data provenance and hashes | [acquisition log](docs/data_acquisition_log_en.md) |
| verify process boundaries, activity data and recalculations | [NID/NIR review](docs/process_methodology_review_en.md) |
| review the literature | [literature review](docs/literature_review_en.md) |
| review scenario assumptions, results, sensitivity and limits | [scenario protocol](docs/leap_scenarios_2023_2050_en.md) |
| review the literature basis of the scenario factors | [scenario rationale](docs/scenario_rationale_en.md) |
| import or verify the model in LEAP | [LEAP exchange files](outputs/README.md) |
| locate all documents | [documentation index](docs/README_en.md) |
| understand the data layout | [data registry](data/README_en.md) |

### 2. Reproduce the journal version

Raw files are kept in `data/raw/`; derived CSV files are kept in `data/processed/`. Scripts read the originals and write outputs separately; they do not modify files in `data/raw/`.

- **Raw data.** The primary files are not distributed with the repository. Download them from the URLs in [`source_registry.csv`](data/metadata/source_registry.csv), save them under the listed `raw_file_path` and check them against the SHA-256 recorded there. The CRT 2026 archive has to be downloaded manually from the UNFCCC website.
- **Requirements.** Python 3.11 with `openpyxl` and `matplotlib`; `pypdf` and `PyMuPDF` are needed only for the PDF utilities.

```bash
python scripts/extract_ippu_emissions.py                      # CRF 2023 and CRT 2025 (archived file)
python scripts/extract_ippu_emissions.py --inventory crt2026
python scripts/extract_ippu_activity_data.py --inventory crt2026
python scripts/extract_crt_subcategory_emissions.py --inventory crt2025
python scripts/extract_crt_subcategory_emissions.py --inventory crt2026
python scripts/extract_crt_2a4_subcategories.py --inventory crt2026
python scripts/compare_unfccc_versions.py --pair crt2025_crt2026
python scripts/compare_unfccc_versions.py --pair three_submissions
python scripts/analyze_ippu_timeseries.py --inventory crt2026
python scripts/build_leap_parameters.py --inventory crt2026
python scripts/fill_leap_import_template.py outputs/leap_ippu_import/Kazakhstan_IPPU_LEAP_final_import.xlsx outputs/leap_ippu_import/Kazakhstan_IPPU_LEAP_import_crt2026.xlsx --parameters data/metadata/leap_scenario_parameters_crt2026.csv
python scripts/analyze_leap_scenarios.py --inventory crt2026
python scripts/analyze_leap_sensitivity.py
python scripts/check_manuscript_numbers.py
```

The outputs carry the suffix `_crt2026`. Without `--inventory`, the scripts reproduce the archived conference version.

## Structure

```text
.
├── data/
│   ├── raw/          # immutable primary files (local only)
│   ├── processed/    # reproducible CSV extractions, comparisons and scenario results
│   └── metadata/     # source registry, parameters, literature factors and crosswalk
├── docs/              # bilingual documentation, manuscript and references.bib
├── figures/            # Figures 1–7 and index
├── outputs/            # LEAP import workbooks
├── scripts/           # extraction, comparison, scenarios and quality control
├── research_design_ru.md
└── research_design_en.md
```

## Sources

- UNFCCC: Kazakhstan CRT 2026 and NID 2026 (journal version); CRT 2025, CRF 2023, NID 2025 and NIR 2023 (comparison and archive);
- Bureau of National Statistics of the Republic of Kazakhstan (BNS);
- IPCC 2006 Guidelines and 2019 Refinement, Volume 3 (IPPU); IPCC AR5 GWP100 (CRT) and AR4 GWP100 (CRF 2023);
- published pathways for the scenario factors (IEA, IPCC AR6, EU BREF, industry roadmaps, Kazakhstan studies), listed in [references.bib](docs/references.bib).

The complete source register, coverage and limitations are available in [metadata](data/metadata/README_en.md).

## Journal version: main scenarios (CRT 2026)

| Scenario | 2030, kt CO2eq | 2050, kt CO2eq |
|---|---:|---:|
| Baseline | 22,088 | 22,088 |
| Moderate mitigation | 20,006 | 15,463 |
| Ambitious mitigation | 17,247 | 9,979 |

The base is the CRT 2026 inventory 2024 base: 22,088 kt CO2eq, 85.6% of IPPU emissions in 2024. The values exclude F-gases, aluminium PFCs, several minor IPPU sources and industrial-combustion emissions. Category 2.A.4 is kept at f = 1.00 (no identified lever); with the mineral-group factors for 2.A.4, a sensitivity variant, the 2050 values would be 13,896 and 7,236 kt CO2eq. The literature-based factors, the activity-growth variants and the sensitivity analysis are reported in the [manuscript](docs/manuscript_full_en.md) and the [scenario protocol](docs/leap_scenarios_2023_2050_en.md#journal-version-crt-2026-inventory-2024-base).

## Main findings (journal version)

1. **Trend.** According to CRT 2026, IPPU emissions fell from 18,018 kt CO2eq in 1990 to 7,705 kt CO2eq in 1996 and rose to 25,790 kt CO2eq in 2024, 43.1% above 1990. The share of mineral industry rose to 35.8% and that of F-gases to 12.0%.
2. **Three reporting cycles.** Compared in CO2 for the same categories (2.A–2.C), CRT 2025 differs from CRF 2023 by less than 0.3% in 27 of the 32 years of 1990–2021; the largest difference is −3.72% in 2015. CRT 2026 is lower than CRT 2025 in every year, by 20.8% in 1990, mainly because of sinter; growth from 1996 to 2023 is 210.0% instead of 118.4%. Historical series and model bases are comparable only within one submission.
3. **Comparability.** In 2021, clinker, lime, crude steel and ferroalloys agree exactly between BNS and the inventory, because the inventory uses BNS data: the agreement shows provenance and matching boundaries, not independent verification. The zinc difference compares national output with one stream, and the 11.8% pig-iron difference is not an established inconsistency.
4. **Scenarios.** From 22,088 kt CO2eq, Moderate reaches 20,006 and 15,463 kt CO2eq and Ambitious 17,247 and 9,979 kt CO2eq in 2030 and 2050. Literature-based central factors imply slower reductions before 2030 and a lower 2050 level (14,009 kt CO2eq), mainly through deeper reductions in iron and steel; the two factor sets differ by branch.
5. **Category 2.A.4.d.** The use of limestone and dolomite, a residual inventory estimate without an identified end use, is kept without mitigation in the main scenarios; with the mineral-group factors, 2.A.4 would supply about one fifth of the avoided emissions (18.5–22.0%).
6. **Factors versus growth.** If activity grows by no more than about 1.5% per year, the remaining-emissions factors matter about 2.2–2.7 times more than growth in 2050; at the 2012–2024 growth of the physical-output index (2.2% per year) they matter 1.4 times more, and at about 2.8% per year the two have equal effects. The change from the CRT 2025 proxy base to the CRT 2026 base lowers the scenario values by 6.5–8.6%. In 2030, growth matters more.

## Conference talk (IAMC 2026)

Accepted abstract: *LEAP-Based modeling of Decarbonization pathways in the IPPU sector of Kazakhstan*, session NATIONAL-4, 18 November 2026. The talk uses the CRT 2026 data with the methodology of the abstract, except that category 2.A.4 is kept without mitigation, as in the journal version; the abstract numbers (CRT 2025) are kept below for traceability.

Materials: [abstract](docs/abstract_draft_en.md) · [speaker script, Q&A and backup slides](docs/presentation_speaker_script_en.md) · [Google Slides presentation](https://docs.google.com/presentation/d/1MO3Ly5cWBq1vKcamaa5fa2bCgeq9VQpp85bNB47nBWk/edit?usp=sharing) · [full manuscript](docs/manuscript_full_en.md).

## Archived conference version (CRT 2025)

The abstract and the first conference materials used CRT 2025 (1990–2023) and the CRT 2025 values for 2023 as a proxy for 2024. Their CSV files, Figures 1–5 and texts are kept unchanged.

| Scenario | 2030, kt CO2eq | 2050, kt CO2eq |
|---|---:|---:|
| Baseline | 23,552 | 23,552 |
| Moderate mitigation | 20,715 | 14,827 |
| Ambitious mitigation | 17,157 | 7,736 |

Materials: [conference Results and Discussion draft](docs/manuscript_historical_results_discussion_en.md) · [scenario protocol, conference sections](docs/leap_scenarios_2023_2050_en.md) · [conference abstract](docs/abstract_draft_en.md) · [article analysis](docs/article_analysis_en.md) · [preliminary results](docs/preliminary_results_en.md).

## Remaining work before submission

1. Complete the title page: corresponding author, funding, author contributions (CRediT) and conflicts of interest (authors and affiliations are added).
2. Choose the target journal and adapt the manuscript to it: reference style (currently APA 7), length, figure formats and highlights.
3. Complete the co-author review of the manuscript, including the comparison with Khamzina et al. (2026) in Sections 1 and 4.3.
4. Prepare the repository for the Data availability statement: add `requirements.txt`, update the statuses in the source registry and the BNS–IPPU crosswalk.
5. Clarify the activity data of category 2.A.4.d and its possible overlap with lime production with the inventory compilers.
6. Optionally, import the CRT 2026 workbook into desktop LEAP and compare the results with the reproduced values.

## Use status

The materials support a research article and future model development. When using a figure, cite the primary UNFCCC/BNS source and retain the submission year, units and GWP framework recorded in the table.
