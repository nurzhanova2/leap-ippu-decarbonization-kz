# Структура энергетической части модели LEAP

English version: [leap_energy_model_structure_en.md](leap_energy_model_structure_en.md).

Какие ветви создать в LEAP, чтобы добавить к модели IPPU сектор «Энергетика» (МГЭИК 1). Значения базового 2024 года и коэффициенты выбросов для каждой ветви — в `data/processed/leap_energy_branch_plan_2024_crt2026.csv` (строит `scripts/build_leap_energy_branch_plan.py`). Модель ещё не создана и в LEAP не проверялась; названия пунктов интерфейса ниже нужно сверить с программой.

## Принцип

- Базовый год 2024, горизонт 2050, ПГП AR5 — как в модели IPPU.
- Расход топлива по ветвям спроса взят из кадастра (CRT 2026, Table1.A(a)) по категориям 1.A и группам топлива. Поэтому выбросы от сжигания в базовом году равны кадастру: план покрывает 250 753 из 250 805 кт CO2-экв.
- Электроэнергия и тепло по тем же категориям взяты из баланса БНС за 2024 г.: в кадастре их нет.
- Электро- и теплостанции (1.A.1.a) — в преобразовании; утечки (1.B) — в разделе Non Energy, в том же виде, что и ветви IPPU.
- Граница с IPPU проведена как в кадастре: кокс-восстановитель, металлургические газы для агломерата, газ для аммиака и окатышей остаются в IPPU.

## Дерево спроса

Путь ветви: `Demand\<сектор>\<подсектор>\<топливо>`. В скобках — расход 2024 г., ПДж.

| Сектор | Подсектор (категория кадастра) | Топливные ветви |
|---|---|---|
| Energy industries own use | Petroleum refining (1.A.1.b) | Oil products (38.4), Electricity (9.4), Heat (11.2) |
| | Solid fuels and other energy industries (1.A.1.c) | Coal (123.1), Natural gas (62.1), Oil products (5.7), Electricity (43.5), Heat (19.4) |
| | Power and heat plants (собственные нужды станций) | Electricity (38.6), Heat (17.3) |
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

Всего 19 подсекторов и 81 топливная ветвь. Четыре ветви с расходом меньше 0.1 ПДж помечены в CSV как `minor`; их можно не создавать.

Переменные:

- на уровне подсектора — `Activity Level` = 1 (индекс, базовый год = 1); в сценариях индекс заменяется драйвером (население, ВВП, выпуск);
- на топливной ветви — `Final Energy Intensity` = расход топлива в ТДж на единицу индекса, то есть весь расход базового года.

## Преобразование

| Модуль | Процессы | Что задаётся |
|---|---|---|
| Transmission and distribution | Electricity, Heat | потери: 8.56% и 7.97% от отпуска |
| Electricity generation | Coal, Natural gas, Oil products, Biomass, Hydro, Wind, Solar, Biogas | доля в выработке, КПД, выработка 2024 г. |
| Heat production | Coal, Natural gas, Oil products, Biomass | доля в выработке, КПД, выработка 2024 г. |

Выработка электроэнергии в 2024 г. — 427.4 ПДж (118.7 млрд кВт·ч), из них тепловые станции 363.9 ПДж; тепло — 396.2 ПДж; расход топлива категории 1.A.1.a — 1 698.6 ПДж. Чистый импорт электроэнергии — 8.6 ПДж.

Два допущения, без которых баланс не раскладывается на модули:

1. Топливо тепловых станций делится между электроэнергией и теплом пропорционально их выработке. Поэтому КПД обоих модулей одинаков: 44.75%.
2. Выработка тепловых станций делится между видами топлива пропорционально расходу топлива.

Нефтепереработка, производство кокса и газопереработка как модули не создаются: их собственный расход топлива учтён в спросе (Energy industries own use), а потоки сырья для расчёта выбросов не нужны. Экспорт и импорт топлива поэтому в модели не воспроизводятся.

## Утечки

Путь ветви: `Non Energy\Fugitive\<источник>\<газ>`, переменная `Non Energy Effect Loading`, единицы как в IPPU: CO2 — `Metric Tonne`, CH4 и N2O — `Kilogramme`.

| Источник (категория кадастра) | Газы | 2024 г., кт CO2-экв. |
|---|---|---:|
| Coal mining underground (1.B.1.a.i) | CO2, CH4 | 4 676.2 |
| Coal mining surface (1.B.1.a.ii) | CO2, CH4 | 4 216.8 |
| Solid fuel transformation and other (1.B.1.b, 1.B.1.c) | CO2, CH4 | 1 750.6 |
| Oil (1.B.2.a) | CO2, CH4, N2O | 15 880.5 |
| Natural gas (1.B.2.b) | CO2, CH4 | 3 151.2 |
| Venting (1.B.2.c.i) | CO2, CH4 | 6 324.1 |
| Flaring (1.B.2.c.ii) | CO2, CH4, N2O | 3 244.9 |

План покрывает 39 244 из 39 252 кт CO2-экв. категории 1.B. В сценариях эти ветви привязываются к добыче угля, нефти и газа.

## Виды топлива

В модели 13 названий: Coal, Oil products, Natural gas, Biomass, Other fossil fuels, Gasoline, Diesel, LPG, Jet kerosene, Aviation gasoline, Electricity, Heat и первичные Hydro, Wind, Solar, Biogas для станций. Coal, Oil products и Biomass — группы топлива кадастра, а не отдельные виды. Если в списке топлив LEAP нет точного совпадения, подойдёт ближайшее: расход задаётся в тераджоулях, а коэффициенты выбросов берутся из плана, поэтому свойства топлива в LEAP на результат не влияют.

## Коэффициенты выбросов

Для каждой топливной ветви и каждого процесса в плане даны коэффициенты кадастра: CO2 (т/ТДж), CH4 и N2O (кг/ТДж). CO2 от биомассы биогенный и в итог не входит.

## Порядок работы

1. **Пробная ветвь.** Создать один подсектор целиком, например `Demand\Transport\Rail` с ветвями Diesel и Electricity, и добавить на ветвь Diesel эффекты CO2, CH4 и N2O. Выгрузить в Excel, заполнить, загрузить, сравнить результат с планом (62.6 ПДж; 4 640 кт CO2). Так проверяются единицы и названия переменных до того, как создано всё дерево.
2. **Всё дерево спроса** без эффектов, затем преобразование и утечки.
3. **Эффекты** на топливных ветвях и процессах: сначала CO2 (98.7% выбросов от сжигания), затем CH4 и N2O.
4. **Выгрузка в Excel** всех ветвей по сценариям — как для IPPU; заполнение скриптом; загрузка; сверка итогов базового года с кадастром.
5. **Сценарии** — после сверки базового года.

## Ограничения

- Соответствие строк баланса категориям кадастра авторское; NID 2026 его не приводит.
- В кадастре есть 51 кт CO2-экв. N2O в 1.A.1.c без расхода топлива и 7 кт CO2-экв. N2O в 1.B.1; в план они не вошли.
- Электроэнергия и тепло, не отнесённые к категориям кадастра (0.1 ПДж), в план не вошли.
- Мощности станций, коэффициенты использования и график нагрузки не заданы: выработка распределяется по долям процессов.
