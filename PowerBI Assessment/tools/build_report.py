"""
Rebuilds the report pages (PBIR) of the HR attrition PBIP on top of the clean model.

Run:  python "PowerBI Assessment/tools/build_report.py"
Pages: Executive Overview, Driver Explorer, Overtime & Stock Options, Outliers & Trends, Recommendations.
Every page shares the same header, synced slicer bar and grid (1920 x 1080, 24 px margins).
"""
from pathlib import Path
import hashlib
import json
import shutil

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "EmplyeeAttrtion_TPAssessment.Report"
DEF = REPORT / "definition"
VC_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.12.0/schema.json"
PAGE_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json"

NAVY, ACCENT, RED, GREY, LIGHT = "#1B2A41", "#2F6FED", "#D64550", "#6B7280", "#F4F6FA"
W, H, M, GAP = 1920, 1080, 24, 16


def uid(*parts) -> str:
    return hashlib.md5("|".join(map(str, parts)).encode()).hexdigest()[:20]


def lit(v):
    if isinstance(v, bool):
        s = "true" if v else "false"
    elif isinstance(v, (int, float)):
        s = f"{v}D"
    else:
        s = "'" + str(v).replace("'", "''") + "'"
    return {"expr": {"Literal": {"Value": s}}}


def color(hex_):
    return {"solid": {"color": lit(hex_)}}


def measure(name):
    return {"Measure": {"Expression": {"SourceRef": {"Entity": "_Measures"}}, "Property": name}}


def col(table, name):
    return {"Column": {"Expression": {"SourceRef": {"Entity": table}}, "Property": name}}


def proj(field, label=None, active=None):
    f = next(iter(field.values()))
    ent = f["Expression"]["SourceRef"]["Entity"]
    p = {"field": field, "queryRef": f"{ent}.{f['Property']}", "nativeQueryRef": label or f["Property"]}
    if label:
        p["displayName"] = label
    if active:
        p["active"] = True
    return p


def title_objs(text, sub=None):
    o = {"title": [{"properties": {"show": lit(True), "text": lit(text), "fontSize": lit(14), "bold": lit(True),
                                    "fontColor": color(NAVY)}}],
         "background": [{"properties": {"show": lit(True), "color": color("#FFFFFF"), "transparency": lit(0)}}],
         "border": [{"properties": {"show": lit(True), "color": color("#E3E7EE"), "radius": lit(8)}}],
         "dropShadow": [{"properties": {"show": lit(False)}}],
         "padding": [{"properties": {"top": lit(8), "bottom": lit(8), "left": lit(12), "right": lit(12)}}]}
    if sub:
        o["subTitle"] = [{"properties": {"show": lit(True), "text": lit(sub), "fontColor": color(GREY), "fontSize": lit(10)}}]
    else:
        o["subTitle"] = [{"properties": {"show": lit(False)}}]
    return o


def yes_no_colors(field):
    def sel(v):
        return {"data": [{"scopeId": {"Comparison": {"ComparisonKind": 0, "Left": field, "Right": {"Literal": {"Value": f"'{v}'"}}}}}]}
    return [{"properties": {"fill": color(RED)}, "selector": sel("Yes")},
            {"properties": {"fill": color(ACCENT)}, "selector": sel("No")}]


class Page:
    def __init__(self, name, display):
        self.name, self.display, self.visuals, self.z = name, display, [], 0

    def add(self, x, y, w, h, visual, vco=None, filters=None):
        self.z += 1000
        vid = uid(self.name, len(self.visuals), visual["visualType"])
        v = {"$schema": VC_SCHEMA, "name": vid,
             "position": {"x": x, "y": y, "z": self.z, "width": w, "height": h, "tabOrder": self.z},
             "visual": visual}
        if vco:
            v["visual"]["visualContainerObjects"] = vco
        if filters:
            v["filterConfig"] = {"filters": filters}
        self.visuals.append(v)

    # ---------- building blocks ----------
    def text(self, x, y, w, h, paragraphs, bg=None):
        vis = {"visualType": "textbox", "objects": {"general": [{"properties": {"paragraphs": paragraphs}}]}}
        vco = {"background": [{"properties": {"show": lit(bool(bg)), **({"color": color(bg), "transparency": lit(0)} if bg else {})}}],
               "border": [{"properties": {"show": lit(False)}}]}
        if bg:
            vco["border"] = [{"properties": {"show": lit(True), "color": color(bg), "radius": lit(8)}}]
        self.add(x, y, w, h, vis, vco)

    def header(self, title, subtitle):
        self.text(0, 0, W, 96, [
            {"textRuns": [{"value": title, "textStyle": {"fontSize": "26pt", "fontWeight": "bold", "color": "#FFFFFF"}}]},
            {"textRuns": [{"value": subtitle, "textStyle": {"fontSize": "15pt", "color": "#E6ECF5"}}]},
        ], bg=NAVY)

    def slicer(self, x, y, w, h, field, label, sync=True, mode="Dropdown", single=False, vtitle=None, default=None):
        vis = {"visualType": "slicer",
               "query": {"queryState": {"Values": {"projections": [proj(field, label, active=True)]}}},
               "objects": {"data": [{"properties": {"mode": lit(mode)}}],
                           "selection": [{"properties": {"singleSelect": lit(single), "selectAllCheckboxEnabled": lit(not single)}}],
                           "header": [{"properties": {"show": lit(True), "fontColor": color(NAVY), "textSize": lit(11), "bold": lit(True)}}],
                           "items": [{"properties": {"textSize": lit(11)}}]}}
        if default is not None:
            f = field["Column"]
            vis["objects"]["general"] = [{"properties": {"filter": {"filter": {
                "Version": 2, "From": [{"Name": "s", "Entity": f["Expression"]["SourceRef"]["Entity"], "Type": 0}],
                "Where": [{"Condition": {"In": {
                    "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "s"}}, "Property": f["Property"]}}],
                    "Values": [[{"Literal": {"Value": "'" + default + "'"}}]]}}}]}}}}]
        if sync:
            vis["syncGroup"] = {"groupName": label, "fieldChanges": True, "filterChanges": True}
        vco = {"background": [{"properties": {"show": lit(True), "color": color("#FFFFFF"), "transparency": lit(0)}}],
               "border": [{"properties": {"show": lit(True), "color": color("#E3E7EE"), "radius": lit(8)}}],
               "title": [{"properties": {"show": lit(bool(vtitle)), **({"text": lit(vtitle)} if vtitle else {})}}]}
        self.add(x, y, w, h, vis, vco)

    def slicer_bar(self, y=112):
        fields = [(col("DimDepartment", "Department"), "Department"), (col("DimJobRole", "JobRole"), "Job Role"),
                  (col("DimJobLevel", "Job Level"), "Job Level"), (col("DimEmployeeProfile", "Gender"), "Gender"),
                  (col("DimEmployeeProfile", "MaritalStatus"), "Marital Status"), (col("FactEmployee", "Age Group"), "Age Group")]
        n = len(fields)
        w = (W - 2 * M - (n - 1) * GAP) / n
        for i, (f, label) in enumerate(fields):
            self.slicer(M + i * (w + GAP), y, w, 72, f, label)

    def cards(self, x, y, w, h, items, accent=NAVY):
        vis = {"visualType": "cardVisual",
               "query": {"queryState": {"Data": {"projections": [proj(measure(m), label) for m, label in items]}},
                         "sortDefinition": {"sort": [{"field": measure(items[0][0]), "direction": "Descending"}], "isDefaultSort": True}},
               "objects": {"value": [{"properties": {"horizontalAlignment": lit("center"), "fontColor": color(accent), "fontSize": lit(28),
                                                     "labelDisplayUnits": lit(1)},
                                      "selector": {"id": "default"}}] + [
                                     {"properties": {"labelDisplayUnits": lit(1000000), "labelPrecision": lit(2)},
                                      "selector": {"metadata": f"_Measures.{m}"}} for m, _ in items if "Exposure" in m],
                           "label": [{"properties": {"horizontalAlignment": lit("center"), "fontColor": color(GREY)},
                                      "selector": {"id": "default"}}],
                           "layout": [{"properties": {"alignment": lit("middle")}}]}}
        vco = {"title": [{"properties": {"show": lit(False)}}],
               "background": [{"properties": {"show": lit(True), "color": color("#FFFFFF"), "transparency": lit(0)}}],
               "border": [{"properties": {"show": lit(True), "color": color("#E3E7EE"), "radius": lit(8)}}]}
        self.add(x, y, w, h, vis, vco)

    def chart(self, x, y, w, h, vtype, category, values, title, sub=None, series=None, sort_by=None, baseline=False,
              color_=ACCENT, labels=True, sort_dir="Descending"):
        qs = {"Category": fp_role(category) if is_fp(category) else {"projections": [proj(category, active=True)]},
              "Y": {"projections": [proj(measure(m), label) for m, label in values]}}
        if series:
            qs["Series"] = {"projections": [proj(series)]}
        q = {"queryState": qs}
        if sort_by:
            q["sortDefinition"] = {"sort": [{"field": sort_by, "direction": sort_dir}], "isDefaultSort": True}
        objs = {"labels": [{"properties": {"show": lit(labels), "fontSize": lit(10)}}],
                "valueAxis": [{"properties": {"show": lit(False), "gridlineShow": lit(False)}}],
                "categoryAxis": [{"properties": {"showAxisTitle": lit(False), "fontSize": lit(11)}}],
                "legend": [{"properties": {"show": lit(bool(series) or len(values) > 1), "position": lit("Top")}}]}
        if not series and len(values) == 1:
            objs["dataPoint"] = [{"properties": {"fill": color(color_)}}]
        if not series and values == RATE:   # severity colour driven by a measure
            objs["dataPoint"] = [{"properties": {"fill": {"solid": {"color": {"expr": measure("Attrition Rate Colour")}}}},
                                  "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}]}}]
        if series and series["Column"]["Property"] in ("OverTime", "Attrition"):
            objs["dataPoint"] = yes_no_colors(series)
        if baseline:
            objs["y1AxisReferenceLine"] = [{"properties": {
                "show": lit(True), "displayName": lit("Company rate"), "value": {"expr": measure("Company Attrition Rate")},
                "lineColor": color(RED), "style": lit("dashed"), "width": lit(2), "dataLabelShow": lit(True),
                "dataLabelColor": color(RED), "dataLabelText": lit("ValueAndName"), "dataLabelHorizontalPosition": lit("right")},
                "selector": {"id": "1"}}]
        self.add(x, y, w, h, {"visualType": vtype, "query": q, "objects": objs, "drillFilterOtherVisuals": True},
                 title_objs(title, sub))

    def table(self, x, y, w, h, fields, title, sub=None, sort_by=None):
        projs, fps = [], []
        for i, (f, label) in enumerate(fields):
            if is_fp(f):
                fps.append({"parameterExpr": f, "index": len(projs), "length": 1})
                projs.append(proj(FP_DEFAULT))
            else:
                projs.append(proj(f, label))
        values = {"projections": projs}
        if fps:
            values["fieldParameters"] = fps
        q = {"queryState": {"Values": values}}
        if sort_by:
            q["sortDefinition"] = {"sort": [{"field": sort_by, "direction": "Descending"}], "isDefaultSort": True}
        objs = {"columnHeaders": [{"properties": {"fontColor": color(NAVY), "bold": lit(True)}}]}
        self.add(x, y, w, h, {"visualType": "tableEx", "query": q, "objects": objs, "drillFilterOtherVisuals": True},
                 title_objs(title, sub))

    def write(self):
        pdir = DEF / "pages" / self.name
        (pdir / "visuals").mkdir(parents=True, exist_ok=True)
        page = {"$schema": PAGE_SCHEMA, "name": self.name, "displayName": self.display, "displayOption": "FitToPage",
                "height": H, "width": W,
                "objects": {"background": [{"properties": {"color": color(LIGHT), "transparency": lit(0)}}],
                            "outspace": [{"properties": {"color": color(LIGHT)}}]}}
        (pdir / "page.json").write_text(json.dumps(page, indent=2), encoding="utf-8")
        for v in self.visuals:
            vdir = pdir / "visuals" / v["name"]
            vdir.mkdir(parents=True, exist_ok=True)
            (vdir / "visual.json").write_text(json.dumps(v, indent=2), encoding="utf-8")


RATE = [("Attrition Rate", "Attrition rate")]
FP_DEFAULT = col("DimEmployeeProfile", "OverTime")   # field shown until the driver slicer changes it


def is_fp(field):
    return "Column" in field and field["Column"]["Expression"]["SourceRef"]["Entity"] == "Attrition Driver"


def fp_role(field):
    return {"projections": [proj(FP_DEFAULT, active=True)],
            "fieldParameters": [{"parameterExpr": field, "index": 0, "length": 1}]}
TOP = 200          # content starts below header (96) + slicer bar (112..184)
COL3 = (W - 2 * M - 2 * GAP) / 3
COL2 = (W - 2 * M - GAP) / 2


def overview():
    p = Page("p1overview00000000001", "Executive Overview")
    p.header("HR Attrition – Executive Overview", "16.1% of employees left (237 of 1,470). Sales Reps leave fastest (39.8%); Lab Technicians lose the most people (62).  Bars: red = 25%+ above company rate · amber = above · green = below")
    p.slicer_bar()
    p.cards(M, TOP, W - 2 * M, 130, [("Headcount", "Headcount"), ("Leavers", "Leavers"), ("Attrition Rate", "Attrition rate"),
                                       ("Avg Monthly Income", "Avg monthly income"), ("Overtime Retention Exposure", "Overtime exposure / yr"),
                                       ("No Stock Option Retention Exposure", "No-stock-option exposure / yr")])
    y1, h1 = TOP + 130 + GAP, 400
    p.chart(M, y1, COL3, h1, "clusteredBarChart", col("DimDepartment", "Department"), RATE,
            "Attrition rate by department", "Dashed line = company rate", sort_by=measure("Attrition Rate"), baseline=True)
    p.chart(M + COL3 + GAP, y1, COL3, h1, "clusteredBarChart", col("DimJobRole", "JobRole"), RATE,
            "Attrition rate by job role", "Sales Representatives leave at ~2.5x the company rate", sort_by=measure("Attrition Rate"), baseline=True)
    p.chart(M + 2 * (COL3 + GAP), y1, COL3, h1, "clusteredBarChart", col("DimJobRole", "JobRole"), [("Leavers", "Leavers")],
            "Leavers by job role (volume)", "Lab Technicians and Sales Executives lose the most people", sort_by=measure("Leavers"), color_=NAVY)
    y2 = y1 + h1 + GAP
    h2 = H - y2 - M
    for i, (fld, t, s) in enumerate([("Age Group", "Attrition rate by age group", "Under-30s are the highest-risk cohort"),
                                      ("Tenure Band", "Attrition rate by tenure", "Attrition peaks in the first two years (29.8%)"),
                                      ("Income Band", "Attrition rate by monthly income", "Risk falls sharply above $5K / month")]):
        p.chart(M + i * (COL3 + GAP), y2, COL3, h2, "clusteredColumnChart", col("FactEmployee", fld), RATE, t, s, baseline=True)
    return p


def explorer():
    p = Page("p2explorer00000000002", "Driver Explorer")
    p.header("Driver Explorer", "Overtime is the strongest single driver (30.5% vs 10.4%). Pick any of 19 drivers on the left to compare it with the 16.1% company rate and see its cost.")
    p.slicer_bar()
    lw = 300
    p.slicer(M, TOP, lw, 600, col("Attrition Driver", "Attrition Driver"), "Attrition driver", sync=False, mode="Basic",
             single=True, vtitle="Choose a driver", default="Overtime")
    p.slicer(M, TOP + 600 + GAP, lw, H - TOP - 600 - GAP - M, col("Replacement Cost Multiplier", "Replacement Cost Multiplier"),
             "Replacement cost (x salary)", sync=True, mode="Dropdown", single=True, vtitle="Replacement cost multiplier (default 1.3x)")
    x = M + lw + GAP
    w = W - x - M
    p.chart(x, TOP, w, 520, "clusteredColumnChart", col("Attrition Driver", "Attrition Driver"), RATE,
            "Attrition rate by selected driver", "Bars above the dashed line are groups that leave faster than the company",
            sort_by=measure("Attrition Rate"), baseline=True)
    drv = col("Attrition Driver", "Attrition Driver")
    p.table(x, TOP + 520 + GAP, w, H - TOP - 520 - GAP - M,
            [(drv, "Group"), (measure("Headcount"), "Headcount"), (measure("Leavers"), "Leavers"),
             (measure("Attrition Rate"), "Attrition rate"), (measure("Attrition Risk Index"), "Risk index"),
             (measure("Avoidable Leavers"), "Avoidable leavers"), (measure("Income Gap (Leavers vs Stayers)"), "Pay gap (leavers vs stayers)"),
             (measure("Retention Exposure"), "Retention exposure / yr")],
            "Impact by group", "Avoidable leavers = leavers above the company-rate expectation · exposure = avoidable x annual pay x multiplier",
            sort_by=measure("Retention Exposure"))
    return p


def focus():
    p = Page("p3focus0000000000003", "Overtime & Stock Options")
    p.header("Focus Drivers: Overtime & Stock Options", "Overtime staff leave 2.9x as often; with no stock options as well, attrition reaches 45%. The groups overlap, so do not add the two exposures.")
    p.slicer_bar()
    p.cards(M, TOP, COL2, 130, [("Overtime Attrition Rate", "Overtime rate"), ("Non-Overtime Attrition Rate", "No-overtime rate"),
                                 ("Overtime Multiplier", "Risk multiplier"), ("Overtime Avoidable Leavers", "Avoidable leavers"),
                                 ("Overtime Retention Exposure", "Exposure / yr")], accent=RED)
    p.cards(M + COL2 + GAP, TOP, COL2, 130, [("No Stock Option Attrition Rate", "No-stock-option rate"), ("Company Attrition Rate", "Company rate"),
                                              ("No Stock Option Avoidable Leavers", "Avoidable leavers"),
                                              ("No Stock Option Retention Exposure", "Exposure / yr")], accent=ACCENT)
    y1, h1 = TOP + 130 + GAP, 340
    p.chart(M, y1, COL2, h1, "clusteredColumnChart", col("DimStockOption", "Stock Option"), RATE,
            "Attrition rate by stock option level, split by overtime", "Overtime + no stock options is the riskiest combination",
            series=col("DimEmployeeProfile", "OverTime"), baseline=True)
    p.chart(M + COL2 + GAP, y1, COL2, h1, "clusteredColumnChart", col("DimJobLevel", "Job Level"), RATE,
            "Attrition rate by job level, split by overtime", "Entry-level overtime staff leave fastest",
            series=col("DimEmployeeProfile", "OverTime"), baseline=True)
    y2 = y1 + h1 + GAP
    h2 = H - y2 - M
    p.chart(M, y2, COL2, h2, "clusteredBarChart", col("DimEmployeeProfile", "OverTime"),
            [("Avg Monthly Income (Leavers)", "Leavers"), ("Avg Monthly Income (Stayers)", "Stayers")],
            "Avg monthly income: leavers vs stayers", "Leavers earn ~$2.7K less per month in the overtime group")
    p.chart(M + COL2 + GAP, y2, COL2, h2, "clusteredBarChart", col("DimStockOption", "Stock Option"),
            [("Avg Monthly Income (Leavers)", "Leavers"), ("Avg Monthly Income (Stayers)", "Stayers")],
            "Avg monthly income by stock option level", "A real pay gap exists in every stock option tier")
    return p


def outliers():
    p = Page("p4outliers0000000004", "Outliers & Trends")
    p.header("Outliers & Trends", "Leavers (red) cluster at low income and short tenure: under-$5K earners leave at 21.8%, staff in their first two years at 29.8%.")
    p.slicer_bar()
    sw = W * 0.55
    vis = {"visualType": "scatterChart",
           "query": {"queryState": {
               "Category": {"projections": [proj(col("FactEmployee", "EmployeeNumber"), "Employee", active=True)]},
               "Series": {"projections": [proj(col("FactEmployee", "Attrition"), "Left company")]},
               "X": {"projections": [proj(measure("Avg Years at Company"), "Years at company")]},
               "Y": {"projections": [proj(measure("Avg Monthly Income"), "Monthly income")]}}},
           "objects": {"legend": [{"properties": {"show": lit(True), "position": lit("Top")}}],
                       "categoryAxis": [{"properties": {"showAxisTitle": lit(True)}}],
                       "valueAxis": [{"properties": {"showAxisTitle": lit(True)}}],
                       "bubbles": [{"properties": {"bubbleSize": lit(-8)}}],
                       "dataPoint": yes_no_colors(col("FactEmployee", "Attrition"))},
           "drillFilterOtherVisuals": True}
    p.add(M, TOP, sw - M, H - TOP - M, vis, title_objs("Monthly income vs years at company", "Leavers concentrate below $5K and under 3 years"))
    x = sw + GAP
    w = W - x - M
    h = (H - TOP - M - 2 * GAP) / 3
    for i, (tbl, fld, t, s) in enumerate([
            ("FactEmployee", "Promotion Gap", "Attrition rate by years since promotion", "Stagnation is not the main driver"),
            ("DimRatings", "Job Satisfaction", "Attrition rate by job satisfaction", "Low satisfaction ~1.4x company rate"),
            ("FactEmployee", "Distance Band", "Attrition rate by commute distance", "Long commutes add risk")]):
        p.chart(x, TOP + i * (h + GAP), w, h, "clusteredColumnChart", col(tbl, fld), RATE, t, s, baseline=True)
    return p


def recommendations():
    p = Page("p5recommend000000005", "Recommendations")
    p.header("Recommendations", "Three actions in priority order, each tied to the numbers on the previous pages.")

    def para(text, size="15pt", bold=False, color_="#1F2937"):
        style = {"fontSize": size, "color": color_}
        if bold:
            style["fontWeight"] = "bold"
        return {"textRuns": [{"value": text, "textStyle": style}]}

    p.cards(M, 112, W - 2 * M, 130, [("Company Attrition Rate", "Company attrition rate"), ("Overtime Multiplier", "Overtime risk multiplier"),
                                       ("Overtime Retention Exposure", "Overtime exposure / yr"),
                                       ("No Stock Option Retention Exposure", "No-stock-option exposure / yr"),
                                       ("Employees with Overtime or No Stock Options", "Employees in either group")])
    y = 112 + 130 + GAP
    blocks = [
        ("1  Cap and rebalance overtime", [
            "Overtime staff leave at 30.5% vs 10.4% without overtime (2.9x). That is ~60 avoidable leavers and ~$4.4M a year at 1.3x salary.",
            "Action: overtime caps per team, rotation for Lab Technicians and Sales Executives, and a monthly overtime-hours watch-list."]),
        ("2  Extend stock options to entry levels", [
            "Employees with no stock options leave at 24.4% (~52 avoidable leavers, ~$3.8M a year). Most are Job Level 1.",
            "Action: pilot a small retention grant for Level 1-2 staff in high-attrition roles and measure 12-month retention."]),
        ("3  Protect the first two years", [
            "Under-30s, sub-$5K earners and staff in their first two years are the flight-risk profile on the Outliers page.",
            "Action: structured onboarding, a 6-month pay review for entry roles, and stay-interviews at months 6 and 18."]),
        ("How to read the numbers", [
            "Exposure = (leavers − leavers expected at the company rate) × average leaver annual pay × replacement multiplier (adjustable on the Driver Explorer page).",
            "The overtime and stock option groups overlap, so their exposures are alternatives to prioritise, not amounts to add."]),
    ]
    bw = COL2
    bh = (H - y - M - GAP) / 2
    for i, (head, lines) in enumerate(blocks):
        x = M + (i % 2) * (bw + GAP)
        yy = y + (i // 2) * (bh + GAP)
        paras = [para(head, "28pt", True, NAVY), para("")] + sum([[para("• " + ln, "22pt"), para("")] for ln in lines], [])
        p.text(x, yy, bw, bh, paras, bg="#FFFFFF")
    return p


def main():
    pages_dir = DEF / "pages"
    shutil.rmtree(pages_dir, ignore_errors=True)
    pages_dir.mkdir(parents=True)
    pages = [overview(), explorer(), focus(), outliers(), recommendations()]
    for pg in pages:
        pg.write()
    meta = {"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.1.0/schema.json",
            "pageOrder": [pg.name for pg in pages], "activePageName": pages[0].name}
    (pages_dir / "pages.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print("report written:", len(pages), "pages,", sum(len(pg.visuals) for pg in pages), "visuals")


if __name__ == "__main__":
    main()
