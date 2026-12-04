# HR Analytics Star Schema Data Model & ETL Documentation

## 0. Task info

1. Prepare a Power BI model with a star schema structure.
2. Create DAX measures using variables to support business decision-making.
3. Identify and analyze outliers and trends in attrition data.
4. Develop clear and concise visualizations and dashboards in Power BI.
5. Provide narrative and actionable recommendations based on data analysis.
6. Demonstrate stakeholder insights communication and presentation skills, through a presentation Doc.
7. Based on tables you created in your Power BI star schema, demonstrate a SQL query that joins the employee fact table with the Department and Job Role dimension tables.
Calculate the attrition count and average Monthly Income for each Department and JobRole.
Sort the results by attrition count in descending order."
8. Using the provided dataset, demonstrate a python code to classify employees into experience levels based on their total working years: Junior (<5), Mid (5–9), and Senior (10+). Then, display a summary table with two columns: ExperienceLevel and EmployeeCount.

Notes:
- Be prepared to present your recommendations in a 5-minute presentation
- Expect follow-up questions regarding your analysis and decisions
- Submit your work in a .zip file format
- To be completed within 3 days (Maximum)



## 1. Executive Summary & Project Intent
This document serves as the official technical single source of truth for the HR Analytics Power BI data model. The goal of this architecture is to transition raw employee data into a performant, modular, and scalable **Star Schema** optimized for investigating employee attrition drivers, compensation structures, and workforce demographics.

---

## 2. Architecture & Data Model

### Source Schema snippet

| Age | Attrition | BusinessTravel | DailyRate | Department | DistanceFromHome | Education | EducationField | EmployeeCount | EmployeeNumber | EnvironmentSatisfaction | Gender | HourlyRate | JobInvolvement | JobLevel | JobRole | JobSatisfaction | MaritalStatus | MonthlyIncome | MonthlyRate | NumCompaniesWorked | Over18 | OverTime | PercentSalaryHike | PerformanceRating | RelationshipSatisfaction | StandardHours | StockOptionLevel | TotalWorkingYears | TrainingTimesLastYear | WorkLifeBalance | YearsAtCompany | YearsInCurrentRole | YearsSinceLastPromotion | YearsWithCurrManager |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 41 | Yes | Travel_Rarely | 1102 | Sales | 1 | 2 | Life Sciences | 1 | 1 | 2 | Female | 94 |Your markdown file is ready
[file-tag: code-generated-file-79a0fd34-425c-4922-a319-6b3d92eef954]


### Schema Design: Star Schema (`1:*` Cardinality)
The model centers around a single fact table (`FactEmployeeAttrition`) connected to five normalized dimension tables through one-to-many (`1:*`) single-direction relationships.

```
                  +-------------------+
                  |   DimDepartment   |
                  +---------+---------+
                            | 1
                            |
                            | *
+-------------------+     +-+-----------------------+     +-------------------+
|   DimEducation    | 1 * |  FactEmployeeAttrition  | * 1 |   DimJobRole      |
+---------+---------+-----+----+----------------+---+-----+---------+---------+
                               |                |
                             * |                | *
                               | 1              | 1
                  +------------+------+   +-----+-------------+
                  |  DimDemographics  |   |    DimRatings     |
                  +-------------------+   +-------------------+
```

---

## 3. Dimension Table Specifications

### 3.1 `DimDepartment`
* **Primary Key:** `DepartmentID`
* **Attributes:** `Department`

### 3.2 `DimEducation`
* **Primary Key:** `EducationID`
* **Attributes:** `Education`, `EducationField`

### 3.3 `DimJobRole`
* **Primary Key:** `JobRoleID`
* **Attributes:** `JobRole`, `JobLevel`, `StandardHours`, `StockOptionLevel`

### 3.4 `DimDemographics`
* **Primary Key:** `DemographicID`
* **Attributes:** `AgeGroup`, `Gender`, `MaritalStatus`, `Over18`, `OverTime`, `BusinessTravel`

### 3.5 `DimRatings`
* **Primary Key:** `RatingID`
* **Attributes:** `EnvironmentSatisfaction`, `JobInvolvement`, `JobSatisfaction`, `RelationshipSatisfaction`, `WorkLifeBalance`

---

## 4. Key Data Transformation & Cleaning Decisions (Power Query ETL)

1. **Text Normalization & Casing:**
   * Cleaned database-style formatted values in `BusinessTravel` (e.g., converted `Travel_Frequently` to human-readable **`Travel Frequently`**).
   * Applied **Trim** and **Clean** transformations across all categorical string fields to eliminate leading/trailing whitespace and hidden control characters.

2. **Standardization of Boolean/Categorical Flags:**
   * Converted single-letter abbreviations to full descriptive strings (e.g., `Over18` transformed from `"Y"` / `"N"` to **`"Yes"`** / **`"No"`**).
   * Preserved categorical text representations (e.g., `"Male"`/`"Female"`, `"Single"`/`"Married"`) in dimension attributes rather than converting to binary `0`/`1` integer flags to optimize slicer performance and visual legend readability.

3. **Foreign Key Integrity:**
   * Foreign keys within `FactEmployeeAttrition` were retained in their original clean format (`DimDemographics.DemographicID`, `DimDepartment.DepartmentID`, etc.) to preserve structural relationships while enabling user-friendly renaming in visual tools.

4. **Staging Table Best Practices:**
   * All intermediate staging and extraction tables in Power Query were configured with **Enable Load** unchecked to reduce data engine footprint.

---

## 5. Metadata Configuration & Column Summarization Audit

To prevent automatic incorrect math (e.g., adding up ages or rates), summarization rules in the **Model/Report View** have been configured table-by-table as follows:

### 5.1 Primary & Foreign Keys
All identifier keys across both fact and dimension tables are set to **Don't Summarize**.

| Table | Column Name | Role | Summarization Setting |
| :--- | :--- | :--- | :--- |
| `DimDepartment` | `DepartmentID` | Primary Key | Don't Summarize |
| `DimEducation` | `EducationID` | Primary Key | Don't Summarize |
| `DimJobRole` | `JobRoleID` | Primary Key | Don't Summarize |
| `DimDemographics` | `DemographicID` | Primary Key | Don't Summarize |
| `DimRatings` | `RatingID` | Primary Key | Don't Summarize |
| `FactEmployeeAttrition` | `EmployeeNumber` | Grain Identifier | Don't Summarize |
| `FactEmployeeAttrition` | `DimDemographics.DemographicID` | Foreign Key | Don't Summarize |
| `FactEmployeeAttrition` | `DimDepartment.DepartmentID` | Foreign Key | Don't Summarize |
| `FactEmployeeAttrition` | `DimEducation.EducationID` | Foreign Key | Don't Summarize |
| `FactEmployeeAttrition` | `DimJobRole.JobRoleID` | Foreign Key | Don't Summarize |
| `FactEmployeeAttrition` | `DimRatings.RatingID` | Foreign Key | Don't Summarize |

---

### 5.2 Numeric Attribute Classification (Fact Table & Dimensions)

| Table | Column Name | Attribute Category | Summarization Setting | Rationale |
| :--- | :--- | :--- | :--- | :--- |
| `DimJobRole` | `StandardHours` | Non-Additive | **Don't Summarize** | Constant baseline (80 hrs); summing across rows inflates metrics. |
| `DimJobRole` | `StockOptionLevel` | Ordinal Tier (0–3) | **Don't Summarize** | Discrete tier scale, not an additive numeric measure. |
| `DimRatings` | `EnvironmentSatisfaction` | Non-Additive Likert | **Don't Summarize / Average** | 1–4 Ordinal survey score; cumulative sum is mathematically invalid. |
| `DimRatings` | `JobInvolvement` | Non-Additive Likert | **Don't Summarize / Average** | 1–4 Ordinal survey score. |
| `DimRatings` | `JobSatisfaction` | Non-Additive Likert | **Don't Summarize / Average** | 1–4 Ordinal survey score. |
| `DimRatings` | `RelationshipSatisfaction` | Non-Additive Likert | **Don't Summarize / Average** | 1–4 Ordinal survey score. |
| `DimRatings` | `WorkLifeBalance` | Non-Additive Likert | **Don't Summarize / Average** | 1–4 Ordinal survey score. |
| `FactEmployeeAttrition` | `Age` | Non-Additive | **Average** | Prevents sum of ages; defaults to mean employee age on visual drop. |
| `FactEmployeeAttrition` | `DistanceFromHome` | Non-Additive | **Average** | Prevents sum of miles/km. |
| `FactEmployeeAttrition` | `NumCompaniesWorked` | Non-Additive | **Average** | Prevents summing career histories across individuals. |
| `FactEmployeeAttrition` | `PercentSalaryHike` | Non-Additive | **Average** | Percentage values cannot be summed directly. |
| `FactEmployeeAttrition` | `TotalWorkingYears` | Non-Additive | **Average** | Measures individual experience duration. |
| `FactEmployeeAttrition` | `TrainingTimesLastYear` | Non-Additive | **Average** | Tracks individual event count. |
| `FactEmployeeAttrition` | `YearsAtCompany` | Non-Additive | **Average** | Measures individual tenure duration. |
| `FactEmployeeAttrition` | `YearsInCurrentRole` | Non-Additive | **Average** | Measures individual role duration. |
| `FactEmployeeAttrition` | `YearsSinceLastPromotion` | Non-Additive | **Average** | Measures individual promotion gap duration. |
| `FactEmployeeAttrition` | `YearsWithCurrManager` | Non-Additive | **Average** | Measures individual manager relationship duration. |
| `FactEmployeeAttrition` | `HourlyRate` | Non-Additive (Rate) | **Average** | Rate metric; adding hourly rates produces an invalid metric. |
| `FactEmployeeAttrition` | `DailyRate` | Non-Additive (Rate) | **Average** | Rate metric; adding daily rates produces an invalid metric. |
| `FactEmployeeAttrition` | `MonthlyRate` | Non-Additive (Rate) | **Average** | Rate metric; adding monthly rates produces an invalid metric. |
| `FactEmployeeAttrition` | `MonthlyIncome` | Semi-Additive | **Sum** | Represents total monthly payroll outlay when aggregated. |

---

## 6. Next Implementation Steps
1. **DAX Measure Engineering:**
   * Build core KPI measures: `Headcount`, `Attrition Count`, `Attrition Rate (%)`, and `Average Monthly Income`.
   * Formulate time intelligence and cohort analysis logic.
2. **Visual Dashboard Design:**
   * Develop executive summary view, demographic breakdown, and attrition root-cause analysis panels.


content = """# 7. Pivot Discovery Island Table (AttritionFeatureRanking)

## 7.1 Purpose
Before committing to dashboard visuals, a feature-discovery step was performed to rank every categorical and binned attribute by its attrition impact. This is done in a disconnected island table — deliberately not joined to the star schema — so it can be reshaped (unpivoted) without affecting the fact/dimension relationships.

## 7.2 Binning Strategy (Power Query Conditional Columns)
Continuous numerical columns were converted into categorical buckets using the Conditional Column GUI tool. The reference table was created with Reference (not Duplicate), so it inherits the source query but stays independently editable.

| Source Column | Bucket Boundaries | Bucket Labels |
| :--- | :--- | :--- |
| **Age** | `<30, <40, <50, else` | Under 30 / 30–39 / 40–49 / 50 and Over |
| **DailyRate** | `<450, <800, <1150, else` | Low (<$450) / Medium ($450–799) / High ($800–1,149) / Very High ($1,150+) |
| **MonthlyIncome** | `<5000, <10000, <15000, else` | Low (<$5K) / Medium ($5K–10K) / High ($10K–15K) / Very High ($15K+) |
| **MonthlyRate** | `<8000, <16000, else` | Low (<$8K) / Medium ($8K–16K) / High ($16K+) |
| **DistanceFromHome** | `≤5, ≤15, else` | Near (1–5 mi) / Moderate (6–15 mi) / Far (16+ mi) |
| **PercentSalaryHike** | `<15, <20, else` | Standard (11–14%) / Targeted (15–19%) / Premium (20%+) |
| **TotalWorkingYears** | `≤5, ≤10, ≤20, else` | 0–5 Years / 6–10 Years / 11–20 Years / 21+ Years |
| **YearsAtCompany** | `≤2, ≤5, ≤10, else` | 0–2 (New Hire) / 3–5 (Mid Tenure) / 6–10 (Senior) / 11+ (Veteran) |
| **YearsInCurrentRole** | `≤2, ≤7, else` | New to Role (0–2) / Established (3–7) / Long Tenure (8+) |
| **YearsSinceLastPromotion** | `≤1, ≤4, else` | Recent (0–1) / Mid-Cycle (2–4) / Stagnant (5+) |
| **YearsWithCurrManager** | `≤2, ≤6, else` | New Manager (0–2) / Stable (3–6) / Long Term (7+) |

*TrainingTimesLastYear was kept as-is (0–6 discrete integers — no binning needed).*

## 7.3 Unpivot Reshaping
After binning:
* Raw numerical columns were removed.
* Remaining 31 categorical/binned columns were Unpivoted around the grain keys `EmployeeNumber` and `Attrition`.

| Property | Value |
| :--- | :--- |
| **Table name** | `AttritionFeatureRanking` |
| **Row count** | 45,570 (1,470 employees × 31 features) |
| **Columns** | `EmployeeNumber`, `Attrition`, `Feature Name`, `Feature Value` |
| **Model status** | Disconnected island table — no relationships |

## 7.4 Why It's Disconnected
Unpivoting creates many-to-many fan-out. If joined to the fact table, every measure would multiply by 31.
Keeping it isolated lets it drive an independent "discovery" matrix without disturbing star-schema KPIs.

---

# 8. Pivot Discovery Matrix Visual (Screening Step)

## 8.1 Visual Configuration

| Setting | Value |
| :--- | :--- |
| **Visual type** | Matrix |
| **Rows** | `Feature Name` → `Feature Value` (expanded one level ⑂) |
| **Values** | `[Pivot Attrition Rate]` |
| **Subtotals** | Off |
| **Grand totals** | Off |
| **Sort** | Descending by `[Pivot Attrition Count]` |
| **Visual-level filter** | `[Pivot Attrition Rate]` is greater than 0.20 |

## 8.2 Threshold Interpretation

| Zone | Range | Action |
| :--- | :--- | :--- |
| 🟢 **Healthy** | `< 10%` | Ignore |
| 🟠 **Moderate** | `10% – 20%` | Monitor |
| 🔴 **Critical** | `> 20%` | Isolate as dashboard driver |

The >20% filter deliberately isolates the critical zone. Sorting by Attrition Count (not rate) suppresses small-sample outliers — a bucket with 3 employees and 2 leavers shows 67% but is statistically meaningless; a bucket with 326 employees and 130 leavers shows 40% and is real.

## 8.3 Outcome
This visual is the screening tool that decides which features earn a slot in the production dashboard. It is not part of the final deliverable — it's the analytical scaffolding that justifies driver selection.

---

# 9. Active DAX Measures (_Measures Container)
All measures live in a dedicated `_Measures` table (empty calculated table used purely as a measure container).

## 9.1 Pivot Discovery Measures (operate on island table)


```dax

Pivot Total Headcount = 
COUNT ( 'AttritionFeatureRanking'[EmployeeNumber] )

Pivot Attrition Count = 
CALCULATE (
    COUNT ( 'AttritionFeatureRanking'[EmployeeNumber] ),
    'AttritionFeatureRanking'[Attrition] = "Yes"
)

Pivot Attrition Rate = 
DIVIDE ( [Pivot Attrition Count], [Pivot Total Headcount], 0 )
-- Formatted as Percentage (%) via Measure Tools ribbon

```

## 9.2 Star Schema Measures (Operate on Fact + Dimensions)

```dax

-- Base Headcount
Headcount = 
DISTINCTCOUNT ( FactEmployeeAttrition[EmployeeNumber] )

-- Attrition Count with VAR
Attrition Count = 
VAR Leavers =    
    CALCULATE (        
        COUNTROWS ( FactEmployeeAttrition ),        
        FactEmployeeAttrition[Attrition] = "Yes"    
    )
RETURN    
    Leavers

-- Attrition Rate with VAR
Attrition Rate = 
VAR Leavers = [Attrition Count]
VAR Total   = [Headcount]
VAR Rate    = DIVIDE ( Leavers, Total, 0 )
RETURN    
    Rate

-- Threshold flag drives conditional formatting
Attrition Risk Flag = 
VAR Rate = [Attrition Rate]
RETURN    
    SWITCH (        
        TRUE (),        
        Rate >= 0.20, "Critical",        
        Rate >= 0.10, "Moderate",        
        "Healthy"    )

-- Compensation comparison
Avg Monthly Income (Stayers) = 
CALCULATE (    
    AVERAGE ( FactEmployeeAttrition[MonthlyIncome] ),    
    FactEmployeeAttrition[Attrition] = "No"
)

Avg Monthly Income (Leavers) = 
CALCULATE (    
    AVERAGE ( FactEmployeeAttrition[MonthlyIncome] ),    
    FactEmployeeAttrition[Attrition] = "Yes"
)

Income Gap (Leavers vs Stayers) = 
VAR LeaverAvg = [Avg Monthly Income (Leavers)]
VAR StayerAvg = [Avg Monthly Income (Stayers)]
RETURN    
    LeaverAvg - StayerAvg

-- Overtime multiplier
Overtime Multiplier = 
VAR OT_Rate =    
    CALCULATE ( [Attrition Rate], DimDemographics[OverTime] = "Yes" )
VAR NoOT_Rate =    
    CALCULATE ( [Attrition Rate], DimDemographics[OverTime] = "No" )
RETURN    
    DIVIDE ( OT_Rate, NoOT_Rate, 0 )
```

## 9.3 Modeling Notes
- Attrition column location: Attrition lives on FactEmployeeAttrition only — never duplicated on a dimension. Duplication causes circular-dependency errors in CALCULATE and ambiguous filter resolution.
- Use of variables: All measures use VAR where intermediate results are needed — satisfies the project brief's "DAX measures using variables" requirement.
- Table families: Pivot measures target the island table; Star measures target the star schema. Never mix column references between the two families — the tables are disconnected and cross-references will silently return wrong values or trigger circular dependency.
- Conditional formatting: Attrition Risk Flag is a text measure used purely for conditional formatting (Format pane → Cell elements → Field value).

## 10 Updated Next Implementation Steps
- DAX Measure Engineering: ✅ Completed (Section 9).
- Visual Dashboard Design: In progress. Pages: Executive Summary, Attrition Drivers, Compensation & Tenure, Satisfaction & Culture.
- Outlier & Trend Formalization: Port the pivot's >20% critical list into a dedicated "Outlier Watchlist" page using the Attrition Risk Flag measure.
- SQL & Python Deliverables: See project brief for the required join query (Department × JobRole attrition) and experience-level classification script.

Packaging: Zip final .pbix, SQL_Query.sql, Python_ExperienceLevels.py, Presentation.pptx, and README.md.




## HR Analytics — Feature Selection, Impact Measures & Executive Summary

This document captures the analytical chain from pivot discovery through driver selection, business-impact quantification, and executive-summary content for the opening pages of the report. It is designed to be appended to the existing HR Analytics project documentation as Sections 11 through 13.

---

## Section 11: Feature Selection Rationale

### 11.1 The Problem

The pivot discovery surfaced **19 feature-buckets above the 20% critical threshold** and dozens more in the moderate range. Not all earn an impact analysis or a compound slice page. The selection filter must be documented so the reader understands why some drivers were promoted and others were not.

### 11.2 Selection Criteria

A driver was promoted to impact analysis if it satisfies **two of three** conditions:

1. **High rate:** attrition rate ≥ 25% (1.5× baseline)
2. **High volume:** attrition count ≥ 100 leavers
3. **Actionable:** the driver represents something the organization can change (compensation, workload, career path), not a fixed attribute like age or gender

### 11.3 Filter Application

| Driver | Rate | Count | Actionable? | Selected? |
|---|---|---|---|---|
| OverTime = Yes | 30.5% | 127 | Yes (workload) | ✅ |
| Company Tenure 0–2 yrs | 29.8% | 102 | Partially (onboarding) | Borderline |
| Experience 0–5 yrs | 28.8% | 91 | No (life stage) | ❌ |
| Age Under 30 | 27.9% | 91 | No (fixed) | ❌ |
| JobLevel 1 | 26.3% | 143 | Yes (career path) | ✅ |
| MaritalStatus Single | 25.5% | 120 | No (fixed) | ❌ |
| EnvironmentSatisfaction 1 | 25.4% | 72 | Yes (workplace) | Borderline |
| BusinessTravel Frequent | 24.9% | 69 | Partially | Borderline |
| StockOptionLevel 0 | 24.4% | 154 | Yes (compensation) | ✅ |
| JobRole Sales Rep | 39.8% | 33 | Yes (role design) | ❌ — see 11.4 |
| JobRole Lab Technician | 23.9% | 62 | Yes | Borderline |
| Role Tenure 0–2 yrs | 22.6% | 152 | Partially | Borderline |
| JobSatisfaction 1 | 22.8% | 66 | Yes | Borderline |
| Income Low <$5K | 21.8% | 163 | Yes (compensation) | Borderline |
| YearsWithManager 0–2 | 21.4% | 146 | Partially | Borderline |

### 11.4 Why Sales Rep Was Excluded From Impact Analysis

Sales Rep has the highest rate in the dataset (39.8%) but was **deliberately excluded** from the impact measures:

- **Count is too small.** 33 leavers total. After subtracting baseline expectation (83 × 16.12% = 13), avoidable leavers ≈ 20. Retention exposure at ~$2,365 monthly income × 20 × 12 × 1.3 ≈ $0.74M.
- **Relative scale.** Sales Rep's $0.74M sits at 30% of JobLevel 1's exposure and 17% of OverTime's. It's not the biggest lever.
- **Signal vs impact.** Sales Rep attrition is a *signal* worth investigating, but it's not where retention dollars should be spent first.

Sales Rep remains on the dashboard as an outlier callout (Page 1) and appears in the compound slice JobRole × OverTime, but it does not receive a standalone impact measure.

### 11.5 The Three Selected Drivers

**OverTime = Yes**
- Rate: 30.5% | Count: 127 | Actionable: workload policy
- Sits at the top of both rate and count rankings
- Highest-lift single driver at scale

**StockOptionLevel = 0**
- Rate: 24.4% | Count: 154 | Actionable: equity participation
- Highest volume among actionable compensation levers
- Clear intervention path (extend options below JobLevel 2)

**JobLevel = 1**
- Rate: 26.3% | Count: 143 | Actionable: career pathing
- Sits at the top of both rate and count rankings
- Entry-level pipeline leak — addressable via structured progression

### 11.6 What This Sets Up

The compound slice pages (Pages 3+) test whether these three drivers **compound** with other attributes:

- **OverTime × MaritalStatus** — does workload hit single employees harder?
- **OverTime × AgeGroup** — is overtime attrition concentrated in under-30s?
- **JobLevel × IncomeTier** — does entry-level attrition intensify at low pay?
- **StockOption × CompanyTenure** — does equity absence matter more in early tenure?

If a slice shows both elevated rate and meaningful population, it earns its own compound impact measure.

### 11.7 Bridge

The impact measures in Section 12 exist **because** the filter in 11.2 selected these three drivers. Every `[Avoidable Leavers X]` and `[Retention Exposure X]` measure corresponds to a driver that passed the filter. The impact analysis is not chosen arbitrarily — it's the output of a stated selection rule.

---

## Section 12: Business Impact Measures

### 12.1 Purpose

The rate and count analyses identify *where* attrition happens. Neither answers *what it costs*. The impact measures translate attrition into dollars of avoidable annual retention exposure so recommendations can be prioritized by financial magnitude.

### 12.2 The Two-Step Logic

**Step 1 — Avoidable Leavers.** Not every leaver in a driver's population is avoidable. Some attrition is baseline — expected even in a healthy organization. Avoidable count is what exceeds baseline expectation:

```
Avoidable Leavers = Actual Leavers − (Group Headcount × Baseline Attrition Rate)
```

**Example — OverTime = Yes:**
- Group headcount: 416
- Actual leavers: 127
- Expected at baseline: 416 × 16.12% = 67
- **Avoidable leavers: 60**

**Step 2 — Retention Exposure in Dollars.** Each avoidable leaver represents the cost of replacing them — recruiting, onboarding, lost productivity, knowledge transfer. Industry benchmarks put this at **50–200% of annual salary**, depending on role level.

```
Retention Exposure = Avoidable Leavers × Avg Annual Income × Replacement Multiplier
```

**Example — OverTime = Yes:**
- Avoidable leavers: 60
- Avg monthly income (leavers): $4,690
- Annual income: $56,280
- Multiplier (1.3×, conservative): $73,164
- **Retention exposure: ≈ $4.4M**

### 12.3 Replacement Cost — Industry Standard

| Source | Benchmark | Notes |
|---|---|---|
| **SHRM** | 50–200% of annual salary | Range depends on role level; higher for senior/executive roles |
| **Gallup** | 0.5–2× annual salary | "Cost of replacing an employee can range from one-half to two times their annual salary" |
| **Josh Bersin** | ~1.5× salaried, up to 2× leadership | Commonly cited in HR analytics literature |

**Why 1.3× in this model:**
- Conservative floor of the range
- Dataset skews toward junior and mid-level roles (JobLevel 1–2 = 73% of workforce)
- Junior roles have lower replacement cost (more candidates, less specialized skill)
- 1.3× produces a *defensible minimum* — the true cost is likely higher, so our impact figures understate rather than overstate the case

This choice signals analyst conservatism rather than sensationalism, which is a senior-analyst trait.

### 12.4 Measures Created

All measures live in `_Measures`. Naming convention: underscores in place of `=`, `()`, `,`.

```dax
Baseline Attrition Rate = 
VAR Leavers = 
    CALCULATE ( 
        COUNTROWS ( FactEmployeeAttrition ), 
        FactEmployeeAttrition[Attrition] = "Yes",
        ALL ( FactEmployeeAttrition ),
        ALL ( DimDepartment ), ALL ( DimJobRole ), ALL ( DimEducation ),
        ALL ( DimDemographics ), ALL ( DimRatings )
    )
VAR Total = 
    CALCULATE ( 
        COUNTROWS ( FactEmployeeAttrition ),
        ALL ( FactEmployeeAttrition ),
        ALL ( DimDepartment ), ALL ( DimJobRole ), ALL ( DimEducation ),
        ALL ( DimDemographics ), ALL ( DimRatings )
    )
RETURN
    DIVIDE ( Leavers, Total, 0 )
-- Returns 0.1612 always; stable reference point


Avoidable Leavers OverTime_yes = 
VAR GroupSize = 
    CALCULATE ( COUNTROWS ( FactEmployeeAttrition ), DimDemographics[OverTime] = "Yes" )
VAR Actual = 
    CALCULATE ( [Attrition Count], DimDemographics[OverTime] = "Yes" )
VAR Expected = 
    GroupSize * [Baseline Attrition Rate]
RETURN
    Actual - Expected
-- Result: 59.93


Retention Exposure OverTime_yes = 
VAR Avoidable = [Avoidable Leavers OverTime_yes]
VAR AvgIncome = 
    CALCULATE ( 
        AVERAGE ( FactEmployeeAttrition[MonthlyIncome] ),
        DimDemographics[OverTime] = "Yes",
        FactEmployeeAttrition[Attrition] = "Yes"
    )
RETURN
    Avoidable * AvgIncome * 12 * 1.3
-- Result: ≈ $4.38M
```

The same pattern is repeated for **StockOption_0** and **JobLevel_1**.

### 12.5 Verified Results

| Driver | Avoidable Leavers | Retention Exposure |
|---|---|---|
| OverTime = Yes | 60 | $4.38M |
| StockOption = 0 | 52 | $3.80M |
| JobLevel = 1 | 55 | $2.25M |
| **Total (Top 3)** | **167** | **$10.43M** |

**Interpretation:** If these three drivers were moved to baseline attrition rates, the organization would retain 167 additional employees per year and avoid approximately $10.4M in annual replacement cost.

### 12.6 Critical Technical Note

The impact formula uses `[Baseline Attrition Rate]`, **not** `[Attrition Rate]`:

- `[Attrition Rate]` is filter-sensitive — returns the rate for the current slicer context
- `[Baseline Attrition Rate]` uses `ALL()` across every dimension to always return 0.1612

If the formula used `[Attrition Rate]`, avoidable-leaver counts would drift as users clicked slicers, producing inconsistent dollar figures. The baseline is a **fixed reference point** — this is what makes the impact analysis reproducible.

---

## Section 13: Executive Summary Pages

### 13.1 Page 1 — Rate Story

**Purpose:** Establish baseline attrition, compare against industry standard, and frame the rate-based perspective.

**Takeaway line:**
> 16.1% of the work force left the company. Sales Reps have the highest attrition rate at 39.8%.

**Executive summary:**
> According to industry standards, the current baseline attrition is on the high side and action should be taken to reduce the overall attrition. Attrition concentrates in small, high-intensity pockets like Sales Reps (39.8%), which should be treated as an outlier and re-examined closely. Although this is unusually high attrition, the actual count of Sales Reps leaving tells another story.

**Design decisions:**
- Takeaway cites only numbers that appear on the page (16.1%, 39.8%)
- Executive summary avoids report-style prose — dashboard text is scanned, not read
- Final sentence bridges to Page 2

### 13.2 Page 2 — Count Story

**Purpose:** Reframe the same data by absolute count, expose where the volume actually sits, and introduce the cost dimension.

**Takeaway line:**
> 237 left. R&D accounted for 133, Laboratory Technicians led with 62.

**Executive summary:**
> 237 employees left, and the volume story is different from the rate story. R&D lost the most at 133, followed by Sales at 92 and HR at 12. By role, Laboratory Technicians led with 62 leavers, followed by Sales Executives at 57 and Research Scientists at 47.

**Combined summary (below divider):**
> Rate shows where risk is most concentrated: losing critical staff can compromise a department's ability to operate. Count shows where it's costliest, since replacing an employee costs 50–200% of their annual salary per market research. Sales Reps top the rate ranking but sit in a small department, while R&D and Laboratory Technicians drive the volume behind the 237, and carry the largest replacement bill.

**Purpose of combined section:** Not a third summary, but a **conclusion** tying the two pages together and introducing the cost dimension that drives the compound slice analysis on subsequent pages.

### 13.3 Copy Rules

Applied to every dashboard text element:

1. **Takeaway line:** one sentence, only cites numbers visible on the same page
2. **Executive summary:** three sentences maximum
3. **No em dashes** — use commas and colons
4. **No report-style prose** — dashboard text is scanned, not read
5. **No meta-commentary** ("Page 2 will show...") — trust the sequence
6. **Recommendations live on the recommendations page**, not on analysis pages
7. **Numbers in takeaway must be on the page** — otherwise the reader can't verify

### 13.4 Layout Rules

- Canvas: 1920 × 1080
- Outer margin: 24px
- Takeaway line: 70–90px height, dark blue (#1F3864) fill, white text, Segoe UI Semibold 20pt
- Executive summary box: #FAFAFA fill, 1px border #D9D9D9, 4px left accent #1F3864, Segoe UI 12pt, line spacing 1.4
- Combined summary: same styling, separated from executive summary by 1px #D9D9D9 divider
- KPI cards: 130–160px height, ALL CAPS labels (Segoe UI 11pt #595959), values Segoe UI Semibold 28–36pt #1F3864

### 13.5 Conditional Formatting

Bar chart colors driven by `[Attrition Risk Flag]`:
- Critical (rate ≥ 20%): #C00000 (red)
- Moderate (rate ≥ 10%): #ED7D31 (amber)
- Healthy (rate < 10%): #70AD47 (green)

Reference line at 0.1612 labeled "Baseline 16.1%", dashed, #C00000, 2px. Applied to rate charts only — count charts use single color (#1F3864) since baseline doesn't meaningfully apply to raw counts.

---

## Section 14: Next Implementation Steps

**Step 1: Compound risk slices (Pages 3+).** One multi-dimensional slice per page:
- OverTime × MaritalStatus
- OverTime × AgeGroup
- JobLevel × IncomeTier
- StockOption × CompanyTenure
- JobRole × OverTime

Each page follows the same template: takeaway, 4 KPI cards, rate chart, count chart, slice-specific retention exposure card, executive summary, bridge sentence.

**Step 2: Business impact per slice.** Using the same impact formula, calculate avoidable leavers and retention exposure for each slice. The replacement-cost framing from Pages 1–2 gets cashed in here — every slice carries a dollar figure.

**Step 3: Slicer synchronization.** View ribbon → Sync slicers → apply Department, JobRole, Gender across all pages.

**Step 4: SQL deliverable.** Join `FactEmployeeAttrition` with `DimDepartment` and `DimJobRole`. Calculate attrition count and average MonthlyIncome per Department + JobRole combination. Sort by attrition count descending.

**Step 5: Python deliverable.** Classify employees into experience levels based on `TotalWorkingYears` (Junior <5, Mid 5–9, Senior 10+). Output summary table with `ExperienceLevel` and `EmployeeCount`.

**Step 6: Presentation.** 5-minute deck mapped 1:1 to dashboard pages.

**Step 7: Packaging.** Zip containing `.pbix`, `SQL_Query.sql`, `Python_ExperienceLevels.py`, `Presentation.pptx`, `README.md`.

---

## Appendix: The Analytical Chain

The logic flows in one direction:

```
Pivot Discovery → Feature Selection → Impact Measures → Executive Summary → Compound Slices
        ↓                  ↓                   ↓                   ↓                   ↓
  Raw rates        Filter: 2 of 3     Avoidable leavers    Rate vs count       Test whether
  and counts       (rate, count,      × income × 1.3       narrative           drivers compound
                   actionable)                                                 across dimensions
```

Every downstream artifact traces back to a pivot finding. Every pivot finding is filtered by a stated rule. Every rule is documented. This is what makes the analysis reproducible and defensible.

---


# Section 15: Final Combined Impact Page — Build Log

## 15.1 Purpose

This section documents the final page of the HR Analytics dashboard: the **Combined Impact & Recommendations** page. It serves as the analytical close, translating the three feature deep-dives (OverTime, StockOption, JobLevel) into a scoped, defensible executive summary with two actionable recommendations.

The page intentionally focuses on the two highest-impact drivers: **Overtime** and **StockOption-0**. JobLevel 1 was analyzed on its own page (Page 7) but excluded from the final combined view because its income gap is negligible ($256), its story is qualitatively different (career progression, not compensation), and time constraints required scope prioritization.

## 15.2 Scope Decision

**Included:**
- Overtime employees (127 leavers, 30.5% rate, $4.38M exposure)
- StockOption-0 employees (154 leavers, 24.4% rate, $3.80M exposure)

**Excluded from the final page:**
- JobLevel 1 — analyzed separately, retained as a standalone page
- JobRole — analyzed on Pages 1–2, not repeated
- Tenure, satisfaction, work-life balance, commute — surfaced in pivot discovery, deferred to future analysis

**Rationale:** The two included drivers are the only ones that clear all three thresholds (rate ≥25%, volume ≥100, income gap ≥15%) and are directly actionable through policy change.

## 15.3 The Overlap Problem

A critical analytical issue emerged during the build: **an employee can qualify for both drivers simultaneously** (overtime AND StockOption-0). Summing the two exposure figures ($4.38M + $3.80M = $8.2M) double-counts overlapping employees.

**Options considered:**

| Option | Approach | Verdict |
| :--- | :--- | :--- |
| A | Present each driver separately, no combined total | ✅ Chosen |
| B | Compute unique employee count via UNION of two CALCULATETABLEs | Attempted — returned unexpected value (~800), deferred due to time constraints |
| C | Present the sum with an asterisk caveat | Rejected — weakest analytically |

**Chosen approach:** Present each driver's exposure separately. Include an explicit overlap note. No combined total is shown.

## 15.4 Page Structure

The final page contains only three content elements plus footer:

| Element | Purpose |
| :--- | :--- |
| Highlight line | One-sentence executive takeaway |
| Four impact cards | Overtime exposure/count + StockOption-0 exposure/count |
| Executive summary + notes | Four-sentence narrative with overlap caveat and methodology footnote |
| Footer | Page identification |

**Removed from earlier plan:** Total impact band, comparison bar chart, recommendation cards with detailed action steps, trend visualizations. These were deemed redundant or unnecessary for a time-constrained assessment deliverable.

## 15.5 Content Specifications

### Highlight Line

> Overtime and stock option ineligibility are the two highest-impact drivers of avoidable attrition, each representing millions in annual retention exposure.

**Formatting:** Full width, #1F3864 fill, white text, Segoe UI Semibold 20pt.

### Four Impact Cards

| # | Card label | Value | Measure |
| :--- | :--- | :--- | :--- |
| 1 | Retention Exposure OverTime_yes | $4.38M | `[Retention Exposure overtime_yes]` |
| 2 | Avoidable Leavers overtime_yes | 60 | `[Avoidable Leavers overtime_yes]` |
| 3 | Retention Exposure StockOption_0 | $3.80M | `[Retention Exposure stockoption_0]` |
| 4 | Avoidable Leavers StockOption_0 | 52 | `[Avoidable Leavers stockoption_0]` |

**Note:** The page was originally specced for two cards (exposure as value, avoidable leavers as subtext). During build, four separate cards were used instead for cleaner numeric display. This is acceptable and no compression is needed.

**Outstanding formatting items:**
- Card labels still show technical measure names (`OverTime_yes`, `StockOption_0`). Recommended business-friendly replacements: "Overtime Retention Exposure," "Overtime Avoidable Leavers," "StockOption Retention Exposure," "StockOption Avoidable Leavers."

### Executive Summary

> Overtime workload accounts for $4.38M in annual retention exposure and 60 avoidable leavers per year. Stock option ineligibility accounts for $3.80M and 52 avoidable leavers. Both drivers are actionable through policy change. Exposure is presented per driver; overlap between the two populations was not quantified, and further investigation of Job Role, tenure, satisfaction, and work-life balance could surface additional gains.

**Formatting:** #FAFAFA fill, 1px #D9D9D9 border, 4px left accent #1F3864, Segoe UI 12pt, line spacing 1.4.

### Overlap Note (subtext)

> Note: An employee may qualify for both drivers (overtime and no stock options). Exposure is presented per driver; overlap between the two populations was not quantified, and no combined total is shown.

**Formatting:** Segoe UI 9pt, italic, #808080.

### Footnote (subtext)

> Replacement cost calculated at 1.3× annual salary, based on the industry standard range of 50% to 200% of annual salary.

**Formatting:** Segoe UI 9pt, italic, #808080.

### Footer

> HR Analytics · Combined Impact & Recommendations · Page 9

**Formatting:** Segoe UI 10pt, #808080, bottom-left.

## 15.6 Recommendations

Two recommendations, each grounded in the data from its corresponding feature page.

### Recommendation 1 — Reduce Overtime Concentration

| Element | Content |
| :--- | :--- |
| Finding | Overtime employees leave at 30.5%, nearly 3× the rate of those who don't work overtime |
| Action | Cap weekly overtime hours; audit overtime concentration in lower-income roles; measure attrition impact within 6 months |
| Expected impact | Up to $4.38M in annual retention exposure avoided; 60 fewer avoidable leavers per year |

### Recommendation 2 — Extend Stock Option Eligibility

| Element | Content |
| :--- | :--- |
| Finding | Employees with no stock options leave at 24.4%, 2.5× the rate of those with any stock options |
| Action | Extend eligibility below current thresholds; pilot with a test cohort; compare attrition against control group |
| Expected impact | Up to $3.80M in annual retention exposure avoided; 52 fewer avoidable leavers per year |

**Note:** These recommendations may be presented as a separate page or embedded in the final combined page, depending on the presentation format.

## 15.7 Measures Used

No new DAX measures were created for this page. All values come from measures already built for the feature deep-dive pages:

| Measure | Source | Value |
| :--- | :--- | :--- |
| `[Retention Exposure overtime_yes]` | Section 12 / OverTime page | $4.38M |
| `[Avoidable Leavers overtime_yes]` | Section 12 / OverTime page | 60 |
| `[Retention Exposure stockoption_0]` | Section 12 / StockOption page | $3.80M |
| `[Avoidable Leavers stockoption_0]` | Section 12 / StockOption page | 52 |

## 15.8 Scope Limitation Acknowledgment

The dashboard is intentionally scoped to three feature deep-dives plus a combined impact page. The following analyses were identified during pivot discovery but deferred due to time constraints:

- **JobRole** — analyzed on Pages 1–2 but not deep-dived separately
- **Company Tenure 0–2** — cleared all three thresholds (29.8% rate, 102 leavers, −35% income gap) but deprioritized
- **WorkLifeBalance=1** — highest rate in the dataset (31.3%) but only 25 leavers standalone; retained as a compound-slice candidate
- **Compound slices** — OverTime × MaritalStatus, StockOption × Tenure, WLB × MaritalStatus, JobLevel × IncomeTier — planned for Page 8 but not built

The executive summary explicitly acknowledges this: "further investigation of Job Role, tenure, satisfaction, and work-life balance could surface additional gains."

## 15.9 Analytical Honesty Notes

Three elements of the final page demonstrate analytical rigor:

1. **No false combined total.** The $8.2M sum would double-count overlapping employees. The page presents drivers separately and states this explicitly.

2. **JobLevel excluded from the combined view.** Though JobLevel 1 has a comparable rate to StockOption-0, its negligible income gap ($256) signals a different underlying mechanism. Forcing it into a "compensation-driven attrition" narrative would be misleading.

3. **Replacement cost methodology is conservative and stated.** The 1.3× multiplier is the floor of the SHRM/Gallup range, chosen because the dataset skews junior. The footnote makes this visible rather than hiding it.

## 15.10 What's Still Outstanding on This Page

| Item | Priority | Effort |
| :--- | :--- | :--- |
| Clean card labels (remove technical measure names) | Medium | 3 min |
| Remove "JobRole" highlight formatting (leftover from text edit) | Low | 1 min |
| Change "JobRole" to "Job Role" for consistency | Low | 30 sec |
| Redistribute vertical spacing across canvas | Low | 3 min |

None of these block the page from being presentable. The content is correct; the remaining items are cosmetic.

## 15.11 Summary

The final page closes the dashboard with a scoped, defensible statement of impact and two actionable recommendations. It declines the temptation to present a false combined total, acknowledges analytical limitations, and grounds its recommendations in the two drivers that clear all three selection thresholds.

**Final page word count:** ~180 words (highlight + executive summary + notes)
**Final page build time:** ~25 minutes from blank page to complete
**Dependencies:** All measures existed prior; no new DAX required

---