"""Bonus: a browser page for the pipeline.

    python p4/pipeline_page.py    then open http://127.0.0.1:5001/pipeline

/pipeline                 steps, merge coverage and checks of the last run
POST /pipeline/run        "Run again" button: runs pipeline.py, then shows the new report
/pipeline/table/<name>    one SQLite table: its size and first rows (click a step)
/pipeline/school?urn=...  one school: which tables have data for it
/pipeline/download/<file> schools.csv or pipeline_report.json
/pipeline.json            the report as JSON
"""

import json
import os
import sqlite3
from html import escape

from flask import Flask, redirect, request, send_from_directory

import pipeline as pipe

OUT = pipe.OUT
REPORT = f"{OUT}/pipeline_report.json"
TABLES = ["schools", "school_info", "census", "abs", "ks4", "pupdest"]   # allowed table names
DOWNLOADS = ["schools.csv", "pipeline_report.json"]
SAMPLE_ROWS = 20
app = Flask(__name__)

STYLE = """
:root { --ink:#16202e; --muted:#667085; --line:#e4e7ec; --card:#ffffff; --bg:#f5f7fa;
        --blue:#2563eb; --blue-soft:#e8efff; --green:#15803d; --green-soft:#e7f6ec;
        --amber:#b45309; --amber-soft:#fdf1e2; }
* { box-sizing: border-box; }
body { margin: 0; background: var(--bg); color: var(--ink);
       font: 15px/1.45 -apple-system, "Segoe UI", Arial, sans-serif; }
main { max-width: 1180px; margin: 0 auto; padding: 40px 32px 64px; }
h1 { font-size: 30px; margin: 0; letter-spacing: -0.02em; }
h2 { font-size: 18px; margin: 44px 0 14px; }
a { color: inherit; text-decoration: none; }
.sub { color: var(--muted); margin: 4px 0 0; }
.num { font-variant-numeric: tabular-nums; }
code { font-family: ui-monospace, Menlo, monospace; font-size: 12.5px; }

.top { display: flex; justify-content: space-between; align-items: flex-end; gap: 16px; flex-wrap: wrap; }
.actions { display: flex; gap: 8px; flex-wrap: wrap; }
.btn { display: inline-block; border: 1px solid var(--line); background: var(--card); color: var(--ink);
       padding: 10px 14px; border-radius: 10px; font-family: inherit; font-size: 14px;
       font-weight: 600; line-height: 1; cursor: pointer; }
.btn:hover { border-color: #b5bfcc; }
.btn.primary { background: var(--blue); border-color: var(--blue); color: #fff; }
.btn.primary:hover { background: #1d4fd7; }
.btn:disabled { opacity: 0.6; cursor: wait; }

.stats { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-top: 26px; }
.stat { background: var(--card); border: 1px solid var(--line); border-radius: 14px; padding: 18px 20px; }
.stat b { display: block; font-size: 30px; letter-spacing: -0.02em; }
.stat span { color: var(--muted); font-size: 13px; }
.stat.ok b { color: var(--green); }
.banner { margin-top: 18px; padding: 12px 16px; border-radius: 12px; background: var(--amber-soft); color: var(--amber); }

.flow { display: grid; grid-template-columns: 1.1fr 1.1fr 1fr 0.9fr;
        grid-template-rows: repeat(5, auto); column-gap: 46px; row-gap: 10px; }
.col-title { color: var(--muted); font-size: 12px; text-transform: uppercase; letter-spacing: 0.08em; }
.node { position: relative; display: block; background: var(--card); border: 1px solid var(--line);
        border-radius: 12px; padding: 11px 14px; }
a.node:hover { border-color: var(--blue); box-shadow: 0 2px 10px rgba(37, 99, 235, 0.12); }
.node .name { font-weight: 600; font-size: 14px; }
.node .meta, .meta { color: var(--muted); font-size: 13px; }
.node.arrow::after { content: "→"; position: absolute; right: -32px; top: 50%;
                     transform: translateY(-50%); color: #98a2b3; font-size: 18px; }
.tall { grid-row: 1 / span 5; align-self: center; padding: 20px 18px; }
.tall .big { font-size: 26px; font-weight: 700; letter-spacing: -0.02em; margin: 6px 0 2px; }
.merge { background: var(--blue-soft); border-color: #c7d7fe; }
.db { background: #f0fdf4; border-color: #bbe5c8; }
.pill { display: inline-block; font-size: 12px; padding: 2px 8px; border-radius: 99px; margin-top: 6px; }
.pill.removed { background: #f2f4f7; color: #475467; }
.pill.ok { background: var(--green-soft); color: var(--green); }
.pill.wait { background: var(--amber-soft); color: var(--amber); }
.tables { margin: 10px 0 0; padding: 0; list-style: none; font-size: 13px; }
.tables a { display: block; padding: 3px 0; color: #1f6f3a; }
.tables a:hover { text-decoration: underline; }

.panel { background: var(--card); border: 1px solid var(--line); border-radius: 14px; padding: 6px 22px; }
.cov { display: grid; grid-template-columns: 110px 1fr 190px; align-items: center; gap: 16px;
       padding: 14px 0; border-bottom: 1px solid var(--line); }
.cov:last-child { border-bottom: 0; }
.track { display: flex; height: 12px; border-radius: 6px; overflow: hidden; background: #f2f4f7; }
.track .in { background: var(--blue); } .track .out { background: #f59e0b; }
.cov .why { grid-column: 2 / span 2; color: var(--muted); font-size: 13px; margin-top: -6px; }
.legend { color: var(--muted); font-size: 13px; margin: 0 0 10px; }
.legend i { display: inline-block; width: 10px; height: 10px; border-radius: 3px; margin: 0 5px 0 12px; }

.find { display: flex; gap: 8px; }
.find input { padding: 9px 12px; border: 1px solid var(--line); border-radius: 10px; font-family: inherit; font-size: 14px; width: 200px; }
.checks { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.check { background: var(--card); border: 1px solid var(--line); border-radius: 12px; padding: 12px 14px; display: flex; gap: 10px; }
.check b { color: var(--green); }

.scroll { overflow-x: auto; background: var(--card); border: 1px solid var(--line); border-radius: 14px; }
table.data { border-collapse: collapse; font-size: 13px; white-space: nowrap; }
.wide table.data { width: 100%; }
table.data th, table.data td { padding: 7px 12px; border-bottom: 1px solid var(--line); text-align: left; }
table.data th { background: #f9fafb; position: sticky; top: 0; }
.yes { color: var(--green); font-weight: 600; } .no { color: var(--muted); }
"""


def page(title, body):
    return (f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>"
            f"<meta name='viewport' content='width=device-width, initial-scale=1'>"
            f"<title>{escape(title)}</title><style>{STYLE}</style></head>"
            f"<body><main>{body}</main></body></html>")


def load_report():
    try:
        with open(REPORT, encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return None


def flow(report):
    """Four columns: raw files -> cleaned tables -> merge -> SQLite. Cleaned steps are links."""
    cleans = [s for s in report["steps"] if s.get("table")]
    merge = next(s for s in report["steps"] if s["step"] == "merge on urn")
    result = report["result"]

    raw_nodes, clean_nodes = "", ""
    for row, step in enumerate(cleans, start=1):
        removed = step["rows_in"] - step["rows_out"]
        raw_nodes += (f"<div class='node arrow' style='grid-column:1;grid-row:{row}'>"
                      f"<div class='name'><code>{escape(step['file'])}</code></div>"
                      f"<div class='meta num'>{step['rows_in']:,} rows</div></div>")
        extra = ""
        if step["table"] == "ks4":
            extra = {"ok": "<span class='pill ok'>+ clean_ks4_values</span>",
                     "missing": "<span class='pill wait'>values step pending</span>",
                     "failed": "<span class='pill wait'>values step failed</span>"}[result["ks4_values"]]
        pill = f"<span class='pill removed num'>−{removed:,}</span> " if removed else ""
        clean_nodes += (f"<a class='node arrow' href='/pipeline/table/{escape(step['table'])}' "
                        f"style='grid-column:2;grid-row:{row}'>"
                        f"<div class='name'><code>{escape(step['function'])}()</code></div>"
                        f"<div class='meta num'>{step['rows_out']:,} rows · {step['columns']} columns</div>"
                        f"{pill}{extra}</a>")

    links = "".join(f"<li><a href='/pipeline/table/{t}'><code>{t}</code></a></li>" for t in TABLES)
    return f"""
<div class="flow">
  <div class="col-title" style="grid-column:1;grid-row:1;margin-top:-26px">Raw CSV</div>
  <div class="col-title" style="grid-column:2;grid-row:1;margin-top:-26px">Cleaned</div>
  <div class="col-title" style="grid-column:3;grid-row:1;margin-top:-26px">Merge</div>
  <div class="col-title" style="grid-column:4;grid-row:1;margin-top:-26px">SQLite</div>
  {raw_nodes}{clean_nodes}
  <a class="node tall merge arrow" href="/pipeline/table/schools" style="grid-column:3">
    <div class="name"><code>merge_schools()</code></div>
    <div class="big num">{merge['rows_out']:,}</div>
    <div class="meta">schools · {merge['columns']} columns</div>
    <div class="meta" style="margin-top:10px">left join on <code>urn</code><br>
      <code>validate="one_to_one"</code><br><code>indicator</code> → <code>in_&lt;table&gt;</code></div>
  </a>
  <div class="node tall db" style="grid-column:4">
    <div class="name"><code>schools.db</code></div>
    <div class="big num">{result['sqlite_tables']}</div>
    <div class="meta">tables</div>
    <ul class="tables">{links}</ul>
  </div>
</div>"""


def coverage(report):
    rows = ""
    for row in report["coverage"]:
        if row["table"] == "school_info":
            continue
        share_in = row["matched"] / row["rows"] * 100
        why = ""
        if row.get("unmatched_types"):
            parts = ", ".join(f"{escape(k)} {v:,}" for k, v in row["unmatched_types"].items())
            why = f"<div class='why'>Not in school_info: {parts}</div>"
        unmatched = f" · {row['not_in_base']:,} unmatched" if row["not_in_base"] else ""
        rows += (f"<div class='cov'><b><code>{escape(row['table'])}</code></b>"
                 f"<div class='track'><div class='in' style='width:{share_in}%'></div>"
                 f"<div class='out' style='width:{100 - share_in}%'></div></div>"
                 f"<div class='meta num'>{row['matched']:,} / {row['rows']:,}{unmatched}</div>{why}</div>")
    return ("<p class='legend'><i style='background:var(--blue)'></i>matched"
            "<i style='background:#f59e0b'></i>not in school_info</p>"
            f"<div class='panel'>{rows}</div>")


def data_table(columns, rows):
    head = "".join(f"<th>{escape(str(c))}</th>" for c in columns)
    body = ""
    for row in rows:
        cells = ""
        for column, value in zip(columns, row):
            if column.startswith("in_"):
                cells += "<td class='yes'>yes</td>" if value else "<td class='no'>no</td>"
            else:
                cells += f"<td>{'' if value is None else escape(str(value))}</td>"
        body += f"<tr>{cells}</tr>"
    return f"<div class='scroll'><table class='data'><tr>{head}</tr>{body}</table></div>"


@app.get("/pipeline")
def pipeline():
    report = load_report()
    if report is None:
        return page("Pipeline", "<h1>Pipeline</h1><p class='sub'>No run yet.</p>"
                    "<form method='post' action='/pipeline/run' style='margin-top:18px'>"
                    "<button class='btn primary'>Run pipeline</button></form>")
    result = report["result"]
    checks = "".join(f"<div class='check'><b>✓</b><span>{escape(c)}</span></div>" for c in report["checks"])
    values_step = next(s for s in report["steps"] if s["step"] == "clean ks4 values")
    banner = "" if result["ks4_values"] == "ok" else (
        f"<div class='banner'>KS4 values step: {escape(values_step['note'])}</div>")
    body = f"""
<div class="top">
  <div><h1>Pipeline</h1><p class="sub">Last run {escape(report['started'])}</p></div>
  <div class="actions">
    <form method="post" action="/pipeline/run" onsubmit="this.querySelector('button').disabled=true;
      this.querySelector('button').textContent='Running…'">
      <button class="btn primary">Run again</button></form>
    <a class="btn" href="/pipeline/download/schools.csv">schools.csv</a>
    <a class="btn" href="/pipeline/download/pipeline_report.json">Report JSON</a>
  </div>
</div>
<div class="stats">
  <div class="stat"><b class="num">{result['schools']:,}</b><span>schools</span></div>
  <div class="stat"><b class="num">{result['with_ks4_results']:,}</b><span>with KS4 results</span></div>
  <div class="stat"><b class="num">{result['ks4_without_results']:,}</b><span>KS4 schools without results</span></div>
  <div class="stat ok"><b class="num">{len(report['checks'])}/{len(report['checks'])}</b><span>checks passed</span></div>
</div>
{banner}
<h2 style="margin-bottom:40px">Steps</h2>{flow(report)}
<h2>Find a school</h2>
<form class="find" method="get" action="/pipeline/school">
  <input name="urn" placeholder="URN, e.g. 100000" inputmode="numeric" required>
  <button class="btn">Find</button></form>
<h2>Merge coverage</h2>{coverage(report)}
<h2>Checks</h2><div class="checks">{checks}</div>"""
    return page("Pipeline", body)


@app.post("/pipeline/run")
def run_again():
    try:
        pipe.run()
    except (AssertionError, FileNotFoundError, ValueError) as error:
        message = escape(str(error) or type(error).__name__)
        return page("Pipeline", f"<h1>Run failed</h1><p class='banner'>{message}</p>"
                    "<p><a class='btn' href='/pipeline'>Back</a></p>"), 500
    return redirect("/pipeline")                  # back to the page, now with the new report


@app.get("/pipeline/table/<name>")
def table(name):
    if name not in TABLES:                        # table names cannot be ? parameters: check them
        return page("Not found", "<h1>Unknown table</h1><a class='btn' href='/pipeline'>Back</a>"), 404
    try:
        conn = sqlite3.connect(pipe.DB_PATH)
        cursor = conn.execute(f"SELECT * FROM {name} LIMIT ?", (SAMPLE_ROWS,))
        columns = [c[0] for c in cursor.description]
        rows = cursor.fetchall()
        count = conn.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
        conn.close()
    except sqlite3.Error:
        return page("No database", "<h1>No database yet</h1><a class='btn' href='/pipeline'>Back</a>"), 404
    body = (f"<div class='top'><div><h1><code style='font-size:26px'>{name}</code></h1>"
            f"<p class='sub num'>{count:,} rows · {len(columns)} columns · first {len(rows)} rows</p></div>"
            f"<div class='actions'><a class='btn' href='/pipeline'>← Back</a></div></div>"
            f"<div style='margin-top:22px'>{data_table(columns, rows)}</div>")
    return page(name, body)


@app.get("/pipeline/school")
def school():
    urn = request.args.get("urn", "").strip()
    back = "<a class='btn' href='/pipeline'>← Back</a>"
    if not urn.isdigit():
        return page("School", f"<h1>Enter a number</h1><p class='sub'>URN is a whole number.</p>{back}"), 400
    try:
        conn = sqlite3.connect(pipe.DB_PATH)
        cursor = conn.execute("SELECT * FROM schools WHERE urn = ?", (int(urn),))
        columns = [c[0] for c in cursor.description]
        row = cursor.fetchone()
        conn.close()
    except sqlite3.Error:
        return page("School", f"<h1>No database yet</h1>{back}"), 404
    if row is None:
        return page("School", f"<h1>URN {escape(urn)} not found</h1>"
                    f"<p class='sub'>Not in school_information.</p>{back}"), 404

    school_row = dict(zip(columns, row))
    flags = "".join(
        f"<span class='pill {'ok' if school_row[c] else 'removed'}' style='margin-right:6px'>"
        f"{c[3:]}: {'yes' if school_row[c] else 'no'}</span>"
        for c in columns if c.startswith("in_"))
    shown = [c for c in columns if school_row[c] is not None]
    body = (f"<div class='top'><div><h1>{escape(str(school_row.get('schname', '')))}</h1>"
            f"<p class='sub'>URN {escape(urn)} · {escape(str(school_row.get('town') or ''))}</p>"
            f"<div style='margin-top:6px'>{flags}</div></div><div class='actions'>{back}</div></div>"
            f"<div class='wide' style='margin-top:22px'>{data_table(['column', 'value'], [(c, school_row[c]) for c in shown])}</div>")
    return page(f"URN {urn}", body)


@app.get("/pipeline/download/<filename>")
def download(filename):
    if filename not in DOWNLOADS:
        return "Unknown file", 404
    return send_from_directory(os.path.abspath(OUT), filename, as_attachment=True)   # relative to where it runs


@app.get("/pipeline.json")
def pipeline_json():
    report = load_report()
    if report is None:
        return {"error": "no report yet"}, 404
    return report


if __name__ == "__main__":
    app.run(port=5001)        # 5000 is used by the StudyCompass app.py
