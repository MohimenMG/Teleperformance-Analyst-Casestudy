# HR Attrition Analysis — Power BI

**Question from HR leadership:** *Why are people leaving, where is it concentrated, what does it cost, and what should we do first?*

1,470 employee records, 237 leavers. The work goes from **descriptive** (where attrition happens) to **diagnostic** (what drives it) to **prescriptive** (what it costs and which levers to pull), delivered as a star-schema Power BI model, a 5-page report, a SQL query and a Python classification.

[← Back to portfolio overview](../README.md)

---

## Contents

- [Headline results](#headline-results)
- [The report](#the-report)
- [Findings in detail](#findings-in-detail)
- [Data model](#data-model)
- [DAX measures](#dax-measures)
- [SQL — attrition by department and role](#sql--attrition-by-department-and-role)
- [Python — experience levels](#python--experience-levels)
- [Files and how to rebuild](#files-and-how-to-rebuild)

---

## Headline results

| Metric | Value |
| :--- | ---: |
| Employees / leavers | 1,470 / 237 |
| Company attrition rate | **16.1%** |
| Overtime vs no overtime | **30.5% vs 10.4%** (2.9×) |
| Overtime **and** no stock options | **45.1%** |
| Avoidable leavers — overtime | ~60 / year → **$4.38M / yr** exposure |
| Avoidable leavers — no stock options | ~52 / year → **$3.80M / yr** exposure |

*Exposure = (leavers − leavers expected at the company rate) × average leaver annual pay × 1.3 replacement-cost multiplier. The two groups overlap (865 employees are in at least one), so the exposures are alternatives to prioritise, not amounts to add.*

---

## The report

Five pages. A synced slicer bar (Department, Job Role, Job Level, Gender, Marital Status, Age Group) filters pages 1–4, and every page opens with its finding in one sentence. Bars are coloured by a DAX measure: **red** = 25%+ above the company rate, **amber** = above, **green** = below.

### 1 · Executive Overview
KPI strip, attrition rate by department and job role against the company line, leavers by role (volume), and age / tenure / income trends.

![Executive Overview](images/01_executive_overview.png)

### 2 · Driver Explorer
Pick any of 19 drivers (field parameter). The chart and impact table (avoidable leavers, pay gap, exposure) switch to it. The replacement-cost multiplier is a what-if slider (0.5×–2.0×).

![Driver Explorer](images/02_driver_explorer.png)

### 3 · Overtime & Stock Options
The two strongest drivers, how they interact, and how they behave by job level.

![Overtime & Stock Options](images/03_overtime_stock_options.png)

### 4 · Outliers & Trends
Per-employee scatter (income × tenure, leavers in red), plus promotion gap, job satisfaction and commute distance.

![Outliers & Trends](images/04_outliers_trends.png)

### 5 · Recommendations
Three prioritised actions, each tied to the numbers behind it.

![Recommendations](images/05_recommendations.png)

---

## Findings in detail

### Where attrition is concentrated

![Attrition rate by job role](images/attrition_by_role.png)

| Job role | Headcount | Leavers | Attrition rate |
| :--- | ---: | ---: | ---: |
| Sales Representative | 83 | 33 | **39.8%** |
| Laboratory Technician | 259 | 62 | 23.9% |
| Human Resources | 52 | 12 | 23.1% |
| Sales Executive | 326 | 57 | 17.5% |
| Research Scientist | 292 | 47 | 16.1% |
| Manufacturing Director | 145 | 10 | 6.9% |
| Healthcare Representative | 131 | 9 | 6.9% |
| Manager | 102 | 5 | 4.9% |
| Research Director | 80 | 2 | 2.5% |

**Rate and volume tell different stories.** Sales Representatives leave fastest, but Laboratory Technicians (62) and Sales Executives (57) lose the most people. A retention plan needs both lists.

### The two strongest levers: overtime and stock options

![Overtime by stock option level](images/overtime_by_stock_option.png)

| Stock option level | No overtime | Overtime |
| :--- | ---: | ---: |
| 0 · None | 16.0% | **45.1%** |
| 1 · Low | 6.3% | 17.4% |
| 2 · Medium | 5.0% | 15.8% |
| 3 · High | 8.9% | 34.5% |

- Overtime nearly triples attrition at every stock-option level.
- Any stock option at all (level 1+) cuts attrition sharply, for both groups.
- Entry-level (Job Level 1) staff on overtime leave at 52.6%, the highest-risk cell in the model.

### Who leaves

| Segment | Attrition rate |
| :--- | ---: |
| First 2 years at the company | 29.8% |
| Under 30 | 27.9% |
| Monthly income under $5K | 21.8% |
| No overtime (reference) | 10.4% |

The flight-risk profile is **young, new, lower-paid and working overtime**.

### Pay: a caveat before recommending raises

![Pay gap company-wide vs within role](images/pay_gap_simpsons_paradox.png)

Company-wide, leavers earn **$2,046 / month less** than stayers. Within a single role the gap shrinks to a few hundred dollars, and in four roles leavers actually earn *more*. Most of the headline gap comes from **which roles people leave from** (junior, lower-paid roles), not from under-paying individuals inside a role (a Simpson's-paradox effect). A blanket pay rise would be an expensive answer to the wrong question. The levers are workload (overtime) and long-term incentives (stock options) for entry-level roles.

### Recommendations

1. **Cap and rebalance overtime.** Set per-team overtime caps, rotate Laboratory Technicians and Sales Executives, and keep a monthly overtime-hours watch-list. *~60 avoidable leavers, ~$4.4M / yr.*
2. **Extend stock options to entry levels.** Pilot a small retention grant for Level 1–2 staff in high-attrition roles and measure 12-month retention. *~52 avoidable leavers, ~$3.8M / yr.*
3. **Protect the first two years.** Use structured onboarding, a 6-month pay review for entry roles, and stay-interviews at months 6 and 18.

The [executive deck](Attrition_Executive_Deck.pdf) presents these findings as a 5-minute talk.

---

## Data model

A star schema at one row per employee. Low-cardinality flags are grouped into Kimball **junk dimensions**, so the model has fewer tables without bundling unrelated attributes into one dimension.

```mermaid
erDiagram
    FactEmployee }o--|| DimDepartment : Department
    FactEmployee }o--|| DimJobRole : JobRole
    FactEmployee }o--|| DimJobLevel : JobLevel
    FactEmployee }o--|| DimStockOption : StockOptionLevel
    FactEmployee }o--|| DimEducation : Education
    FactEmployee }o--|| DimEducationField : EducationField
    FactEmployee }o--|| DimEmployeeProfile : ProfileKey
    FactEmployee }o--|| DimRatings : RatingKey
```

| Table | Rows | Role |
| :--- | ---: | :--- |
| `FactEmployee` | 1,470 | Numeric facts, `AttritionFlag` (0/1), band columns (age, income, tenure, experience, distance, promotion gap), each with a sort-order column |
| `DimDepartment` / `DimJobRole` | 3 / 9 | Natural keys |
| `DimJobLevel` / `DimStockOption` | 5 / 4 | Levels with readable labels (Entry … Executive, None … High) |
| `DimEducation` / `DimEducationField` | 5 / 6 | Education level labels / field |
| `DimEmployeeProfile` | 36 | Junk dimension: Gender, MaritalStatus, BusinessTravel, OverTime |
| `DimRatings` | ~650 | Junk dimension: six 1–4 survey and performance scores, with labels |
| `Replacement Cost Multiplier` | 16 | What-if parameter (0.5×–2.0×, default 1.3×) |
| `Attrition Driver` | 19 | Field parameter behind the Driver Explorer page |

Modelling choices:
- **Power Query staging layer.** One typed, cleaned query (`Staging_HR`) that every table references. Constant columns are removed, and the source path is a parameter.
- **Junk dimensions only where they fit.** They hold unrelated low-cardinality flags. Role, level and stock option stay as their own conformed dimensions.
- **Usability.** Bands sort in logical order, keys are hidden, implicit measures are disabled and auto date/time is off.

---

## DAX measures

28 measures in six display folders. Each is written once and works under any slicer or driver.

| Folder | Measures |
| :--- | :--- |
| 1 Core | Headcount, Leavers, Stayers, Attrition Rate |
| 2 Baseline | Company Attrition Rate, Rate vs Company (pp), Attrition Risk Index |
| 3 Pay & Tenure | Avg Monthly Income (all / leavers / stayers), Income Gap, Avg Years at Company |
| 4 Impact | Expected Leavers, Avoidable Leavers, Retention Exposure |
| 5 Headline KPIs | Overtime / no-stock-option rates, exposures, overtime multiplier |
| 6 Formatting | Attrition Rate Colour (drives the red / amber / green bars) |

```dax
Company Attrition Rate =
-- fixed benchmark: ignores every filter, so "vs company" never drifts under slicers
CALCULATE ( [Attrition Rate], REMOVEFILTERS () )

Expected Leavers  = [Headcount] * [Company Attrition Rate]
Avoidable Leavers = [Leavers] - [Expected Leavers]   -- negative = retains better than average

Retention Exposure =
VAR Avoidable = [Avoidable Leavers]
VAR AnnualPay = [Avg Monthly Income (Leavers)] * 12
RETURN
    IF ( Avoidable > 0, Avoidable * AnnualPay * [Replacement Cost Multiplier Value] )

Attrition Rate Colour =
VAR Rate = [Attrition Rate]
VAR Company = [Company Attrition Rate]
RETURN
    SWITCH ( TRUE (),
        Rate >= Company * 1.25, "#D64550",   -- red
        Rate > Company,          "#E8A33D",   -- amber
        "#2E9E6A" )                           -- green
```

The full definitions are in [`HR_Attrition_Analysis.SemanticModel/definition/tables/_Measures.tmdl`](HR_Attrition_Analysis.SemanticModel/definition/tables/_Measures.tmdl).

---

## SQL — attrition by department and role

Joins the fact table to the Department and Job Role dimensions, then calculates attrition count and average monthly income, sorted by attrition count. See [`sql_query.sql`](sql_query.sql).

```sql
SELECT
    d.Department,
    jr.JobRole,
    SUM(f.AttritionFlag)            AS AttritionCount,
    ROUND(AVG(f.MonthlyIncome), 2)  AS AvgMonthlyIncome
FROM FactEmployee AS f
INNER JOIN DimDepartment AS d  ON f.Department = d.Department
INNER JOIN DimJobRole    AS jr ON f.JobRole    = jr.JobRole
GROUP BY d.Department, jr.JobRole
ORDER BY AttritionCount DESC, d.Department, jr.JobRole;
```

| Department | Job role | Attrition count | Avg monthly income |
| :--- | :--- | ---: | ---: |
| Research & Development | Laboratory Technician | 62 | 3,237.17 |
| Sales | Sales Executive | 57 | 6,924.28 |
| Research & Development | Research Scientist | 47 | 3,239.97 |
| Sales | Sales Representative | 33 | 2,626.00 |
| Human Resources | Human Resources | 12 | 4,235.75 |
| Research & Development | Manufacturing Director | 10 | 7,295.14 |
| Research & Development | Healthcare Representative | 9 | 7,528.76 |
| Research & Development | Manager | 3 | 17,130.33 |
| Research & Development | Research Director | 2 | 16,033.55 |
| Sales | Manager | 2 | 16,986.97 |
| Human Resources | Manager | 0 | 18,088.64 |

[`test_sql_query.py`](test_sql_query.py) builds the same tables in SQLite, runs the `.sql` file and checks the result: 11 rows, 237 leavers, sorted descending.

---

## Python — experience levels

Groups employees into experience levels by total working years: Junior (< 5), Mid (5–9) and Senior (10+). See [`experience_levels.py`](experience_levels.py).

| ExperienceLevel | EmployeeCount |
| :--- | ---: |
| Junior | 228 |
| Mid | 493 |
| Senior | 749 |

---

## Files and how to rebuild

| File | Description |
| :--- | :--- |
| `HR_Attrition_Analysis.pbip` | Power BI project: model in TMDL, report in PBIR (text files, diff-friendly in git) |
| `HR_Attrition_Analysis_v1.pbix` | First version of the report, kept for comparison |
| `HR_Attrition_Data.xlsx` | Source data |
| `tools/build_model.py` / `tools/build_report.py` | Generate the semantic model and the report pages |
| `sql_query.sql`, `test_sql_query.py` | SQL deliverable and its automated test |
| `experience_levels.py` | Python deliverable |
| `Attrition_Executive_Deck.pdf` / `.pptx` | 5-minute executive presentation |
| `images/` | Report screenshots and charts used in this README |
| `archive/` | Notes and outputs from the first version |

```bash
pip install pandas openpyxl matplotlib
python tools/build_model.py      # regenerate the model (TMDL)
python tools/build_report.py     # regenerate the report (PBIR)
python test_sql_query.py         # SQL check
python experience_levels.py      # Python deliverable
```

To explore the report interactively, open `HR_Attrition_Analysis.pbip` in Power BI Desktop. If the data file has moved, update the `SourceFile` parameter (*Transform data → Edit parameters*) and refresh.
