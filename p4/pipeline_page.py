"""Bonus: a browser page that shows what the last pipeline run did.

    python p4/pipeline.py         first, to create the report
    python p4/pipeline_page.py    then open http://127.0.0.1:5001/pipeline

The page only reads data/processed/pipeline_report.json, so it never changes data.
"""

import json
from html import escape

from flask import Flask

REPORT = "data/processed/pipeline_report.json"
app = Flask(__name__)

STYLE = """
body { font-family: Arial, sans-serif; margin: 40px; color: #1d2433; }
h1 { margin-bottom: 4px; } .muted { color: #6b7280; margin-top: 0; }
table { border-collapse: collapse; margin: 12px 0 28px; }
th, td { padding: 6px 14px; border-bottom: 1px solid #e5e7eb; text-align: left; }
td:first-child { white-space: nowrap; }
td.num { text-align: right; font-variant-numeric: tabular-nums; }
.bar { background: #3b82f6; height: 10px; border-radius: 3px; }
.ok { color: #15803d; } .warn { color: #b45309; }
"""


def load_report():
    try:
        with open(REPORT, encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return None


def steps_table(steps):
    rows = ""
    for step in steps:
        note = escape(step.get("note", ""))
        css = "warn" if note.startswith("skipped") else ""
        rows += (f"<tr><td>{escape(step['step'])}</td>"
                 f"<td class='num'>{step['rows_in']:,}</td><td class='num'>{step['rows_out']:,}</td>"
                 f"<td class='num'>{step['rows_in'] - step['rows_out']:,}</td>"
                 f"<td class='num'>{step['columns']}</td><td class='num'>{step['seconds']}s</td>"
                 f"<td class='{css}'>{note}</td></tr>")
    return ("<table><tr><th>Step</th><th>Rows in</th><th>Rows out</th><th>Removed</th>"
            "<th>Columns</th><th>Time</th><th></th></tr>" + rows + "</table>")


def coverage_table(coverage):
    rows = ""
    for row in coverage:
        share = row["matched"] / row["rows"] * 100 if row["rows"] else 0
        rows += (f"<tr><td>{escape(row['table'])}</td><td class='num'>{row['matched']:,}</td>"
                 f"<td class='num'>{row['rows']:,}</td><td class='num'>{row['not_in_base']:,}</td>"
                 f"<td style='width:200px'><div class='bar' style='width:{share:.0f}%'></div></td>"
                 f"<td class='num'>{share:.1f}%</td></tr>")
    return ("<table><tr><th>Table</th><th>Matched</th><th>Rows</th><th>Not in school_info</th>"
            "<th colspan='2'>Coverage</th></tr>" + rows + "</table>")


@app.get("/pipeline")
def pipeline():
    report = load_report()
    if report is None:
        return "No report yet. Run: python p4/pipeline.py", 404
    result = report["result"]
    checks = "".join(f"<li class='ok'>✓ {escape(c)}</li>" for c in report["checks"])
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>Pipeline</title>
<style>{STYLE}</style></head><body>
<h1>Pipeline</h1>
<p class="muted">Last run: {escape(report['started'])} ·
{result['schools']:,} schools · {result['columns']} columns ·
KS4 results: {result['with_ks4_results']:,} · KS4 without results: {result['ks4_without_results']:,}</p>
<h2>Steps</h2>{steps_table(report['steps'])}
<h2>Merge coverage</h2>{coverage_table(report['coverage'])}
<h2>Checks</h2><ul>{checks}</ul>
</body></html>"""


@app.get("/pipeline.json")
def pipeline_json():
    report = load_report()
    if report is None:
        return {"error": "no report yet"}, 404
    return report


if __name__ == "__main__":
    app.run(port=5001)        # 5000 is used by the StudyCompass app.py
