"""
HR Analytics: SQL query test.
Builds FactEmployee, DimDepartment and DimJobRole exactly as the Power BI model does
(tools/build_model.py), loads them into in-memory SQLite, runs sql_query.sql and checks the result.

Run from the "PowerBI Assessment" folder:  python test_sql_query.py
"""
import sqlite3
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
XLSX = HERE / "GBS BI HUB - BI Developer - HR Attrition Case Study.xlsx"
SHEET = "WA_Fn-UseC_-HR-Employee-Attriti"

df = pd.read_excel(XLSX, sheet_name=SHEET)

fact = df.assign(AttritionFlag=df["Attrition"].eq("Yes").astype(int))[
    ["EmployeeNumber", "AttritionFlag", "MonthlyIncome", "Department", "JobRole"]]
dim_department = df[["Department"]].drop_duplicates()
dim_jobrole = df[["JobRole"]].drop_duplicates()

conn = sqlite3.connect(":memory:")
fact.to_sql("FactEmployee", conn, index=False)
dim_department.to_sql("DimDepartment", conn, index=False)
dim_jobrole.to_sql("DimJobRole", conn, index=False)

result = pd.read_sql_query((HERE / "sql_query.sql").read_text(encoding="utf-8"), conn)
conn.close()
print(result.to_string(index=False))

assert len(dim_jobrole) == 9, "DimJobRole must have one row per role"
assert result["AttritionCount"].sum() == 237, "leavers must total 237"
assert len(result) == 11, "11 Department x JobRole combinations exist in the data"
assert result["AttritionCount"].is_monotonic_decreasing, "must be sorted by attrition count desc"
assert result.iloc[0]["JobRole"] == "Laboratory Technician"
print("\nAll checks passed: 11 rows, 237 leavers, sorted descending.")
