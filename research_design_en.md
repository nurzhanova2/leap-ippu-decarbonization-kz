# Research design: Kazakhstan IPPU, 1990–2024

Русская версия: [research_design_ru.md](research_design_ru.md).

## Working title

**Industrial process emissions in Kazakhstan: inventory harmonisation and exploratory LEAP pathways to 2050.**

Zarina Nurzhanova¹, Ayagoz Khamzina¹, Nurkhat Zhakiyev²˒¹  
¹ Astana IT University, Astana, Kazakhstan  
² Harvard University, Cambridge, USA

This is the title of the journal manuscript ([English](docs/manuscript_full_en.md), [Russian](docs/manuscript_full_ru.md)). The accepted IAMC 2026 abstract (talk on 18 November 2026, session NATIONAL-4) is titled "LEAP-Based modeling of Decarbonization pathways in the IPPU sector of Kazakhstan"; the manuscript follows its methodology (see [Archived conference design](#archived-conference-design-crt-2025)). The article combines a historical analysis of the national inventory with transparent LEAP IPPU scenario pathways from the 2024 base year to 2050. The pathways are not national forecasts or least-cost optimisation results.

## Motivation

Global integrated assessment models (IAMs) represent industrial process emissions coarsely: most of them barely represent subsectors such as cement or do not cover all their processes (Kermeli et al., 2019, p. 964), and the IPCC notes that top-down IAMs have not yet been able to represent the variety of industrial technologies and processes (Bashmakov et al., 2022, p. 1200). In most global IAMs, industry is typically described by aggregate sectors and regions rather than by the process-level activity data of national inventories, which matters most for resource-intensive economies in transition such as Kazakhstan.

## Objective

To assess the reliability and comparability of the activity data that underlie Kazakhstan's IPPU inventory as a basis for process-level LEAP modelling (the aim of the accepted abstract); for this, to characterise the dynamics of Kazakhstan's *Industrial Processes and Product Use* (IPPU) emissions in 1990–2024 using the CRT 2026 inventory submission, quantify the recalculations across three reporting cycles (CRF 2023, CRT 2025 and CRT 2026), assess the comparability of production statistics with inventory activity data at process level, and quantify exploratory LEAP process-emissions pathways for 2030 and 2050 from the CRT 2026 inventory 2024 base, testing them against literature-based factors and alternative activity growth.

## Article research questions

**Main question. How can harmonised official inventory data and production statistics support transparent exploratory decarbonisation pathways for IPPU process emissions in Kazakhstan?**

**RQ1. How did Kazakhstan's IPPU emissions and their composition change in 1990–2024?**

Report absolute emissions, annual changes and the contribution of IPCC categories: mineral industry (2.A), chemical industry (2.B), metal industry (2.C), non-energy products from fuels and solvent use (2.D), electronics (2.E), substitutes for ozone-depleting substances (2.F), other product manufacture and use (2.G) and other (2.H).

**RQ2. How do recalculations across three reporting cycles (CRF 2023, CRT 2025 and CRT 2026) change the historical series and the model base?**

Compare the three submissions for the common years 1990–2021, and CRT 2025 with CRT 2026 also for 2022–2023, by category and subcategory; quantify absolute and relative differences and identify the subcategories and reasons behind the recalculations. CRT 2025 and CRT 2026 use AR5 GWPs, so their differences are recalculations. CRF 2023 uses AR4 GWPs (Forster et al., 2007, Table 2.14, p. 212); its CO2eq totals are recalculated from gas components, and the like-for-like comparison is made for CO2, which does not depend on GWPs, for the same categories (2.A–2.C).

**RQ3. To what extent do apparent differences between national statistics and inventory activity data arise from product and process boundaries?**

Priority processes: cement clinker, lime, pig iron and steel, ferroalloys, primary aluminium and zinc; other products are added only where comparable series exist.

**RQ4. How do included process emissions evolve to 2030 and 2050 under exploratory mitigation factors, literature-based factors and alternative activity growth?**

## Expectations and findings

| Expectation | Finding (journal version, CRT 2026) |
|---|---|
| 1. IPPU emissions fell during the 1990s and later recovered, with trajectories differing by category. | Confirmed: 18,018 kt CO2eq in 1990, 7,705 kt CO2eq in 1996 and 25,790 kt CO2eq in 2024. The share of metal industry fell from 76.3% to 47.6% and that of mineral industry rose from 16.1% to 35.8%. |
| 2. Recalculations between inventory submissions are material for the historical series and the model base. | Partly confirmed. CRF 2023 → CRT 2025: CO2 of 2.A–2.C differs by less than 0.3% in 27 of 32 years, by up to −3.72% (2015), mainly through 2.A.4. CRT 2025 → CRT 2026: lower in every year, by 20.8% in 1990; the sinter recalculation accounts for 94.1% of the difference in 1990 and 85.2% in 2023. |
| 3. Apparent BNS–inventory differences can result from product definitions or process boundaries, not only from data errors. | Confirmed: clinker, lime, crude steel and ferroalloys agree exactly in 2021, reflecting the shared BNS source rather than independent verification; the differences for pig iron and zinc reflect plant- and stream-level boundaries; aluminium has no valid comparison. |
| 4. The magnitude of exploratory mitigation depends on the stated factors, activity growth and the model boundary. | From 22,088 kt CO2eq, Moderate gives 20,006 and 15,463 kt CO2eq and Ambitious 17,247 and 9,979 kt CO2eq in 2030 and 2050, with 2.A.4 kept without mitigation. If activity grows by no more than about 1.5% per year, the factors matter about 2.2–2.7 times more than growth in 2050 (1.4 times at the 2012–2024 physical-output rate of 2.2% per year); with the mineral-group factors, 2.A.4 would supply about one fifth of the avoided emissions. |

## Contribution

The study:

1. uses the latest inventory submission (CRT 2026, 1990–2024), compares it with the two previous reporting cycles (CRF 2023 and CRT 2025) and quantifies how recalculations change the historical series and the model base;
2. works at process level, with activity data and intensities for 15 branches, and tests their comparability with national statistics without equating cement with clinker or national output with a narrow technological stream;
3. applies mitigation factors to all major mineral, metal and chemical process branches and tests them against published pathways;
4. separates activity growth from process intensity and shows which of the two dominates the 2050 outcome; and
5. provides a transparent, versioned input dataset, scripts, a LEAP import workbook and a checked reference library.

The closest precedent is Khamzina et al. (2026), a study by colleagues from the authors' group; the comparison is stated neutrally in the Introduction of the manuscript and is to be agreed with the co-authors.

## Scope and rules

- **Geography:** Kazakhstan.
- **Inventory:** CRT 2026 and NID 2026 (submitted 16 April 2026); CRF 2023 and CRT 2025 are used only to quantify recalculations.
- **Period:** 1990–2024 for historical emissions; 1990–2021 for the comparison of three reporting cycles and 1990–2023 for CRT 2025 vs CRT 2026; 2021 for the BNS comparability check.
- **Sector:** IPCC sector 2 (IPPU). Energy-combustion emissions are excluded and are not added to IPPU without a separate explanation.
- **Emissions unit:** kt CO2eq with AR5 GWP100 (CO2 = 1, CH4 = 28, N2O = 265); CRF 2023 with AR4 GWP100 (CH4 = 25, N2O = 298), compared with CRT through CO2.
- **Activity unit:** physical product units, mainly tonnes per year; monetary BNS series are not used as activity data.
- **Comparability:** compare only identical product definitions and process boundaries.
- **Scenario period:** 2024–2050; Current Accounts are the CRT 2026 values for 2024 (reported data, no proxy).
- **Scenario boundary:** 15 process-emission branches of mineral, metal and chemical industry, 22,088.3 kt CO2eq or 85.6% of IPPU emissions in 2024. F-gases, non-energy products from fuels and solvent use, lead, CH4 from sinter, aluminium PFCs and other product use are excluded; industrial fuel combustion is outside IPPU.

## Calculations

For a valid like-for-like comparison:

\[
\Delta_{abs}=X_{UNFCCC}-X_{BNS}
\]

\[
\Delta_{\%}=\frac{X_{UNFCCC}-X_{BNS}}{X_{BNS}}\times100
\]

Do not calculate a percentage when the BNS value is zero or missing. Do not treat `NE`, `NO`, `NA`, `IE`, or confidential entries as zero.

Scenario branches follow `Interp(2024, base, 2030, base × f2030, 2050, base × f2050)`. In the sensitivity runs, emissions = activity × intensity × f(t), multiplied by the emissive share s for 2.A.4.d.

## LEAP scenario stage

The model is implemented in LEAP 2026.5.0.1; results are computed using LEAP’s deterministic Interp() expressions and reproduced in Python. The [scenario protocol](docs/leap_scenarios_2023_2050_en.md) documents the CRT 2026 base, the main scenarios, the literature-based factors, the growth variants and the sensitivity analysis. The LEAP import workbook for the journal version is `outputs/leap_ippu_import/Kazakhstan_IPPU_LEAP_import_crt2026.xlsx`; the scripts and reproduction commands are listed in the [README](README.md).

## Archived conference design (CRT 2025)

The abstract and the first conference materials used CRT 2025 (1990–2023), compared it with CRF 2023 (1990–2021) and set the 2024 Current Accounts to the CRT 2025 values for 2023 as a proxy (23,551.9 kt CO2eq). Their research questions were:

1. How did total IPPU emissions and their composition change in Kazakhstan during 1990–2023?
2. How do IPPU estimates differ between CRF 2023 and CRT 2025 in overlapping years, once the non-comparability of AR4 and AR5 GWP frameworks is made explicit?
3. To what extent do apparent BNS–UNFCCC differences for key IPPU processes arise from product definitions and process boundaries rather than data inconsistency?
4. Under explicitly stated, exploratory emissions-reduction assumptions, how do included IPPU process emissions evolve to 2030 and 2050 relative to a flat 2024 baseline?

Their scenarios gave 23,552 kt CO2eq (Baseline), 20,715 and 14,827 kt CO2eq (Moderate) and 17,157 and 7,736 kt CO2eq (Ambitious) in 2030 and 2050. The talk itself (18 November 2026) uses the CRT 2026 data with the same methodology; see the [speaker script](docs/presentation_speaker_script_en.md). The CRT 2025 CSV files, Figures 1–5 and texts are kept unchanged for traceability to the abstract; see the [conference Results and Discussion draft](docs/manuscript_historical_results_discussion_en.md) and the conference sections of the [scenario protocol](docs/leap_scenarios_2023_2050_en.md).
