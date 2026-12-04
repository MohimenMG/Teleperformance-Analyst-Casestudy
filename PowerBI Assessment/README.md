# HR Analytics — Power BI Assessment

Analysis of 1,470 employee records to identify attrition drivers and quantify annual retention exposure: descriptive (where attrition happens) → diagnostic (why) → prescriptive (what it costs and what to do).

> **Revision note.** The original submission (`EmplyeeAttrtion_TPAssessment.pbix`, baseline commit `36be4ed`) is kept unchanged. The Power BI **project** (`EmplyeeAttrtion_TPAssessment.pbip`) has been rebuilt with a cleaner star schema, generic measures and a redesigned 5-page report. Both are regenerated from `tools/`.

## Files

| File | Description |
| :--- | :--- |
| `EmplyeeAttrtion_TPAssessment.pbip` | Power BI project (open this) — model in TMDL, report in PBIR |
| `EmplyeeAttrtion_TPAssessment.pbix` | Original submission, unchanged |
| `tools/build_model.py` | Generates the semantic model (Power Query, tables, relationships, measures) |
| `tools/build_report.py` | Generates the 5 report pages |
| `sql_query.sql` | Task 7 — attrition count and avg income by Department × JobRole |
| `test_sql_query.py` | Builds the same tables in SQLite, runs `sql_query.sql`, asserts the result |
| `python_workingyears_buckets.py` | Task 8 — Junior / Mid / Senior experience levels |
| `Attrition_Executive_Deck.pdf` | 5-minute executive presentation |

## Data model (star schema, one row per employee)

| Table | Rows | Role |
| :--- | ---: | :--- |
| `FactEmployee` | 1,470 | Numeric facts, `AttritionFlag` (0/1), band attributes (Age, Income, Tenure, Experience, Distance, Promotion gap) |
| `DimDepartment` | 3 | Natural key `Department` |
| `DimJobRole` | 9 | Natural key `JobRole` — one row per role |
| `DimJobLevel` | 5 | Level 1–5 with labels (Entry … Executive) |
| `DimStockOption` | 4 | Level 0–3 with labels |
| `DimEducation` / `DimEducationField` | 5 / 6 | Education level labels / field |
| `DimEmployeeProfile` | 36 | Kimball **junk dimension**: Gender, MaritalStatus, BusinessTravel, OverTime |
| `DimRatings` | ~650 | Kimball **junk dimension**: the six 1–4 survey/performance scores with labels |
| `Replacement Cost Multiplier` | 16 | What-if parameter (0.5×–2.0×, default 1.3×) |
| `Attrition Driver` | 19 | Field parameter powering the Driver Explorer page |

Changes from the original model:
- `DimJobRole` no longer bundles JobLevel / StockOptionLevel / StandardHours (93 rows → 9); those became their own dimensions.
- Junk dimensions kept only where Kimball intends them (unrelated low-cardinality flags) and named as such.
- `PerformanceRating` restored (it was dropped from the original model); constant columns `EmployeeCount`, `Over18`, `StandardHours` removed.
- Source path is a parameter (`SourceFile`) instead of a hard-coded path on the author's laptop.
- Fixed the *Daily Rate Tiers* bug (`= 1150` instead of `< 1150`); rate tiers with no signal were dropped.
- Band columns sort in logical order (sort-by columns), keys are hidden, implicit measures are disabled.

## Measures (display folders in `_Measures`)

| Folder | Measures |
| :--- | :--- |
| 1 Core | Headcount, Leavers, Stayers, Attrition Rate |
| 2 Baseline | Company Attrition Rate (`REMOVEFILTERS` — a fixed 16.1% benchmark), Rate vs Company (pp), Attrition Risk Index |
| 3 Pay & Tenure | Avg Monthly Income (all / leavers / stayers), Income Gap, Avg Years at Company (all / leavers / stayers) |
| 4 Impact | Expected Leavers, **Avoidable Leavers**, Replacement Cost Multiplier Value, **Retention Exposure** |
| 5 Headline KPIs | Overtime / No-Stock-Option rate, avoidable leavers and exposure, Overtime Multiplier, union headcount |

`Avoidable Leavers = Leavers − Headcount × Company Attrition Rate` and
`Retention Exposure = Avoidable Leavers × avg leaver annual pay × multiplier` are written **once** and work for any slice
(the original had a copy per driver, and its baseline shifted when a slicer was applied).

## Report pages

1. **Executive Overview** — KPI strip; attrition rate by department, job role (vs company line); leavers by role; age, tenure and income trends.
2. **Driver Explorer** — choose any of 19 drivers; rate chart vs company line and an impact table (avoidable leavers, pay gap, exposure); adjustable replacement-cost multiplier.
3. **Overtime & Stock Options** — the two focus drivers, their interaction with stock option and job level, pay gaps.
4. **Outliers & Trends** — per-employee scatter (income × tenure, leavers in red); promotion gap, job satisfaction, commute distance.
5. **Recommendations** — prioritised actions with the numbers behind them.

A synced slicer bar (Department, Job Role, Job Level, Gender, Marital Status, Age Group) sits on pages 1–4.

## Key findings

- **Company attrition:** 16.1% (237 of 1,470).
- **Overtime:** 30.5% vs 10.4% without overtime (2.9×) — ~60 avoidable leavers, **$4.38M / yr** at 1.3× salary.
- **No stock options:** 24.4% — ~52 avoidable leavers, **$3.80M / yr**. The groups overlap (865 employees in either), so exposures are not additive.
- **Who leaves:** Sales Representatives (39.8%), under-30s (27.9%), first two years of tenure (29.8%), monthly income under $5K (21.8%).
- **Pay gap caveat (Simpson's paradox):** company-wide, leavers earn $2,046/month less than stayers, but *within* most job roles leavers earn the same or more. The gap is driven by which roles people leave from, not by under-paying individuals inside a role.

## How to run

```bash
pip install pandas openpyxl
python tools/build_model.py      # regenerate model (TMDL)
python tools/build_report.py     # regenerate report pages (PBIR)
python test_sql_query.py         # Task 7 check
python python_workingyears_buckets.py   # Task 8
```

Open `EmplyeeAttrtion_TPAssessment.pbip` in Power BI Desktop. If the workbook lives somewhere else, update the `SourceFile` parameter (*Transform data → Edit parameters*) and refresh.
