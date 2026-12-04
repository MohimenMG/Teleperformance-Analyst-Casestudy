# BI Analyst Case Studies — Teleperformance

Two end-to-end business intelligence case studies set in a **Teleperformance corporate environment**: a global customer-experience and contact-centre business, where headcount, workload and handle time drive cost.

| | Case study | Business question | Tools |
| :--- | :--- | :--- | :--- |
| 1 | [**HR Attrition Analysis**](powerbi-hr-attrition/README.md) | Why are employees leaving, what does it cost, and what should HR do first? | Power BI (star schema, DAX), SQL, Python |
| 2 | [**Contact Centre Reporting**](excel-contact-centre-reporting/README.md) | Turn a raw 25K-row interaction log into operational reporting, and fix a month-to-date report management no longer trusts | Excel (dynamic formulas, XLOOKUP, pivots, data validation) |

Every number in this repo can be reproduced without Power BI. The pages below include screenshots, tables and charts, and the [`validation/`](validation) scripts recalculate each result independently in pandas.

---

## 1 · HR Attrition Analysis

**1,470 employees · 237 leavers · 16.1% attrition**

![Attrition rate by segment](docs/attrition_segments.png)

**Conclusions**

- **Overtime is the strongest lever.** Staff on overtime leave at **30.5%** vs **10.4%** without (2.9×). Combined with **no stock options**, attrition reaches **45%**.
- **The cost is measurable.** About 60 leavers a year above the company rate are linked to overtime, which is about **$4.4M a year** in replacement cost at 1.3× salary. The no-stock-option group adds a similar, overlapping ~$3.8M.
- **Risk is concentrated in junior roles.** Sales Representatives leave at 39.8%. Laboratory Technicians and Sales Executives lose the most people in absolute terms. Under-30s and staff in their first two years leave at almost twice the company rate.
- **A blanket pay rise is the wrong answer.** Leavers earn $2,046 / month less company-wide, but within the same role the gap shrinks to a few hundred dollars. The gap reflects *which* roles people leave, not underpaid individuals.

**Recommendations:** cap and rebalance overtime → extend stock options to entry levels → protect the first two years with onboarding, an early pay review and stay-interviews.

**Delivered:** a star-schema semantic model with 28 DAX measures, a 5-page interactive report (slicers, driver explorer, what-if cost multiplier), a SQL query with an automated test, a Python classification, and a 5-minute executive deck.

→ [Full write-up, report screenshots, model and measures](powerbi-hr-attrition/README.md)

---

## 2 · Contact Centre Reporting

**24,999 interactions · 4 sites · 5 lines of business · 5 languages · Jan–Mar 2024**

**Conclusions**

- **The month-to-date report was overstated 59×.** It summed all history instead of the current month, and a misspelled, hidden "Englishh" row dropped English from the lookup. Corrected March MTD talk time: **315,217 s** (reported: 18.7M s). The fixed formula rolls forward automatically each month.
- **Handle time is stable** at about 12.5 minutes across languages and lines of business. **Outbound calls run about 9% longer** (817 s in February) than the average.
- **Reporting-ready dataset:** robust text-to-datetime parsing, hourly intervals, UTC+2 conversion, manager lookups and generated contact IDs, all in a structured table, plus a dependent manager → agent dropdown with live interaction counts.

→ [Full write-up, formulas and tables](excel-contact-centre-reporting/README.md)

---

## Repository layout

```
├── powerbi-hr-attrition/            Case study 1
│   ├── README.md                    findings, report pages, model, DAX, SQL, Python
│   ├── HR_Attrition_Analysis.pbip   Power BI project (TMDL model + PBIR report, text-based)
│   ├── tools/                       scripts that generate the model and report
│   ├── sql_query.sql, test_sql_query.py, experience_levels.py
│   ├── Attrition_Executive_Deck.pdf
│   ├── archive/                     notes from the first version
│   └── images/
├── excel-contact-centre-reporting/  Case study 2
│   ├── README.md                    formulas, analysis, MTD audit
│   ├── Contact_Centre_Reporting.xlsx
│   └── images/
├── validation/                      independent pandas recalculation and README chart generation
└── docs/                            images for this page
```

## Skills demonstrated

**Data modelling:** star schema, Kimball junk dimensions, Power Query staging. **DAX:** variables, `REMOVEFILTERS` benchmarks, field and what-if parameters, measure-driven conditional formatting. **Analysis:** rate vs volume, interaction effects, Simpson's paradox, cost-of-attrition modelling. **SQL and Python:** joins and aggregation with automated tests, pandas. **Excel:** `XLOOKUP`, `TEXTBEFORE`/`TEXTAFTER`, `SUMIFS`/`COUNTIFS`, pivots, dependent validation, auditing broken reports. **Engineering:** Power BI projects in git (PBIP/TMDL), generated and reproducible artefacts. **Communication:** insight-led dashboards and an executive deck.

---

## Author

**Abdelmohimen Mohamed** · BI Developer / Data Analyst

[LinkedIn](https://www.linkedin.com/in/mohimen-mgbr/) · [GitHub](https://github.com/MohimenMG)
