"""Pandas solution for the Teleperformance Excel test (Ex.1-11), checked against the submitted workbook's cached values."""
import pandas as pd, openpyxl, sys
P = "Excel Assessment/1_Reporting Specialist Excel test for BI Developers Complete.xlsx"
raw = pd.read_excel(P, sheet_name="Data", dtype={"Date & Time UTC +0": str})
staff = pd.read_excel(P, sheet_name="Staff", usecols="A:B")
d = raw.dropna(subset=["Date & Time UTC +0"]).copy()
print("rows:", len(d))
s = d["Date & Time UTC +0"].astype(str).str.strip()
# detect day-first vs month-first
first = s.str.split("/").str[0].astype(int); second = s.str.split("/").str[1].astype(int)
print("max first part:", first.max(), "max second part:", second.max())
d["dt"] = pd.to_datetime(s, dayfirst=True, format="mixed")
# Ex1/2/5
d["Date1"] = d.dt.dt.normalize(); d["Time1"] = d.dt.dt.time
d["Interval1"] = d.dt.dt.floor("h").dt.time
d["UTC2"] = d.dt + pd.Timedelta(hours=2)
# Ex3
d["Mgr"] = d["Full Name"].map(staff.drop_duplicates("Full name").set_index("Full name")["Manager"]).fillna("No Manager Assigned")
# Ex4
def omega(e):
    i = e.find("."); return e[i-2:i] + e[i+1:i+3] + "@omega.com"
d["Omega"] = d["Email"].map(omega)
d["Month"] = d.dt.dt.to_period("M")
# ---- compare engineered columns vs submission cached values
cmp = {"Date ": "Date1", "Team Manager": "Mgr", "Omega Contact ID": "Omega"}
for a, b in cmp.items():
    x = d[a]; y = d[b]
    if a == "Date ": x = pd.to_datetime(x)
    print(f"Ex check {a!r}: mismatches = {(x != y).sum()}")
print("UTC+2 mismatches:", (abs((pd.to_datetime(d['Date & Time UTC +2']) - d.UTC2).dt.total_seconds()) > 1).sum())
print("No-manager agents:", d.loc[d.Mgr=='No Manager Assigned','Full Name'].unique())
# Ex6
print("\nEx6 managers:", sorted(staff.Manager.dropna().unique()))
print("Ex6c interactions for Sam Volt:", (d["Full Name"]=="Sam Volt").sum())
# Ex7
p7 = d.groupby(["Month","Line of business","Language"])["AHT (S )"].mean().round(2)
print("\nEx7 (first rows):\n", p7.head(6)); print("Ex7 languages:", d.Language.value_counts().to_dict())
# Ex8
print("\nEx8 Feb AHT<10:", ((d.Month=="2024-02") & (d["AHT (S )"]<10)).sum(), "| AHT<=10:", ((d.Month=="2024-02") & (d["AHT (S )"]<=10)).sum())
# Ex9
ob = d[(d.Month=="2024-02") & (d.Route.str.strip().str.lower()=="outbound")]
print("Ex9 Feb outbound:", len(ob), "avg AHT:", round(ob["AHT (S )"].mean(),2), "| Route values:", d.Route.value_counts().to_dict())
# Ex10
crit_cols = [c for c in d.columns if d[c].astype(str).str.contains("critical", case=False).any()]
print("\nEx10 columns containing CRITICAL:", crit_cols)
for c in crit_cols: print(d[d[c].astype(str).str.contains("critical",case=False)][["Date & Time UTC +0","Full Name","Language","AHT (S )",c]])
# Ex11
print("\nEx11 language values:", d.Language.value_counts().to_dict())
lm = d.Month.max()
mtd = d[d.Month==lm].assign(L=d.Language.str.strip().str.title()).groupby("L")["AHT (S )"].sum()
print("Ex11 MTD", lm, "\n", mtd, "\nTotal", mtd.sum())
print("Ex11 all-time by language:", d.assign(L=d.Language.str.strip().str.title()).groupby("L")["AHT (S )"].sum().to_dict())
