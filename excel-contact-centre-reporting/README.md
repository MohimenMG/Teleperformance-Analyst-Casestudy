# Contact Centre Reporting — Excel

**Setting:** a multilingual contact-centre operation with four sites (London, Lisbon, Bucharest, New York), five lines of business (LOB 1–5) and five languages. The raw interaction log has **24,999 interactions (Jan 1 – Mar 1 2024)** with timestamps, agent, route (inbound/outbound), handle time (AHT) and QA outcome.

**Brief:** turn the raw log into a reporting-ready dataset, build interactive manager / agent lookups, answer operational questions with formulas and pivots, and **audit a broken month-to-date report** that management flagged as wrong.

[← Back to portfolio overview](../README.md) · Workbook: [`Contact_Centre_Reporting.xlsx`](Contact_Centre_Reporting.xlsx)

---

## Contents

- [Results at a glance](#results-at-a-glance)
- [1 · Data preparation](#1--data-preparation)
- [2 · Interactive manager / agent lookup](#2--interactive-manager--agent-lookup)
- [3 · Operational analysis](#3--operational-analysis)
- [4 · Fixing the month-to-date report](#4--fixing-the-month-to-date-report)
- [Validation](#validation)

---

## Results at a glance

| Question | Answer |
| :--- | ---: |
| Interactions in February with AHT below 10 s | **45** |
| Outbound calls in February | **170** |
| Average AHT of those outbound calls | **817.46 s** |
| Interactions for agent *Sam Volt* (lookup example) | **172** |
| January interaction flagged **CRITICAL** by QA | Thomas Jackson · 12 Jan 20:23 · Spanish · LOB 1 · 765 s |
| Month-to-date talk time (March), corrected | **315,217 s**, down from **18,688,462 s** (wrong) |

---

## 1 · Data preparation

The source timestamp is **text** in `dd/mm/yyyy hh:mm:ss` form, so Excel cannot read it as a date directly. It is parsed explicitly, which avoids the classic day/month swap on US-locale machines:

```excel
=DATE( VALUE(TEXTBEFORE(TEXTAFTER(A2,"/",2)," ")),      -- year
       VALUE(TEXTBEFORE(TEXTAFTER(A2,"/"),"/")),         -- month
       VALUE(TEXTBEFORE(A2,"/")) )                        -- day
 + TIME( VALUE(TEXTBEFORE(TEXTAFTER(A2," "),":")),
         VALUE(TEXTBEFORE(TEXTAFTER(A2,":"),":")),
         VALUE(IFERROR(TEXTAFTER(A2,":",2),0)) )
```

Columns derived from it (all in a structured Excel Table, so formulas fill automatically):

| Column | Formula | Purpose |
| :--- | :--- | :--- |
| Date | `=INT(B2)` | Interaction date |
| Time | `=MOD(B2,1)` | Interaction time |
| Interval | `=TIME(HOUR(G2),0,0)` | Hourly interval (11:13:11 → 11:00:00) |
| Date & Time UTC+2 | `=B2 + TIME(2,0,0)` | UTC+0 → UTC+2 conversion |
| Month Year Helper | `=DATE(YEAR(B2),MONTH(B2),1)` | Month key for pivots and `COUNTIFS` |
| Team Manager | `=XLOOKUP([@[Full Name]], Staff!A:A, Staff!B:B, "No Manager Assigned")` | Manager of each agent |
| Omega Contact ID | `=MID(O2,FIND(".",O2)-2,2) & MID(O2,FIND(".",O2)+1,2) & "@omega.com"` | Contact ID from the 2 letters either side of the `.` in the email |

## 2 · Interactive manager / agent lookup

On the `Staff` sheet:
- **H2:** a data-validation dropdown listing all six team managers.
- **I2:** a *dependent* dropdown that shows only the agents of the selected manager.
- **J2:** total interactions for the selected agent, `=COUNTIF(Data!N:N, I2)`.

## 3 · Operational analysis

### Average handle time by month, line of business and language (pivot table + chart)

![AHT by month and LOB](images/aht_by_month_lob.png)

| Month | English | French | Hungarian | Romanian | Spanish |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Jan 2024 | 743.3 | 742.5 | 741.3 | 749.8 | 738.3 |
| Feb 2024 | 748.4 | 744.5 | 749.6 | 765.8 | 752.8 |
| Mar 2024 | 774.5 | 721.1 | 716.6 | 791.1 | 769.4 |

AHT is steady at about 12.5 minutes across languages in January and February. March contains only one day (418 interactions), so its swings are small-sample noise, not a trend.

| Month | Inbound | Outbound |
| :--- | ---: | ---: |
| Jan 2024 | 12,556 | 219 |
| Feb 2024 | 11,636 | 170 |
| Mar 2024 | 411 | 7 |

### February questions (formulas)

```excel
Interactions below 10 s AHT   =COUNTIFS(Data!D:D, "Feb/2024", Data!Q:Q, "<10")                 → 45
Outbound calls                =COUNTIFS(Data!D:D, "Feb/2024", Data!S:S, "Outbound")            → 170
Average outbound AHT          =AVERAGEIFS(Data!Q:Q, Data!D:D, "Feb/2024", Data!S:S, "OUTBOUND") → 817.46 s
```

Outbound calls run about 9% longer than the February average (752 s). *"Below 10 s" is read strictly: `<=10` would give 53.*

### QA critical interaction lookup
A formula on the `Ex. 10` sheet returns the full record of the single January interaction QA flagged **CRITICAL**: Thomas Jackson (manager Josh_Sim), London, LOB 1, Spanish, inbound phone, 765 s, 12 Jan 2024 20:23 UTC. Two more critical flags exist in February. The formula is scoped to January, so they are correctly excluded.

## 4 · Fixing the month-to-date report

Management said the "Month to date total talk time by language" summary looked wrong. The audit found **two errors**:

| # | Problem | Effect |
| :--- | :--- | :--- |
| 1 | A language value was misspelled **"Englishh"**, and the row holding it was **hidden** | English was silently left out of the lookup |
| 2 | The formula was an all-time `SUMIF` over the whole log, not month-to-date | It summed January + February + March, 59× too high |

The fix scopes the sum to the latest month, found dynamically:

```excel
Latest month start   I4  =DATE(YEAR(MAX(Data!$C:$C)), MONTH(MAX(Data!$C:$C)), 1)

Talk time (per row)      =IF(SUMIFS(Data!$Q:$Q, Data!$K:$K, $H6, Data!$C:$C, ">=" & $I$4) = 0, "N/A",
                             SUMIFS(Data!$Q:$Q, Data!$K:$K, $H6, Data!$C:$C, ">=" & $I$4))
```

![Month-to-date fix](images/mtd_fix.png)

| Language | Before (all-time) | After (March MTD) |
| :--- | ---: | ---: |
| English | 3,760,345 | 68,158 |
| French | 3,705,101 | 56,247 |
| Hungarian | 3,720,966 | 62,346 |
| Romanian | 3,752,719 | 55,377 |
| Spanish | 3,749,331 | 73,089 |
| Dutch | N/A | N/A |
| **Total** | **18,688,462** | **315,217** |

The corrected total matches the March pivot table exactly (315,217 s). Because the month start comes from `MAX(date)`, the report rolls forward automatically when April data arrives.

---

## Validation

Every answer in the workbook was recalculated independently in pandas ([`../validation/excel_task.py`](../validation/excel_task.py)). It checked the date parsing, interval, UTC+2, manager lookup and contact ID for all 24,999 rows, and every count and average above: **0 mismatches**. The charts in this README come from [`../validation/make_figures.py`](../validation/make_figures.py).
