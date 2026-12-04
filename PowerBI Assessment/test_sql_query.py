"""
HR Analytics: SQL Query Test
Builds the star schema (FactEmployeeAttrition, DimDepartment, DimJobRole)
in an in-memory SQLite database from the Excel source, then runs the
Department x JobRole attrition query and prints the result.
"""

import sqlite3
import pandas as pd

# ---------------------------------------------------------------------------
# STEP 1 — Load the flat Excel source
# ---------------------------------------------------------------------------
XLSX_PATH = "GBS BI HUB - BI Developer - HR Attrition Case Study.xlsx"
SHEET_NAME = "WA_Fn-UseC_-HR-Employee-Attriti"

df = pd.read_excel(XLSX_PATH, sheet_name=SHEET_NAME)
print(f"Loaded {len(df)} rows from Excel")

# ---------------------------------------------------------------------------
# STEP 2 — Build the three star-schema tables from the flat file
# ---------------------------------------------------------------------------

# DimDepartment: unique Department values with an ID
dim_department = (
    df[["Department"]]
    .drop_duplicates()
    .reset_index(drop=True)
    .assign(DepartmentID=lambda x: x.index + 1)
    [["DepartmentID", "Department"]]
)

# DimJobRole: unique JobRole values with an ID
dim_jobrole = (
    df[["JobRole"]]
    .drop_duplicates()
    .reset_index(drop=True)
    .assign(JobRoleID=lambda x: x.index + 1)
    [["JobRoleID", "JobRole"]]
)

# FactEmployeeAttrition: attach the IDs back onto the flat file
fact = (
    df
    .merge(dim_department, on="Department", how="left")
    .merge(dim_jobrole, on="JobRole", how="left")
)

# Keep only the columns the query needs
fact = fact[[
    "EmployeeNumber",
    "Attrition",
    "MonthlyIncome",
    "DepartmentID",
    "JobRoleID",
]]

print(f"\nDimDepartment: {len(dim_department)} rows")
print(dim_department.to_string(index=False))

print(f"\nDimJobRole: {len(dim_jobrole)} rows")
print(dim_jobrole.to_string(index=False))

print(f"\nFactEmployeeAttrition: {len(fact)} rows")

# ---------------------------------------------------------------------------
# STEP 3 — Create in-memory SQLite database and load the three tables
# ---------------------------------------------------------------------------
conn = sqlite3.connect(":memory:")

dim_department.to_sql("DimDepartment", conn, index=False)
dim_jobrole.to_sql("DimJobRole", conn, index=False)
fact.to_sql("FactEmployeeAttrition", conn, index=False)

print("\nSQLite database created. Tables loaded.")

# ---------------------------------------------------------------------------
# STEP 4 — Run the SQL query (the exact deliverable query)
# ---------------------------------------------------------------------------
QUERY = """
SELECT
    d.Department,
    jr.JobRole,
    COUNT(CASE WHEN f.Attrition = 'Yes' THEN 1 END) AS AttritionCount,
    AVG(f.MonthlyIncome) AS AvgMonthlyIncome
FROM FactEmployeeAttrition f
INNER JOIN DimDepartment d
    ON f.DepartmentID = d.DepartmentID
INNER JOIN DimJobRole jr
    ON f.JobRoleID = jr.JobRoleID
GROUP BY
    d.Department,
    jr.JobRole
ORDER BY
    AttritionCount DESC;
"""

result = pd.read_sql_query(QUERY, conn)

# ---------------------------------------------------------------------------
# STEP 5 — Print the result
# ---------------------------------------------------------------------------
print("\n" + "=" * 80)
print("QUERY RESULT — Attrition by Department x JobRole")
print("=" * 80)
print(result.to_string(index=False))

# ---------------------------------------------------------------------------
# STEP 6 — Sanity checks
# ---------------------------------------------------------------------------
print("\n" + "=" * 80)
print("SANITY CHECKS")
print("=" * 80)
print(f"Total leavers (sum of AttritionCount): {result['AttritionCount'].sum()}")
print(f"Expected: 237")
print(f"Number of Department x JobRole rows: {len(result)}")
print(f"Expected: 9")

conn.close()