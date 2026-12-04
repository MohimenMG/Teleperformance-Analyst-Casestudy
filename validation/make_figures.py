"""Builds the README charts and tables from the source workbooks (no Power BI needed).
Run from the repo root:  python validation/make_figures.py
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
HR = ROOT / "powerbi-hr-attrition"
XL = ROOT / "excel-contact-centre-reporting"
RED, AMBER, GREEN, BLUE, NAVY, GREY = "#D64550", "#E8A33D", "#2E9E6A", "#3B6FE0", "#1F2A44", "#8A8F98"
plt.rcParams.update({"font.family": "Segoe UI", "font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.titleweight": "bold", "axes.titlesize": 12,
                     "axes.titlelocation": "left", "figure.dpi": 150})


def save(fig, path):
    fig.tight_layout(); fig.savefig(path, bbox_inches="tight", facecolor="white"); plt.close(fig); print("wrote", path.relative_to(ROOT))


def sev(rate, base):
    return RED if rate >= base * 1.25 else AMBER if rate > base else GREEN


# ---------------- HR attrition ----------------
df = pd.read_excel(HR / "HR_Attrition_Data.xlsx", sheet_name="HR_Data")
df["Left"] = df["Attrition"].eq("Yes")
base = df["Left"].mean()

# 1. Attrition rate by job role, severity coloured
r = df.groupby("JobRole")["Left"].agg(["mean", "sum", "size"]).sort_values("mean")
fig, ax = plt.subplots(figsize=(8, 4.2))
ax.barh(r.index, r["mean"] * 100, color=[sev(v, base) for v in r["mean"]])
ax.axvline(base * 100, color=GREY, ls="--", lw=1)
ax.text(base * 100 + 0.5, len(ax.patches) - 0.45, f"Company {base:.1%}", color=GREY, fontsize=9)
for i, (v, n) in enumerate(zip(r["mean"], r["sum"])):
    ax.text(v * 100 + 0.5, i, f"{v:.1%}  ({n} left)", va="center", fontsize=9)
ax.set_xlim(0, 50); ax.set_xlabel("Attrition rate (%)")
ax.set_title("Attrition rate by job role")
save(fig, HR / "images" / "attrition_by_role.png")

# 2. Overtime x stock option level
s = df.pivot_table(index="StockOptionLevel", columns="OverTime", values="Left", aggfunc="mean") * 100
fig, ax = plt.subplots(figsize=(8, 3.8))
x = range(len(s)); w = 0.38
b1 = ax.bar([i - w / 2 for i in x], s["No"], w, color=BLUE, label="No overtime")
b2 = ax.bar([i + w / 2 for i in x], s["Yes"], w, color=RED, label="Overtime")
ax.bar_label(b1, fmt="%.1f%%", fontsize=9); ax.bar_label(b2, fmt="%.1f%%", fontsize=9)
ax.axhline(base * 100, color=GREY, ls="--", lw=1)
ax.set_xticks(list(x), ["0 - None", "1 - Low", "2 - Medium", "3 - High"]); ax.set_xlabel("Stock option level")
ax.set_ylabel("Attrition rate (%)"); ax.legend(frameon=False)
ax.set_title("Overtime with no stock options: 45% attrition")
save(fig, HR / "images" / "overtime_by_stock_option.png")

# 3. Simpson's paradox: income gap overall vs within role
g = df.groupby(["JobRole", "Attrition"])["MonthlyIncome"].mean().unstack()
gap = (g["Yes"] - g["No"]).sort_values()
overall = df.loc[df.Left, "MonthlyIncome"].mean() - df.loc[~df.Left, "MonthlyIncome"].mean()
lab = ["All employees"] + list(gap.index); val = [overall] + list(gap.values)
fig, ax = plt.subplots(figsize=(8, 4.2))
ax.barh(lab[::-1], val[::-1], color=[NAVY if l == "All employees" else (RED if v < 0 else GREEN) for l, v in zip(lab[::-1], val[::-1])])
ax.axvline(0, color="black", lw=0.8)
for i, v in enumerate(val[::-1]):
    ax.text(v + (60 if v >= 0 else -60), i, (f"-${-v:,.0f}" if v < 0 else f"+${v:,.0f}"), va="center", ha="left" if v >= 0 else "right", fontsize=9)
ax.set_xlabel("Leaver avg monthly income minus stayer avg ($)"); ax.set_xlim(-3000, 4400)
ax.set_title("Pay gap: company-wide vs within each role")
save(fig, HR / "images" / "pay_gap_simpsons_paradox.png")

# root summary chart: top risk segments
seg = {
    "Sales Representative": df.JobRole.eq("Sales Representative"),
    "Overtime + no stock options": df.OverTime.eq("Yes") & df.StockOptionLevel.eq(0),
    "Overtime": df.OverTime.eq("Yes"),
    "First 2 years at company": df.YearsAtCompany.le(2),
    "Under 30": df.Age.lt(30),
    "No stock options": df.StockOptionLevel.eq(0),
    "Income under $5K / month": df.MonthlyIncome.lt(5000),
    "No overtime": df.OverTime.eq("No"),
}
t = pd.Series({k: df.loc[m, "Left"].mean() for k, m in seg.items()}).sort_values()
fig, ax = plt.subplots(figsize=(8, 3.8))
ax.barh(t.index, t * 100, color=[sev(v, base) for v in t])
ax.axvline(base * 100, color=GREY, ls="--", lw=1); ax.text(base * 100 + 0.5, len(ax.patches) - 0.45, f"Company {base:.1%}", color=GREY, fontsize=9)
for i, v in enumerate(t):
    ax.text(v * 100 + 0.5, i, f"{v:.1%}", va="center", fontsize=9)
ax.set_xlim(0, 50); ax.set_xlabel("Attrition rate (%)"); ax.set_title("Who leaves: attrition rate by segment")
save(fig, ROOT / "docs" / "attrition_segments.png")

# ---------------- Contact centre ----------------
raw = pd.read_excel(XL / "Contact_Centre_Reporting.xlsx", sheet_name="Data", dtype={"Date & Time UTC +0": str})
d = raw.dropna(subset=["Date & Time UTC +0"]).copy()
d["dt"] = pd.to_datetime(d["Date & Time UTC +0"].str.strip(), dayfirst=True, format="mixed")
d["Month"] = d.dt.dt.strftime("%b %Y")
order = d.sort_values("dt")["Month"].unique()

a = d.groupby(["Month", "Line of business"])["AHT (S )"].mean().unstack().reindex(order)
fig, ax = plt.subplots(figsize=(8, 3.6))
a.plot(kind="bar", ax=ax, color=[NAVY, BLUE, "#7FA7F0", GREY, "#5BB6A6"][: a.shape[1]], width=0.75, rot=0)
for c in ax.containers: ax.bar_label(c, fmt="%.0f", fontsize=8)
ax.set_ylabel("Average AHT (s)"); ax.set_xlabel(""); ax.legend(frameon=False, ncol=5, loc="lower center", bbox_to_anchor=(0.5, -0.25))
ax.set_ylim(0, a.max().max() * 1.15); ax.set_title("Average handle time by month and line of business (March = 1 day only)")
save(fig, XL / "images" / "aht_by_month_lob.png")

vol = d.groupby(["Month", "Route"]).size().unstack().reindex(order)
lang = d.assign(L=d.Language.str.strip().str.title()).groupby(["Month", "L"])["AHT (S )"].sum().unstack().reindex(order)
mtd = lang.iloc[-1]
fig, ax = plt.subplots(figsize=(8, 3.4))
ax.bar(["Reported (all-time SUMIF)", "Corrected (March MTD)"], [lang.sum().sum(), mtd.sum()], color=[RED, GREEN])
for i, v in enumerate([lang.sum().sum(), mtd.sum()]): ax.text(i, v, f"{v:,.0f} s", ha="center", va="bottom")
ax.set_yscale("log"); ax.set_ylabel("Total talk time (s, log scale)")
ax.set_title("Month-to-date talk time: before and after the formula fix")
save(fig, XL / "images" / "mtd_fix.png")

print("\nAHT table\n", d.pivot_table(index=["Month"], columns="Language", values="AHT (S )", aggfunc="mean").reindex(order).round(1).to_markdown())
print("\nvolume\n", vol.to_markdown()); print("\nMTD\n", mtd.to_markdown())
print("\nrole table\n", r.assign(rate=(r["mean"]*100).round(1)).sort_values("mean", ascending=False)[["size","sum","rate"]].to_markdown())
print("\ngap\n", gap.round(0).to_markdown(), overall)
