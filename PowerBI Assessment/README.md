# HR Analytics — Power BI Assessment Submission

## Project Overview
Analysis of 1,470 employee records to identify attrition drivers and quantify annual retention exposure. The analysis transitions from descriptive (where attrition happens) to diagnostic (why it happens) to prescriptive (what it costs and what to do).

## Files

| File | Description |
| :--- | :--- |
| `EmplyeeAttrtion_TPAssessment.pbix` | Power BI dashboard with star schema model and 4 report pages |
| `sql_query.sql` | SQL query joining fact table with Department and JobRole dimensions |
| `python_workingyears_buckets.py` | Python script classifying employees into experience levels |
| `Attrition_Executive_Deck.pdf` | 5-minute executive presentation |
| `README.md` | This file |

## Dashboard Pages

1. **Attrition Rate** — by Department and JobRole
2. **Attrition Count** — by Department and JobRole
3. **OverTime Driver** — deep-dive on overtime attrition
4. **StockOption Driver** — deep-dive on stock option ineligibility

## Key Findings

- **Baseline attrition:** 16.1% (237 of 1,470 employees)
- **OverTime employees:** 30.5% attrition, 127 leavers, $4.38M annual retention exposure
- **StockOption-0 employees:** 24.4% attrition, 154 leavers, $3.80M annual retention exposure
- **JobLevel 1:** 26.3% attrition, 143 leavers, negligible income gap (documented as future analysis)

## How to Run

### SQL
Execute `sql_query.sql` against the star schema. Returns 11 rows (Department × JobRole combinations that exist in the data), sorted by attrition count descending. Total leavers = 237.

### Python
```bash
pip install pandas openpyxl
python python_workingyears_buckets.py