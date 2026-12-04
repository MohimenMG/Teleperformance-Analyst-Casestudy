"""Pandas solution for Power BI case study tasks 7 (SQL equivalent) and 8 (experience buckets), plus headline checks."""
import pandas as pd
df = pd.read_excel("PowerBI Assessment/GBS BI HUB - BI Developer - HR Attrition Case Study.xlsx", sheet_name="WA_Fn-UseC_-HR-Employee-Attriti")
print("rows", len(df), "| leavers", (df.Attrition=="Yes").sum(), f"| rate {(df.Attrition=='Yes').mean():.1%}")
# Task 7: SQL equivalent
t7 = (df.assign(L=df.Attrition.eq("Yes")).groupby(["Department","JobRole"])
        .agg(AttritionCount=("L","sum"), AvgMonthlyIncome=("MonthlyIncome","mean"))
        .round(2).sort_values("AttritionCount", ascending=False).reset_index())
print("\nTask 7\n", t7.to_string(), "\nrows", len(t7), "total", t7.AttritionCount.sum())
# Task 8
lvl = pd.cut(df.TotalWorkingYears, [-1,4,9,float("inf")], labels=["Junior","Mid","Senior"])
t8 = lvl.value_counts().reindex(["Junior","Mid","Senior"]).rename_axis("ExperienceLevel").reset_index(name="EmployeeCount")
print("\nTask 8\n", t8.to_string(index=False))
# README headline claims
for col, val in [("OverTime","Yes"),("StockOptionLevel",0),("JobLevel",1)]:
    g = df[df[col]==val]; print(f"{col}={val}: n={len(g)} leavers={(g.Attrition=='Yes').sum()} rate={(g.Attrition=='Yes').mean():.1%}")
for col in ["OverTime","StockOptionLevel","JobLevel"]:
    g=df[(df[col]==("Yes" if col=="OverTime" else (0 if col=="StockOptionLevel" else 1)))&(df.Attrition=="Yes")]
    print(col,"leavers annual income $",round(g.MonthlyIncome.sum()*12/1e6,2),"M")
