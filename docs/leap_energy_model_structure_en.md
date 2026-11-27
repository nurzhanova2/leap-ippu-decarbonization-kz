# Structure of the energy part of the LEAP model

Русская версия: [leap_energy_model_structure.md](leap_energy_model_structure.md).

Which branches to create in LEAP to add the Energy sector (IPCC 1) to the IPPU model. Base-year 2024 values and emission factors for every branch are in `data/processed/leap_energy_branch_plan_2024_crt2026.csv` (built by `scripts/build_leap_energy_branch_plan.py`). The model has not been created or tested in LEAP yet; the interface terms below need to be checked against the program.

## Principle

- Base year 2024, horizon 2050, AR5 GWP values, as in the IPPU model.
- Fuel use in demand branches is taken from the inventory (CRT 2026, Table1.A(a)) by 1.A category and fuel group. Base-year combustion emissions therefore equal the inventory: the plan covers 250,753 of 250,805 kt CO2eq.
- Electricity and heat use by the same categories are taken from the BNS balance for 2024, because the inventory does not report them.
- Power and heat plants (1.A.1.a) are in Transformation; fugitive emissions (1.B) are under Non Energy, in the same form as the IPPU branches.
- The boundary with IPPU follows the inventory: reductant coke, metallurgical gases for sinter, and gas for ammonia and pellets stay in IPPU.

## Demand tree

Branch path: `Demand\<sector>\<subsector>\<fuel>`. Fuel use in 2024, PJ, in brackets.

| Sector | Subsector (inventory category) | Fuel branches |
|---|---|---|
| Energy industries own use | Petroleum refining (1.A.1.b) | Oil products (38.4), Electricity (9.4), Heat (11.2) |
| | Solid fuels and other energy industries (1.A.1.c) | Coal (123.1), Natural gas (62.1), Oil products (5.7), Electricity (43.5), Heat (19.4) |
| | Power and heat plants (own use of plants) | Electricity (38.6), Heat (17.3) |
| Industry | Iron and steel (1.A.2.a) | Coal (58.3), Oil products (6.5), Natural gas (4.9), Electricity (47.9), Heat (20.3) |
| | Non-ferrous metals (1.A.2.b) | Oil products (4.5), Biomass (0.1), Electricity (33.7), Heat (7.0) |
| | Chemicals (1.A.2.c) | Natural gas (17.9), Coal (6.5), Oil products (0.9), Biomass (0.0), Electricity (13.3), Heat (6.7) |
| | Pulp, paper and print (1.A.2.d) | Natural gas (1.1), Oil products (0.2), Coal (0.0), Electricity (0.8), Heat (0.8) |
| | Food, beverages and tobacco (1.A.2.e) | Natural gas (8.6), Oil products (3.6), Coal (1.2), Electricity (7.1), Heat (6.4) |
| | Non-metallic minerals (1.A.2.f) | Coal (33.0), Natural gas (8.9), Oil products (5.6), Electricity (8.6), Heat (1.9) |
| | Other industry (1.A.2.g) | Oil products (20.0), Natural gas (10.4), Coal (4.0), Biomass (1.5), Electricity (42.4), Heat (9.9) |
| Transport | Road (1.A.3.b) | Gasoline (216.9), Diesel (77.0), LPG (61.2), Electricity (0.1) |
| | Rail (1.A.3.c) | Diesel (62.6), Electricity (18.2) |
| | Domestic aviation (1.A.3.a) | Jet kerosene (14.7), Aviation gasoline (0.7) |
| | Domestic navigation (1.A.3.d) | Diesel (0.9), Gasoline (0.0) |
| | Pipelines and other (1.A.3.e) | Natural gas (17.9), Oil products (7.5), Electricity (2.7) |
| Other sectors | Residential (1.A.4.b) | Natural gas (216.2), Coal (108.3), Oil products (53.2), Biomass (5.9), Electricity (59.8), Heat (197.2) |
| | Commercial and public services (1.A.4.a) | Natural gas (38.4), Oil products (15.8), Coal (11.6), Biomass (3.5), Electricity (67.1), Heat (63.6) |
| | Agriculture, forestry and fishing (1.A.4.c) | Oil products (54.7), Biomass (5.1), Coal (5.0), Natural gas (5.0), Electricity (5.4), Heat (2.9) |
| | Not specified (1.A.5) | Oil products (50.2), Biomass (3.7), Coal (2.1), Other fossil fuels (0.3) |

There are 19 subsectors and 81 fuel branches. Four branches with less than 0.1 PJ are marked `minor` in the CSV and may be left out.

Variables:

- at the subsector level, `Activity Level` = 1 (index, base year = 1); in scenarios the index is replaced by a driver (population, GDP, output);
- at the fuel branch, `Final Energy Intensity` = fuel use in TJ per unit of the index, that is, all base-year use.

## Transformation

| Module | Processes | What is set |
|---|---|---|
| Transmission and distribution | Electricity, Heat | losses: 8.56% and 7.97% of supply |
| Electricity generation | Coal, Natural gas, Oil products, Biomass, Hydro, Wind, Solar, Biogas | share of output, efficiency, 2024 output |
| Heat production | Coal, Natural gas, Oil products, Biomass | share of output, efficiency, 2024 output |

Electricity output in 2024 is 427.4 PJ (118.7 billion kWh), of which thermal plants give 363.9 PJ; heat output is 396.2 PJ; fuel use of category 1.A.1.a is 1,698.6 PJ. Net electricity imports are 8.6 PJ.

Two assumptions are needed to split the balance into modules:

1. Fuel of thermal plants is divided between electricity and heat in proportion to their output. The efficiency of both modules is therefore the same: 44.75%.
2. Output of thermal plants is divided between fuels in proportion to fuel input.

Oil refining, coke production and gas processing are not created as modules: their own fuel use is counted in demand (Energy industries own use), and feedstock flows are not needed to calculate emissions. Fuel exports and imports are therefore not reproduced in the model.

## Fugitive emissions

Branch path: `Non Energy\Fugitive\<source>\<gas>`, variable `Non Energy Effect Loading`, units as in IPPU: CO2 in `Metric Tonne`, CH4 and N2O in `Kilogramme`.

| Source (inventory category) | Gases | 2024, kt CO2eq |
|---|---|---:|
| Coal mining underground (1.B.1.a.i) | CO2, CH4 | 4,676.2 |
| Coal mining surface (1.B.1.a.ii) | CO2, CH4 | 4,216.8 |
| Solid fuel transformation and other (1.B.1.b, 1.B.1.c) | CO2, CH4 | 1,750.6 |
| Oil (1.B.2.a) | CO2, CH4, N2O | 15,880.5 |
| Natural gas (1.B.2.b) | CO2, CH4 | 3,151.2 |
| Venting (1.B.2.c.i) | CO2, CH4 | 6,324.1 |
| Flaring (1.B.2.c.ii) | CO2, CH4, N2O | 3,244.9 |

The plan covers 39,244 of 39,252 kt CO2eq of category 1.B. In scenarios these branches are tied to coal, oil and gas production.

## Fuels

The model uses 13 names: Coal, Oil products, Natural gas, Biomass, Other fossil fuels, Gasoline, Diesel, LPG, Jet kerosene, Aviation gasoline, Electricity, Heat, and the primary sources Hydro, Wind, Solar and Biogas for plants. Coal, Oil products and Biomass are inventory fuel groups, not single fuels. If the LEAP fuel list has no exact match, the closest fuel will do: use is entered in terajoules and emission factors come from the plan, so the fuel's properties in LEAP do not affect the result.

## Emission factors

For every fuel branch and process the plan gives the inventory factors: CO2 (t/TJ), CH4 and N2O (kg/TJ). CO2 from biomass is biogenic and is not included in the total.

## Order of work

1. **Pilot branch.** Create one complete subsector, for example `Demand\Transport\Rail` with the branches Diesel and Electricity, and add the CO2, CH4 and N2O effects to the Diesel branch. Export to Excel, fill, import and compare the result with the plan (62.6 PJ; 4,640 kt CO2). This checks units and variable names before the whole tree exists.
2. **The whole demand tree** without effects, then Transformation and fugitive emissions.
3. **Effects** on fuel branches and processes: CO2 first (98.7% of combustion emissions), then CH4 and N2O.
4. **Export to Excel** of all branches by scenario, as for IPPU; filling by script; import; comparison of base-year totals with the inventory.
5. **Scenarios** after the base year is confirmed.

## Limitations

- The mapping of balance rows to inventory categories is an author mapping; the 2026 NID does not give one.
- The inventory holds 51 kt CO2eq of N2O in 1.A.1.c without fuel use and 7 kt CO2eq of N2O in 1.B.1; they are not in the plan.
- Electricity and heat not assigned to inventory categories (0.1 PJ) are not in the plan.
- Plant capacities, capacity factors and the load curve are not set: output is distributed by process shares.
