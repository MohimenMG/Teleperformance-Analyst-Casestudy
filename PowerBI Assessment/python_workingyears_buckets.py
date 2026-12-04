"""
HR Analytics: Experience Level Classification
Classifies employees into Junior, Mid, Senior based on TotalWorkingYears.
Reads directly from the Excel source file.
"""

import pandas as pd

# Source: Excel workbook
XLSX_PATH = "GBS BI HUB - BI Developer - HR Attrition Case Study.xlsx"
SHEET_NAME = "WA_Fn-UseC_-HR-Employee-Attriti"

df = pd.read_excel(XLSX_PATH, sheet_name=SHEET_NAME)

def classify(years):
    if years < 5:
        return "Junior"
    elif years < 10:
        return "Mid"
    else:
        return "Senior"

df["ExperienceLevel"] = df["TotalWorkingYears"].apply(classify)

summary = (
    df["ExperienceLevel"]
    .value_counts()
    .reindex(["Junior", "Mid", "Senior"])
    .reset_index()
)
summary.columns = ["ExperienceLevel", "EmployeeCount"]

print(summary)