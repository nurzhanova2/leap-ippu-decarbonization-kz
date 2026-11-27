# Energy sector: how the inventory estimates fuel combustion and fugitive emissions

Русская версия: [energy_methodology_review.md](energy_methodology_review.md).

Review of Chapter 3 of the 2026 NID (Republic of Kazakhstan 2026b; inventory for 1990–2024), made to compare the inventory with the BNS fuel and energy balance and to build the energy part of the LEAP model. PDF page numbers equal printed page numbers. Quotations were checked against the text layer; numbers from the tables on pp. 54, 64, 68, 73, 76, 85 and 86 were checked against the page image, and the others come from the text layer only.

## What the NID states

| Question | Statement | Pages |
|---|---|---|
| Activity data source | BNS fuel and energy balance (annual since 1999); statistical handbooks for 1991–1998 and the USSR balance for 1990. No form number is named | 54, 60, 70, 81, 94 |
| Method for 1.A.1, 1.A.2, 1.A.4, 1.A.5 | Tier 1, fuel in physical units, IPCC 2006 default calorific values and emission factors. The exception is domestic heating oil, 42.8 TJ per thousand tonnes | 60, 70, 80, 93 |
| National CO2 emission factors | Not developed; development is planned | 83 |
| Road transport | COPERT 5.3 with default settings; official statistics have no data on motorcycles, so expert estimates are used | 105, 107–108 |
| Other transport | Tier 1 | 122–132 |
| 1.A.5 | The balance row "Other consumption"; the NID notes substantial errors in it | 55, 84 |
| Motor fuels in stationary categories | Gasoline, kerosene and diesel used by mobile sources in 1.A.1, 1.A.2, 1.A.4 and 1.A.5 are moved to transport (1.A.3) | 63, 70, 81, 94 |
| Coke production | In Energy, 1.A.1.c; CRT 2.C.1.f carries the key IE | 222 |
| Coke as a reductant | In IPPU only, excluded from Energy | 81 |
| Blast furnace gas, coke oven gas and coke breeze for sinter | In IPPU only (2.C.1.d) | 230 |
| Natural gas for ammonia | In IPPU (2.B.1), subtracted from 1.A.2.c | 210 |
| Natural gas for pellets | In IPPU (2.C.1.e); the NID names the Energy category it was subtracted from in three different ways: 1.A.2.g, 1.A.2.a and 1.A.1 | 81, 233 |
| Recovered coal-mine methane | Assumed burned for own needs, counted in 1.A.1.c | 149, 174 |
| Fugitive emissions from coal mining (1.B.1) | Tiers 1 and 2; partly country-specific factors | 142–156 |
| Fugitive emissions from oil and gas (1.B.2) | Tier 1, IPCC 2006 factors; activity data from the balance and BNS bulletins; no direct measurements | 156–175 |
| Recalculations in CRT 2026 | 1.A.1 and 1.A.4: updated BNS data; 1.A.2: analysis of the boundary with IPPU; road transport: move to COPERT; 1.B.1: new factors. No magnitudes by category are given | 36, 71, 82–83, 95, 107, 155–156 |

Data problems named by the NID itself (pp. 54–55): the set of enterprises reporting fuel use changes from year to year; gas trade data for 2019–2021 differ between the Ministry of Energy and BNS; solid fuel data quality has fallen since 2014; the row "Other consumption" contains errors.

## What the NID does not address

- Where fuel used by industrial power plants and boiler houses (autoproducers) is reported. The NID says only that the country has 179 power plants "of various capacity and ownership" (p. 63).
- The composition of solid fuels in 1.A.1.c and of refinery fuel in 1.A.1.b; the reason for the fall of 1.A.1.b in 2024.
- The reason for the fall of 1.A.2.b from 6,610 to 402 kt CO2 between 2023 and 2024 (p. 76; the review recommendation to explain 1.A.2 trends is not yet implemented, p. 97). The fall is also present in the BNS balance: 68.6 and 4.2 PJ of fuel in non-ferrous metals.
- The source of biomass data and the jump of biomass in 1.A.1 from 0.4 to 26.5 PJ between 2022 and 2023 (p. 64).
- The natural gas calorific value of 34.78 TJ per million m³ used in the CRT: it does not appear in the Energy chapter.
- The low implied CO2 factor of motorcycles.
- How the statistical difference of the balance is treated.
- The split of the 2023 recalculation (+7% against CRT 2025) by category.

## Implications for comparing the balance with the inventory

- Differences in terajoules are expected even with identical tonnes: the inventory takes physical units and default calorific values, not the balance's own conversion. Fuel-level comparison is better made in physical units.
- Sector rows in the balance will exceed the stationary inventory categories by the motor fuel moved to transport.
- The balance exceeding the inventory in iron and steel is consistent with coke and metallurgical gases being moved to IPPU. The NID does not give the quantities moved.
- The row "Other consumption" in the English editions of the balance for 2023–2025 ("Not listed in other categories" in the other-sectors section) holds no fuel, while the inventory shows 56.3 PJ in 1.A.5 for 2024 (pp. 85–86). Where the inventory takes these quantities from has not been established.
- The mapping of balance rows to inventory categories (`data/metadata/energy_balance_crt_crosswalk.csv`) remains an author mapping: the NID gives no such mapping.

## Inconsistencies inside the NID

The change of 1.A.1 against 1990 is +9.7% in Table 3.1 (p. 48) and +12.1% in the text (p. 64). In the table on p. 68 the 2021 value of 1.A.1.b is written as "1909,02". The method paragraphs for 1.A.4 and 1.A.5 (pp. 93–94) are carried over from other sections and refer to manufacturing.
