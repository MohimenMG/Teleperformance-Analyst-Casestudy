"""
Rebuilds the semantic model (TMDL) of the HR attrition PBIP as a clean star schema.

Run from anywhere:  python "PowerBI Assessment/tools/build_model.py"
Then open EmplyeeAttrtion_TPAssessment.pbip in Power BI Desktop and refresh.

Design:
  FactEmployee        one row per employee (grain), numeric facts, 0/1 AttritionFlag, band columns
  DimDepartment       natural key Department
  DimJobRole          natural key JobRole (9 rows - no longer bundled with level/stock/hours)
  DimJobLevel         JobLevel 1-5 + label
  DimStockOption      StockOptionLevel 0-3 + label
  DimEducation        Education 1-5 + label
  DimEducationField   natural key EducationField
  DimEmployeeProfile  Kimball junk dimension: Gender, MaritalStatus, BusinessTravel, OverTime
  DimRatings          Kimball junk dimension: the six 1-4 survey/performance scores with labels
  'Replacement Cost Multiplier'  what-if parameter (default 1.3)
  'Attrition Driver'             field parameter used by the Driver Explorer page
"""
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
SM = ROOT / "EmplyeeAttrtion_TPAssessment.SemanticModel"
DEF = SM / "definition"
SOURCE_XLSX = ROOT / "GBS BI HUB - BI Developer - HR Attrition Case Study.xlsx"

T = "\t"


def indent(text: str, n: int) -> str:
    return "\n".join((T * n + line) if line.strip() else "" for line in text.strip("\n").splitlines())


def column(name, dtype, source=None, *, hidden=False, fmt=None, sort_by=None, summarize="none",
           folder=None, extra=""):
    q = f"'{name}'" if any(c in name for c in " -().") else name
    lines = [f"column {q}", f"{T}dataType: {dtype}"]
    if fmt:
        lines.append(f"{T}formatString: {fmt}")
    if hidden:
        lines.append(f"{T}isHidden")
    if folder:
        lines.append(f"{T}displayFolder: {folder}")
    lines.append(f"{T}summarizeBy: {summarize}")
    lines.append(f"{T}sourceColumn: {source or name}")
    if sort_by:
        sq = f"'{sort_by}'" if any(c in sort_by for c in " -().") else sort_by
        lines.append(f"{T}sortByColumn: {sq}")
    if extra:
        lines.append(extra)
    lines.append("")
    lines.append(f"{T}annotation SummarizationSetBy = User")
    return "\n".join(lines)


def m_table(name, columns, m_source, description=""):
    q = f"'{name}'" if " " in name else name
    out = []
    if description:
        out.append(f"/// {description}")
    out.append(f"table {q}")
    out.append("")
    for c in columns:
        out.append(indent(c, 1))
        out.append("")
    out.append(f"{T}partition {q} = m")
    out.append(f"{T * 2}mode: import")
    out.append(f"{T * 2}source =")
    out.append(indent(m_source, 4))
    out.append("")
    out.append(f"{T}annotation PBI_ResultType = Table")
    return "\n".join(out) + "\n"


# --------------------------------------------------------------------------------------------
# Power Query
# --------------------------------------------------------------------------------------------
EXPRESSIONS = f'''
expression SourceFile = "{SOURCE_XLSX}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]
	annotation PBI_ResultType = Text

/// Typed, cleaned copy of the HR sheet. Not loaded - every table below references it.
expression Staging_HR =
		let
		    Source = Excel.Workbook(File.Contents(SourceFile), null, true),
		    Sheet = Source{{[Item = "WA_Fn-UseC_-HR-Employee-Attriti", Kind = "Sheet"]}}[Data],
		    Promoted = Table.PromoteHeaders(Sheet, [PromoteAllScalars = true]),
		    Typed = Table.TransformColumnTypes(Promoted, {{
		        {{"Age", Int64.Type}}, {{"Attrition", type text}}, {{"BusinessTravel", type text}}, {{"DailyRate", Int64.Type}},
		        {{"Department", type text}}, {{"DistanceFromHome", Int64.Type}}, {{"Education", Int64.Type}}, {{"EducationField", type text}},
		        {{"EmployeeNumber", Int64.Type}}, {{"EnvironmentSatisfaction", Int64.Type}}, {{"Gender", type text}}, {{"HourlyRate", Int64.Type}},
		        {{"JobInvolvement", Int64.Type}}, {{"JobLevel", Int64.Type}}, {{"JobRole", type text}}, {{"JobSatisfaction", Int64.Type}},
		        {{"MaritalStatus", type text}}, {{"MonthlyIncome", Int64.Type}}, {{"MonthlyRate", Int64.Type}}, {{"NumCompaniesWorked", Int64.Type}},
		        {{"OverTime", type text}}, {{"PercentSalaryHike", Int64.Type}}, {{"PerformanceRating", Int64.Type}},
		        {{"RelationshipSatisfaction", Int64.Type}}, {{"StockOptionLevel", Int64.Type}}, {{"TotalWorkingYears", Int64.Type}},
		        {{"TrainingTimesLastYear", Int64.Type}}, {{"WorkLifeBalance", Int64.Type}}, {{"YearsAtCompany", Int64.Type}},
		        {{"YearsInCurrentRole", Int64.Type}}, {{"YearsSinceLastPromotion", Int64.Type}}, {{"YearsWithCurrManager", Int64.Type}}
		    }}),
		    // Constant columns carry no information (EmployeeCount = 1, Over18 = Y, StandardHours = 80)
		    DroppedConstants = Table.RemoveColumns(Typed, {{"EmployeeCount", "Over18", "StandardHours"}}, MissingField.Ignore),
		    CleanTravel = Table.TransformColumns(DroppedConstants, {{{{"BusinessTravel", each Text.Replace(Text.Replace(_, "Travel_", "Travel "), "Non-Travel", "Non-Travel"), type text}}}}),
		    Flag = Table.AddColumn(CleanTravel, "AttritionFlag", each if [Attrition] = "Yes" then 1 else 0, Int64.Type)
		in
		    Flag
	annotation PBI_ResultType = Table
'''

# Band helper: returns {{label, order}} for a value given ascending upper bounds (exclusive)
BAND_FN = '''
		    Band = (v as number, bounds as list, labels as list) as record =>
		        let i = List.Count(List.Select(bounds, each v >= _)) in [Label = labels{i}, Order = i + 1],
		    AddBand = (t as table, src as text, name as text, bounds as list, labels as list) as table =>
		        let
		            withRec = Table.AddColumn(t, name & "__rec", each Band(Record.Field(_, src), bounds, labels)),
		            expanded = Table.ExpandRecordColumn(withRec, name & "__rec", {"Label", "Order"}, {name, name & " Order"})
		        in
		            Table.TransformColumnTypes(expanded, {{name, type text}, {name & " Order", Int64.Type}}),
'''

FACT_M = '''
let
    Source = Staging_HR,
''' + BAND_FN.replace("\t\t    ", "    ") + '''
    // Task 8 buckets: Junior (<5), Mid (5-9), Senior (10+)
    B1 = AddBand(Source, "TotalWorkingYears", "Experience Level", {5, 10}, {"Junior (<5 yrs)", "Mid (5-9 yrs)", "Senior (10+ yrs)"}),
    B2 = AddBand(B1, "Age", "Age Group", {30, 40, 50}, {"Under 30", "30-39", "40-49", "50+"}),
    B3 = AddBand(B2, "MonthlyIncome", "Income Band", {5000, 10000, 15000}, {"< $5K", "$5K-$10K", "$10K-$15K", "$15K+"}),
    B4 = AddBand(B3, "YearsAtCompany", "Tenure Band", {3, 6, 11}, {"0-2 yrs (new hire)", "3-5 yrs", "6-10 yrs", "11+ yrs"}),
    B5 = AddBand(B4, "DistanceFromHome", "Distance Band", {6, 16}, {"Near (1-5)", "Moderate (6-15)", "Far (16+)"}),
    B6 = AddBand(B5, "YearsSinceLastPromotion", "Promotion Gap", {2, 5}, {"Recent (0-1 yr)", "2-4 yrs", "Stagnant (5+ yrs)"}),
    // Junk-dimension surrogate keys
    WithProfile = Table.NestedJoin(B6, {"Gender", "MaritalStatus", "BusinessTravel", "OverTime"}, DimEmployeeProfile,
                                   {"Gender", "MaritalStatus", "Business Travel", "OverTime"}, "P", JoinKind.LeftOuter),
    ProfileKey = Table.ExpandTableColumn(WithProfile, "P", {"ProfileKey"}),
    WithRating = Table.NestedJoin(ProfileKey,
        {"EnvironmentSatisfaction", "JobSatisfaction", "RelationshipSatisfaction", "WorkLifeBalance", "JobInvolvement", "PerformanceRating"}, DimRatings,
        {"Environment Satisfaction Code", "Job Satisfaction Code", "Relationship Satisfaction Code", "Work-Life Balance Code", "Job Involvement Code", "Performance Rating Code"},
        "R", JoinKind.LeftOuter),
    RatingKey = Table.ExpandTableColumn(WithRating, "R", {"RatingKey"}),
    Final = Table.RemoveColumns(RatingKey, {"Gender", "MaritalStatus", "BusinessTravel", "OverTime",
        "EnvironmentSatisfaction", "JobSatisfaction", "RelationshipSatisfaction", "WorkLifeBalance", "JobInvolvement", "PerformanceRating"})
in
    Final
'''

fact_cols = [
    column("EmployeeNumber", "int64", fmt="0"),
    column("Attrition", "string", folder="Attrition"),
    column("AttritionFlag", "int64", fmt="0", hidden=True),
    # keys (hidden)
    *[column(k, t, hidden=True) for k, t in [("Department", "string"), ("JobRole", "string"), ("JobLevel", "int64"),
                                               ("StockOptionLevel", "int64"), ("Education", "int64"),
                                               ("EducationField", "string"), ("ProfileKey", "int64"), ("RatingKey", "int64")]],
    # numeric facts
    *[column(c, "int64", fmt="#,0", summarize="average", folder="Facts") for c in [
        "Age", "MonthlyIncome", "DailyRate", "HourlyRate", "MonthlyRate", "DistanceFromHome", "NumCompaniesWorked",
        "PercentSalaryHike", "TotalWorkingYears", "TrainingTimesLastYear", "YearsAtCompany", "YearsInCurrentRole",
        "YearsSinceLastPromotion", "YearsWithCurrManager"]],
]
for band in ["Experience Level", "Age Group", "Income Band", "Tenure Band", "Distance Band", "Promotion Gap"]:
    fact_cols.append(column(band, "string", sort_by=f"{band} Order", folder="Bands"))
    fact_cols.append(column(f"{band} Order", "int64", hidden=True))


def lookup_m(rows, cols):
    body = ", ".join("{" + ", ".join(repr(v).replace("'", '"') for v in r) + "}" for r in rows)
    types = ", ".join(f"{c} = {t}" for c, t in cols)
    return f"#table(type table [{types}], {{{body}}})"


DIMS = {
    "DimDepartment": ([column("Department", "string")],
                      'let\n    Source = Table.Distinct(Table.SelectColumns(Staging_HR, {"Department"}))\nin\n    Source',
                      "Department (natural key)."),
    "DimJobRole": ([column("JobRole", "string", source="JobRole")],
                   'let\n    Source = Table.Distinct(Table.SelectColumns(Staging_HR, {"JobRole"}))\nin\n    Source',
                   "Job role only - one row per role (9 rows)."),
    "DimEducationField": ([column("EducationField", "string")],
                          'let\n    Source = Table.Distinct(Table.SelectColumns(Staging_HR, {"EducationField"}))\nin\n    Source',
                          "Field of education (natural key)."),
    "DimJobLevel": ([column("JobLevel", "int64", fmt="0", hidden=True), column("Job Level", "string", sort_by="JobLevel")],
                    "let\n    Source = " + lookup_m([(1, "1 - Entry"), (2, "2 - Junior"), (3, "3 - Mid"), (4, "4 - Senior"), (5, "5 - Executive")],
                                                   [("JobLevel", "Int64.Type"), ('#"Job Level"', "text")]) + "\nin\n    Source",
                    "Job level 1-5 with readable labels."),
    "DimStockOption": ([column("StockOptionLevel", "int64", fmt="0", hidden=True), column("Stock Option", "string", sort_by="StockOptionLevel")],
                       "let\n    Source = " + lookup_m([(0, "0 - None"), (1, "1 - Low"), (2, "2 - Medium"), (3, "3 - High")],
                                                      [("StockOptionLevel", "Int64.Type"), ('#"Stock Option"', "text")]) + "\nin\n    Source",
                       "Stock option level 0-3 with readable labels."),
    "DimEducation": ([column("Education", "int64", fmt="0", hidden=True), column("Education Level", "string", sort_by="Education")],
                     "let\n    Source = " + lookup_m([(1, "Below College"), (2, "College"), (3, "Bachelor"), (4, "Master"), (5, "Doctor")],
                                                    [("Education", "Int64.Type"), ('#"Education Level"', "text")]) + "\nin\n    Source",
                     "Education level 1-5 with readable labels."),
    "DimEmployeeProfile": ([column("ProfileKey", "int64", hidden=True), column("Gender", "string"), column("MaritalStatus", "string", sort_by=None),
                            column("Business Travel", "string"), column("OverTime", "string")],
                           'let\n    Source = Table.Distinct(Table.SelectColumns(Staging_HR, {"Gender", "MaritalStatus", "BusinessTravel", "OverTime"})),\n'
                           '    Renamed = Table.RenameColumns(Source, {{"BusinessTravel", "Business Travel"}}),\n'
                           '    Keyed = Table.AddIndexColumn(Renamed, "ProfileKey", 1, 1, Int64.Type)\nin\n    Keyed',
                           "Kimball junk dimension: low-cardinality employee flags with no natural home."),
}

SAT = '{"Low", "Medium", "High", "Very High"}'
WLB = '{"Bad", "Good", "Better", "Best"}'
PERF = '{"Low", "Good", "Excellent", "Outstanding"}'
ratings = [("EnvironmentSatisfaction", "Environment Satisfaction", SAT), ("JobSatisfaction", "Job Satisfaction", SAT),
           ("RelationshipSatisfaction", "Relationship Satisfaction", SAT), ("WorkLifeBalance", "Work-Life Balance", WLB),
           ("JobInvolvement", "Job Involvement", SAT), ("PerformanceRating", "Performance Rating", PERF)]
rating_m = ['let',
            '    Source = Table.Distinct(Table.SelectColumns(Staging_HR, {' + ", ".join(f'"{s}"' for s, _, _ in ratings) + '})),',
            '    Renamed = Table.RenameColumns(Source, {' + ", ".join(f'{{"{s}", "{n} Code"}}' for s, n, _ in ratings) + '}),']
prev = "Renamed"
for i, (s, n, labels) in enumerate(ratings):
    rating_m.append(f'    L{i} = Table.AddColumn({prev}, "{n}", each {labels}{{[#"{n} Code"] - 1}}, type text),')
    prev = f"L{i}"
rating_m += [f'    Keyed = Table.AddIndexColumn({prev}, "RatingKey", 1, 1, Int64.Type)', 'in', '    Keyed']
rating_cols = [column("RatingKey", "int64", hidden=True)]
for _, n, _ in ratings:
    rating_cols += [column(n, "string", sort_by=f"{n} Code"), column(f"{n} Code", "int64", fmt="0", hidden=True)]
DIMS["DimRatings"] = (rating_cols, "\n".join(rating_m),
                      "Kimball junk dimension: the six 1-4 survey and performance scores, with labels.")

# --------------------------------------------------------------------------------------------
# Measures
# --------------------------------------------------------------------------------------------
MEASURES = [
    # name, folder, format, expression, description
    ("Headcount", "1 Core", "#,0", "COUNTROWS ( FactEmployee )", "Number of employees in the current filter context."),
    ("Leavers", "1 Core", "#,0", "SUM ( FactEmployee[AttritionFlag] )", "Employees who left (Attrition = Yes)."),
    ("Stayers", "1 Core", "#,0", "[Headcount] - [Leavers]", ""),
    ("Attrition Rate", "1 Core", "0.0%", "DIVIDE ( [Leavers], [Headcount] )", "Leavers / Headcount."),
    ("Company Attrition Rate", "2 Baseline", "0.0%",
     "CALCULATE ( [Attrition Rate], REMOVEFILTERS () )",
     "Company-wide attrition rate. Ignores every filter so it is a fixed benchmark (16.1%)."),
    ("Rate vs Company (pp)", "2 Baseline", "+0.0%;-0.0%;0.0%", "[Attrition Rate] - [Company Attrition Rate]",
     "Percentage-point gap between this group and the company rate."),
    ("Attrition Risk Index", "2 Baseline", "0.00x", "DIVIDE ( [Attrition Rate], [Company Attrition Rate] )",
     "1.00 = company average; 2.00 = twice as likely to leave."),
    ("Avg Monthly Income", "3 Pay & Tenure", "$#,0", "AVERAGE ( FactEmployee[MonthlyIncome] )", ""),
    ("Avg Monthly Income (Leavers)", "3 Pay & Tenure", "$#,0",
     "CALCULATE ( [Avg Monthly Income], FactEmployee[AttritionFlag] = 1 )", ""),
    ("Avg Monthly Income (Stayers)", "3 Pay & Tenure", "$#,0",
     "CALCULATE ( [Avg Monthly Income], FactEmployee[AttritionFlag] = 0 )", ""),
    ("Income Gap (Leavers vs Stayers)", "3 Pay & Tenure", "$#,0;-$#,0;$#,0",
     "[Avg Monthly Income (Leavers)] - [Avg Monthly Income (Stayers)]", "Negative = leavers earn less."),
    ("Avg Years at Company", "3 Pay & Tenure", "0.0", "AVERAGE ( FactEmployee[YearsAtCompany] )", ""),
    ("Avg Years at Company (Leavers)", "3 Pay & Tenure", "0.0",
     "CALCULATE ( [Avg Years at Company], FactEmployee[AttritionFlag] = 1 )", ""),
    ("Avg Years at Company (Stayers)", "3 Pay & Tenure", "0.0",
     "CALCULATE ( [Avg Years at Company], FactEmployee[AttritionFlag] = 0 )", ""),
    ("Expected Leavers", "4 Impact", "#,0.0", "[Headcount] * [Company Attrition Rate]",
     "Leavers this group would have if it left at the company rate."),
    ("Avoidable Leavers", "4 Impact", "#,0;-#,0;0", "[Leavers] - [Expected Leavers]",
     "Leavers above the company-rate expectation. Negative = group retains better than average."),
    ("Replacement Cost Multiplier Value", "4 Impact", "0.0x",
     "SELECTEDVALUE ( 'Replacement Cost Multiplier'[Replacement Cost Multiplier], 1.3 )",
     "Replacement cost as a multiple of annual salary. Default 1.3x (industry range 0.5x-2.0x)."),
    ("Retention Exposure", "4 Impact", "$#,0",
     "VAR Avoidable = [Avoidable Leavers]\nVAR AnnualPay = [Avg Monthly Income (Leavers)] * 12\nRETURN\n    IF ( Avoidable > 0, Avoidable * AnnualPay * [Replacement Cost Multiplier Value] )",
     "Annual replacement cost of avoidable leavers = avoidable leavers x avg leaver annual pay x multiplier."),
    # Headline KPIs (thin wrappers over the generic measures)
    ("Overtime Attrition Rate", "5 Headline KPIs", "0.0%", 'CALCULATE ( [Attrition Rate], DimEmployeeProfile[OverTime] = "Yes" )', ""),
    ("Non-Overtime Attrition Rate", "5 Headline KPIs", "0.0%", 'CALCULATE ( [Attrition Rate], DimEmployeeProfile[OverTime] = "No" )', ""),
    ("Overtime Multiplier", "5 Headline KPIs", "0.0x", "DIVIDE ( [Overtime Attrition Rate], [Non-Overtime Attrition Rate] )",
     "How many times more likely overtime employees are to leave."),
    ("Overtime Avoidable Leavers", "5 Headline KPIs", "#,0", 'CALCULATE ( [Avoidable Leavers], DimEmployeeProfile[OverTime] = "Yes" )', ""),
    ("Overtime Retention Exposure", "5 Headline KPIs", "$#,0", 'CALCULATE ( [Retention Exposure], DimEmployeeProfile[OverTime] = "Yes" )', ""),
    ("No Stock Option Attrition Rate", "5 Headline KPIs", "0.0%", "CALCULATE ( [Attrition Rate], DimStockOption[StockOptionLevel] = 0 )", ""),
    ("No Stock Option Avoidable Leavers", "5 Headline KPIs", "#,0", "CALCULATE ( [Avoidable Leavers], DimStockOption[StockOptionLevel] = 0 )", ""),
    ("No Stock Option Retention Exposure", "5 Headline KPIs", "$#,0", "CALCULATE ( [Retention Exposure], DimStockOption[StockOptionLevel] = 0 )", ""),
    ("Attrition Rate Colour", "6 Formatting", "",
     'VAR Rate = [Attrition Rate]\nVAR Company = [Company Attrition Rate]\nRETURN\n    SWITCH ( TRUE (), Rate >= Company * 1.25, "#D64550", Rate > Company, "#E8A33D", "#2E9E6A" )',
     "Bar colour for rate charts: red = 25%+ above company rate, amber = above, green = at or below."),
    ("Employees with Overtime or No Stock Options", "5 Headline KPIs", "#,0",
     'CALCULATE (\n    [Headcount],\n    FILTER (\n        SUMMARIZE ( FactEmployee, DimEmployeeProfile[OverTime], DimStockOption[StockOptionLevel] ),\n        DimEmployeeProfile[OverTime] = "Yes" || DimStockOption[StockOptionLevel] = 0\n    )\n)',
     "Union of the two driver groups (they overlap, so exposures must not be added)."),
]


def measures_table():
    out = ["/// Home table for all measures.", "table _Measures", ""]
    for name, folder, fmt, expr, desc in MEASURES:
        if desc:
            out.append(f"{T}/// {desc}")
        if "\n" in expr:
            out.append(f"{T}measure '{name}' =")
            out.append(indent(expr, 3))
        else:
            out.append(f"{T}measure '{name}' = {expr}")
        if fmt:
            out.append(f"{T * 2}formatString: {fmt}")
        out.append(f"{T * 2}displayFolder: {folder}")
        out.append("")
    out += [f"{T}column Placeholder", f"{T * 2}dataType: string", f"{T * 2}isHidden", f"{T * 2}summarizeBy: none",
            f"{T * 2}sourceColumn: Placeholder", "",
            f"{T}partition _Measures = m", f"{T * 2}mode: import", f"{T * 2}source =",
            indent('let\n    Source = #table(type table [Placeholder = text], {})\nin\n    Source', 4), "",
            f"{T}annotation PBI_ResultType = Table"]
    return "\n".join(out) + "\n"


WHATIF = '''/// What-if parameter: replacement cost as a multiple of annual salary.
table 'Replacement Cost Multiplier'

	column 'Replacement Cost Multiplier'
		dataType: double
		formatString: 0.0x
		summarizeBy: none
		sourceColumn: [Value]

	partition 'Replacement Cost Multiplier' = calculated
		mode: import
		source = SELECTCOLUMNS ( GENERATESERIES ( 5, 20, 1 ), "Value", [Value] / 10 )

	annotation PBI_Id = 7d1c5a0e4b6f4f0f9a3d2b1c0e9f8a7b
'''

DRIVERS = [
    ("Overtime", "DimEmployeeProfile", "OverTime"), ("Stock Option", "DimStockOption", "Stock Option"),
    ("Job Level", "DimJobLevel", "Job Level"), ("Job Role", "DimJobRole", "JobRole"),
    ("Department", "DimDepartment", "Department"), ("Marital Status", "DimEmployeeProfile", "MaritalStatus"),
    ("Business Travel", "DimEmployeeProfile", "Business Travel"), ("Age Group", "FactEmployee", "Age Group"),
    ("Income Band", "FactEmployee", "Income Band"), ("Tenure Band", "FactEmployee", "Tenure Band"),
    ("Experience Level", "FactEmployee", "Experience Level"), ("Promotion Gap", "FactEmployee", "Promotion Gap"),
    ("Distance Band", "FactEmployee", "Distance Band"), ("Job Satisfaction", "DimRatings", "Job Satisfaction"),
    ("Environment Satisfaction", "DimRatings", "Environment Satisfaction"), ("Work-Life Balance", "DimRatings", "Work-Life Balance"),
    ("Job Involvement", "DimRatings", "Job Involvement"), ("Education Level", "DimEducation", "Education Level"),
    ("Gender", "DimEmployeeProfile", "Gender"),
]
driver_rows = ",\n".join(f'    ( "{lbl}", NAMEOF ( \'{t}\'[{c}] ), {i} )' for i, (lbl, t, c) in enumerate(DRIVERS))
FIELD_PARAM = f'''/// Field parameter: lets the Driver Explorer page switch its axis between attrition drivers.
table 'Attrition Driver'

	column 'Attrition Driver'
		dataType: string
		summarizeBy: none
		sourceColumn: [Value1]
		sortByColumn: 'Attrition Driver Order'

		relatedColumnDetails
			groupByColumn: 'Attrition Driver Fields'

	column 'Attrition Driver Fields'
		dataType: string
		isHidden
		summarizeBy: none
		sourceColumn: [Value2]
		sortByColumn: 'Attrition Driver Order'

		extendedProperty ParameterMetadata =
				{{
				  "version": 3,
				  "kind": 2
				}}

	column 'Attrition Driver Order'
		dataType: int64
		isHidden
		summarizeBy: none
		sourceColumn: [Value3]

	partition 'Attrition Driver' = calculated
		mode: import
		source =
				{{
{indent(driver_rows, 4)}
				}}

	annotation PBI_Id = 3f2a9c7e5d1b4e8a9c0d7e6f5a4b3c2d
'''

RELS = [("Department", "DimDepartment", "Department"), ("JobRole", "DimJobRole", "JobRole"),
        ("JobLevel", "DimJobLevel", "JobLevel"), ("StockOptionLevel", "DimStockOption", "StockOptionLevel"),
        ("Education", "DimEducation", "Education"), ("EducationField", "DimEducationField", "EducationField"),
        ("ProfileKey", "DimEmployeeProfile", "ProfileKey"), ("RatingKey", "DimRatings", "RatingKey")]


def main():
    # wipe old model artefacts that reference removed tables
    tables = DEF / "tables"
    shutil.rmtree(tables, ignore_errors=True)
    tables.mkdir(parents=True)
    for stale in [DEF / "cultures", SM / "diagramLayout.json", SM / ".pbi" / "cache.abf"]:
        if stale.is_dir():
            shutil.rmtree(stale)
        elif stale.exists():
            stale.unlink()

    (DEF / "expressions.tmdl").write_text(EXPRESSIONS.lstrip(), encoding="utf-8")
    (tables / "FactEmployee.tmdl").write_text(
        m_table("FactEmployee", fact_cols, FACT_M, "One row per employee (grain). Numeric facts, 0/1 attrition flag and band attributes."),
        encoding="utf-8")
    for name, (cols, m, desc) in DIMS.items():
        (tables / f"{name}.tmdl").write_text(m_table(name, cols, m, desc), encoding="utf-8")
    (tables / "_Measures.tmdl").write_text(measures_table(), encoding="utf-8")
    (tables / "Replacement Cost Multiplier.tmdl").write_text(WHATIF, encoding="utf-8")
    (tables / "Attrition Driver.tmdl").write_text(FIELD_PARAM, encoding="utf-8")

    rel = []
    for fk, dim, pk in RELS:
        rel += [f"relationship Fact_{fk}_{dim}", f"{T}fromColumn: FactEmployee.{fk}", f"{T}toColumn: {dim}.{pk}", ""]
    (DEF / "relationships.tmdl").write_text("\n".join(rel), encoding="utf-8")

    order = ["FactEmployee", *DIMS.keys(), "_Measures", "Replacement Cost Multiplier", "Attrition Driver"]
    model = ["model Model", f"{T}culture: en-US", f"{T}defaultPowerBIDataSourceVersion: powerBI_V3",
             f"{T}discourageImplicitMeasures", f"{T}sourceQueryCulture: en-US", f"{T}dataAccessOptions",
             f"{T * 2}legacyRedirects", f"{T * 2}returnErrorValuesAsNull", "",
             "annotation __PBI_TimeIntelligenceEnabled = 0", "",
             'annotation PBI_ProTooling = ["DevMode"]', ""]
    model += [f"ref table '{t}'" if " " in t else f"ref table {t}" for t in order]
    (DEF / "model.tmdl").write_text("\n".join(model) + "\n", encoding="utf-8")
    print("model written:", len(order), "tables,", len(MEASURES), "measures")


if __name__ == "__main__":
    main()
