"""Bonus: the web interface of the pipeline.

    python p4/pipeline_page.py    then open http://127.0.0.1:5001/pipeline

Overview  /pipeline                  numbers, the pipeline as a flow, merge coverage
Run       /pipeline/run              run the pipeline and watch every step finish
Tables    /pipeline/tables           the six SQLite tables; open one to page, sort and search it
Schools   /pipeline/schools?q=...    find a school by name, town or URN, open its profile
Checks    /pipeline/checks           every check of the last run and the note of every step
Data      /pipeline/download/<file>, /pipeline.json, /pipeline/status (JSON for the Run page)
"""

import json
import os
import sqlite3
import threading
from html import escape

from flask import Flask, redirect, request, send_from_directory

import pipeline as pipe
from merge_tables import ID_COLUMNS
from pipeline_ui import cell, header, layout, link_with

REPORT = f"{pipe.OUT}/pipeline_report.json"
TABLES = ["schools", "school_info", "census", "abs", "ks4", "pupdest"]   # the only allowed names
SOURCES = TABLES[1:]
DOWNLOADS = ["schools.csv", "pipeline_report.json"]
PAGE_SIZE = 25
app = Flask(__name__)

# State of a run started from the browser. The lock makes sure only one run happens at a time.
RUN = {"running": False, "steps": [], "error": ""}
RUN_LOCK = threading.Lock()


# ---------- reading the report and the database ----------

def load_report():
    try:
        with open(REPORT, encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return None


def last_run():
    report = load_report()
    return report["started"] if report else ""


def connect():
    """Opens the database read-only, so the pages can never change the data."""
    path = os.path.abspath(pipe.DB_PATH)
    if not os.path.exists(path):
        return None
    return sqlite3.connect(f"file:{path}?mode=ro", uri=True)


def columns_of(conn, table):
    return [row[1] for row in conn.execute(f"PRAGMA table_info({table})")]   # table is checked first


def page(title, active, body):
    return layout(title, active, body, last_run())


def no_data(active):
    body = header("No data yet") + ("<div class='card empty' style='margin-top:24px'>Run the pipeline first."
                                    "<p><a class='btn primary' href='/pipeline/run'>Go to Run</a></p></div>")
    return page("No data", active, body), 404


# ---------- Overview ----------

def flow(report):
    """Four columns: raw files -> cleaned tables -> merge -> SQLite. Every box is a link."""
    cleans = [s for s in report["steps"] if s.get("table")]
    merge = next(s for s in report["steps"] if s["step"] == "merge on urn")
    status = report["result"]["ks4_values"]
    titles = "".join(f"<div class='col-title' style='grid-column:{i};grid-row:1'>{t}</div>"
                     for i, t in enumerate(["Raw CSV", "Cleaned", "Merge", "SQLite"], start=1))
    boxes = ""
    for row, step in enumerate(cleans, start=1):
        removed = step["rows_in"] - step["rows_out"]
        boxes += (f"<div class='node arrow' style='grid-column:1;grid-row:{row}'>"
                  f"<div class='name'><code>{escape(step['file'])}</code></div>"
                  f"<div class='meta num'>{step['rows_in']:,} rows</div></div>")
        extra = ""
        if step["table"] == "ks4":
            extra = {"ok": "<span class='pill ok'>+ clean_ks4_values</span>",
                     "missing": "<span class='pill wait'>values step pending</span>",
                     "failed": "<span class='pill wait'>values step failed</span>"}[status]
        pill = f"<span class='pill removed num'>−{removed:,}</span> " if removed else ""
        boxes += (f"<a class='node arrow' href='/pipeline/table/{step['table']}' style='grid-column:2;grid-row:{row}'>"
                  f"<div class='name'><code>{escape(step['function'])}()</code></div>"
                  f"<div class='meta num'>{step['rows_out']:,} rows · {step['columns']} columns</div>{pill}{extra}</a>")
    links = "".join(f"<li><a href='/pipeline/table/{t}'><code>{t}</code></a></li>" for t in TABLES)
    return (f"<div class='flow'>{titles}{boxes}"
            f"<a class='node tall merge arrow' href='/pipeline/table/schools' style='grid-column:3'>"
            f"<div class='name'><code>merge_schools()</code></div><div class='big num'>{merge['rows_out']:,}</div>"
            f"<div class='meta'>schools · {merge['columns']} columns</div>"
            f"<div class='meta' style='margin-top:10px'>left join on <code>urn</code><br>"
            f"<code>validate=\"one_to_one\"</code><br><code>indicator</code> → <code>in_&lt;table&gt;</code></div></a>"
            f"<div class='node tall db' style='grid-column:4'><div class='name'><code>schools.db</code></div>"
            f"<div class='big num'>{report['result']['sqlite_tables']}</div><div class='meta'>tables</div>"
            f"<ul class='links'>{links}</ul></div></div>")


def coverage(report):
    rows = ""
    for row in report["coverage"]:
        if row["table"] == "school_info":
            continue
        share = row["matched"] / row["rows"] * 100
        why = ""
        if row.get("unmatched_types"):
            parts = ", ".join(f"{escape(k)} {v:,}" for k, v in row["unmatched_types"].items())
            why = f"<div class='why'>Not in school_info: {parts}</div>"
        unmatched = f" · {row['not_in_base']:,} unmatched" if row["not_in_base"] else ""
        rows += (f"<div class='cov'><b><code>{escape(row['table'])}</code></b>"
                 f"<div class='track'><div class='in' style='width:{share}%'></div>"
                 f"<div class='out' style='width:{100 - share}%'></div></div>"
                 f"<div class='meta num'>{row['matched']:,} / {row['rows']:,}{unmatched}</div>{why}</div>")
    return ("<p class='legend'><i style='background:var(--blue)'></i>matched"
            "<i style='background:#f59e0b'></i>not in school_info</p>"
            f"<div class='card'>{rows}</div>")


def values_banner(report):
    if report["result"]["ks4_values"] == "ok":
        return ""
    note = next(s for s in report["steps"] if s["step"] == "clean ks4 values")["note"]
    return f"<div class='banner'>KS4 values step: {escape(note)}</div>"


@app.get("/pipeline")
def overview():
    report = load_report()
    if report is None:
        return no_data("overview")
    result = report["result"]
    actions = ("<a class='btn' href='/pipeline/download/schools.csv'>schools.csv</a>"
               "<a class='btn' href='/pipeline/download/pipeline_report.json'>Report JSON</a>"
               "<a class='btn primary' href='/pipeline/run'>Run</a>")
    body = (header("Overview", f"{result['schools']:,} schools · {result['columns']} columns", actions) +
            f"""<div class="stats">
  <div class="card stat"><b class="num">{result['schools']:,}</b><span>schools</span></div>
  <div class="card stat"><b class="num">{result['with_ks4_results']:,}</b><span>with KS4 results</span></div>
  <div class="card stat"><b class="num">{result['ks4_without_results']:,}</b><span>KS4 schools without results</span></div>
  <a class="card stat ok" href="/pipeline/checks"><b class="num">{len(report['checks'])}/{len(report['checks'])}</b><span>checks passed</span></a>
</div>{values_banner(report)}
<h2 style="margin-bottom:40px">Pipeline</h2>{flow(report)}
<h2>Merge coverage</h2>{coverage(report)}""")
    return page("Overview", "overview", body)


# ---------- Run ----------

def run_in_background():
    def on_step(step):
        RUN["steps"].append(step["step"])
    try:
        pipe.run(progress=on_step)
    except Exception as error:          # shown on the Run page instead of a crash
        RUN["error"] = f"{type(error).__name__}: {error}"
    finally:
        RUN["running"] = False


@app.post("/pipeline/run")
def start_run():
    with RUN_LOCK:
        if not RUN["running"]:
            RUN.update(running=True, steps=[], error="")
            threading.Thread(target=run_in_background, daemon=True).start()
    return redirect("/pipeline/run")


@app.get("/pipeline/status")
def run_status():
    return {"running": RUN["running"], "done": RUN["steps"], "error": RUN["error"],
            "all": pipe.STEP_NAMES}


@app.get("/pipeline/run")
def run_page():
    report = load_report()
    timing = {s["step"]: s for s in report["steps"]} if report else {}
    items = ""
    for name in pipe.STEP_NAMES:
        step = timing.get(name)
        detail = f"{step['rows_out']:,} rows" if step else ""
        seconds = f"{step['seconds']}s" if step else ""
        items += (f"<li class='pending' data-step='{escape(name)}'><span class='dot'></span>"
                  f"<span>{escape(name)}</span><span class='meta num'>{detail}</span>"
                  f"<span class='meta num'>{seconds}</span></li>")
    button = ("<form method='post' action='/pipeline/run'>"
              "<button class='btn primary' id='go'>Run pipeline</button></form>")
    body = header("Run", "Clean → merge → SQLite", button) + f"""
<div id="msg"></div>
<div class="card" style="margin-top:24px"><ul class="steps" id="steps">{items}</ul></div>
<script>
const steps = [...document.querySelectorAll('#steps li')];
function paint(data) {{
  const done = new Set(data.done);
  let activeSet = false;
  steps.forEach(li => {{
    const name = li.dataset.step;
    li.className = 'pending';
    li.querySelector('.dot').textContent = '';
    if (done.has(name)) {{ li.className = 'done'; li.querySelector('.dot').textContent = '✓'; }}
    else if (data.running && !activeSet) {{ li.className = 'active'; activeSet = true; }}
    else if (data.error && !activeSet) {{ li.className = 'fail'; li.querySelector('.dot').textContent = '!'; activeSet = true; }}
  }});
  document.getElementById('go').disabled = data.running;
  document.getElementById('go').textContent = data.running ? 'Running…' : 'Run pipeline';
  document.getElementById('msg').innerHTML = data.error
    ? '<div class="banner err">' + data.error.replace(/</g, '&lt;') + '</div>' : '';
}}
async function poll() {{
  const data = await (await fetch('/pipeline/status')).json();
  if (data.running || data.done.length || data.error) paint(data);
  else steps.forEach(li => {{ if (li.querySelector('.meta').textContent) {{ li.className = 'done';
    li.querySelector('.dot').textContent = '✓'; }} }});
  if (data.running) setTimeout(poll, 400);
  else if (data.done.length === data.all.length && !window.seen) {{ window.seen = true;
    document.getElementById('msg').innerHTML = '<div class="banner" style="background:var(--green-soft);color:var(--green)">'
      + 'Done. <a href="/pipeline" style="text-decoration:underline">See the overview</a></div>'; }}
}}
poll();
</script>"""
    return page("Run", "run", body)


# ---------- Tables ----------

@app.get("/pipeline/tables")
def tables():
    conn = connect()
    if conn is None:
        return no_data("tables")
    cards = ""
    for name in TABLES:
        count = conn.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
        width = len(columns_of(conn, name))
        label = "merged table" if name == "schools" else "cleaned table"
        cards += (f"<a class='card tcard' href='/pipeline/table/{name}'><code>{name}</code>"
                  f"<b class='num'>{count:,}</b><span class='meta'>rows · {width} columns · {label}</span></a>")
    conn.close()
    return page("Tables", "tables", header("Tables", "data/processed/schools.db") +
                f"<div class='grid-cards'>{cards}</div>")


@app.get("/pipeline/table/<name>")
def table(name):
    if name not in TABLES:                       # table names cannot be ? parameters, so check them
        return page("Not found", "tables", header("Unknown table") +
                    "<p><a class='btn' href='/pipeline/tables'>← Tables</a></p>"), 404
    conn = connect()
    if conn is None:
        return no_data("tables")
    columns = columns_of(conn, name)
    args = {"q": request.args.get("q", "").strip(), "sort": request.args.get("sort", "urn"),
            "desc": request.args.get("desc", ""), "page": request.args.get("page", "1")}
    sort = args["sort"] if args["sort"] in columns else "urn"      # only real column names
    order = "DESC" if args["desc"] == "1" else "ASC"

    where, values = "", []
    if args["q"]:
        text_columns = [c for c in ("schname", "town", "laname") if c in columns]
        parts = [f"{c} LIKE ?" for c in text_columns]
        values = [f"%{args['q']}%"] * len(text_columns)
        if args["q"].isdigit():
            parts.append("urn = ?")
            values.append(int(args["q"]))
        where = "WHERE " + " OR ".join(parts) if parts else "WHERE 0"

    total = conn.execute(f"SELECT COUNT(*) FROM {name} {where}", values).fetchone()[0]
    pages = max(1, -(-total // PAGE_SIZE))
    current = min(max(int(args["page"]) if args["page"].isdigit() else 1, 1), pages)
    rows = conn.execute(f'SELECT * FROM {name} {where} ORDER BY "{sort}" {order} LIMIT ? OFFSET ?',
                        values + [PAGE_SIZE, (current - 1) * PAGE_SIZE]).fetchall()
    conn.close()

    path = f"/pipeline/table/{name}"
    head = ""
    for column in columns:
        arrow = (" ↓" if order == "DESC" else " ↑") if column == sort else ""
        flip = "" if (column == sort and order == "DESC") else ("1" if column == sort else "")
        head += f"<th><a href='{escape(link_with(path, args, sort=column, desc=flip, page=1))}'>{escape(column)}{arrow}</a></th>"
    body_rows = ""
    for row in rows:
        cells = ""
        for column, value in zip(columns, row):
            if column == "urn" and name == "schools":
                cells += f"<td><a href='/pipeline/school/{value}'>{value}</a></td>"
            else:
                cells += cell(column, value)
        body_rows += f"<tr>{cells}</tr>"
    if not rows:
        body_rows = f"<tr><td colspan='{len(columns)}' class='empty'>No rows match.</td></tr>"

    previous = link_with(path, args, page=current - 1)
    following = link_with(path, args, page=current + 1)
    search = (f"<form method='get' action='{path}' class='actions'>"
              f"<input class='text' name='q' value='{escape(args['q'])}' placeholder='Name, town or URN'>"
              f"<input type='hidden' name='sort' value='{escape(sort)}'>"
              f"<input type='hidden' name='desc' value='{escape(args['desc'])}'>"
              f"<button class='btn'>Search</button></form>")
    body = (header(f"<code style='font-size:24px'>{name}</code>",
                   f"<span class='num'>{total:,} rows · {len(columns)} columns</span>", search) +
            f"<div class='card' style='margin-top:22px'><div class='scroll'><table class='data'>"
            f"<tr>{head}</tr>{body_rows}</table></div>"
            f"<div class='pager'><a class='btn {'off' if current == 1 else ''}' href='{escape(previous)}'>← Previous</a>"
            f"<span class='meta num'>Page {current:,} of {pages:,}</span>"
            f"<a class='btn {'off' if current == pages else ''}' href='{escape(following)}'>Next →</a></div></div>")
    return page(name, "tables", body)


# ---------- Schools ----------

@app.get("/pipeline/schools")
def schools():
    q = request.args.get("q", "").strip()
    if not q and request.args.get("urn", "").isdigit():          # old address of the first version
        return redirect(f"/pipeline/school/{request.args['urn']}")
    form = (f"<form method='get' action='/pipeline/schools' class='actions' style='margin-top:22px'>"
            f"<input class='text' name='q' value='{escape(q)}' placeholder='School name, town or URN' autofocus>"
            f"<button class='btn primary'>Search</button></form>")
    if not q:
        return page("Schools", "schools", header("Schools", "Search the merged table") + form)
    conn = connect()
    if conn is None:
        return no_data("schools")
    sql = ("SELECT urn, schname, town, schooltype, in_census, in_abs, in_ks4, in_pupdest FROM schools "
           "WHERE schname LIKE ? OR town LIKE ? OR urn = ? ORDER BY schname LIMIT 50")
    found = conn.execute(sql, (f"%{q}%", f"%{q}%", int(q) if q.isdigit() else -1)).fetchall()
    conn.close()
    results = ""
    for urn, name, town, kind, *flags in found:
        pills = "".join(f"<span class='pill {'ok' if on else 'no'}' style='margin-left:6px'>{src}</span>"
                        for src, on in zip(["census", "abs", "ks4", "pupdest"], flags))
        results += (f"<a class='result' href='/pipeline/school/{urn}'><div><b>{escape(str(name))}</b>"
                    f"<span class='meta'>URN {urn} · {escape(str(town or ''))} · {escape(str(kind or ''))}</span></div>"
                    f"<div>{pills}</div></a>")
    if not results:
        results = "<div class='empty'>No school found.</div>"
    shown = f"{len(found)} result{'s' if len(found) != 1 else ''}" + (" (first 50)" if len(found) == 50 else "")
    body = header("Schools", shown) + form + f"<div class='card' style='margin-top:18px'>{results}</div>"
    return page("Schools", "schools", body)


@app.get("/pipeline/school/<int:urn>")
def school(urn):
    conn = connect()
    if conn is None:
        return no_data("schools")
    cursor = conn.execute("SELECT * FROM schools WHERE urn = ?", (urn,))
    columns = [c[0] for c in cursor.description]
    row = cursor.fetchone()
    source_columns = {src: columns_of(conn, src) for src in SOURCES}
    conn.close()
    back = "<a class='btn' href='javascript:history.back()'>← Back</a>"
    if row is None:
        return page("School", "schools", header(f"URN {urn} not found", "Not in school_information.", back)), 404

    school_row = dict(zip(columns, row))
    used = {"urn"} | {c for c in columns if c.startswith("in_")}
    sections = ""
    for src in SOURCES:
        own = [c for c in source_columns[src] if c in columns and c not in used
               and (src == "school_info" or c not in ID_COLUMNS)]
        used |= set(own)
        has_data = src == "school_info" or school_row.get(f"in_{src}")
        tag = "<span class='pill ok'>data</span>" if has_data else "<span class='pill no'>no row</span>"
        if has_data:
            fields = "".join(f"<div class='field'><span>{escape(c)}</span>"
                             f"<b>{'–' if school_row[c] is None else escape(str(school_row[c]))}</b></div>"
                             for c in own)
            content = f"<div class='fields'>{fields}</div>"
        else:
            content = f"<div class='empty' style='padding:20px'>This school has no row in <code>{src}</code>.</div>"
        sections += (f"<div class='card section'><h3><a href='/pipeline/table/{src}?q={urn}'><code>{src}</code></a>"
                     f"{tag}</h3>{content}</div>")
    subtitle = " · ".join(escape(str(school_row.get(c) or "")) for c in ("town", "schooltype", "schstatus"))
    body = header(escape(str(school_row.get("schname", ""))), f"URN {urn} · {subtitle}", back) + sections
    return page(str(school_row.get("schname", "School")), "schools", body)


# ---------- Checks ----------

@app.get("/pipeline/checks")
def checks():
    report = load_report()
    if report is None:
        return no_data("checks")
    items = "".join(f"<div class='card check'><b>✓</b><span>{escape(c)}</span></div>" for c in report["checks"])
    notes = "".join(f"<li class='done'><span class='dot'>✓</span><span>{escape(s['step'])}</span>"
                    f"<span class='meta'>{escape(s.get('note', ''))}</span><span class='meta num'>{s['seconds']}s</span></li>"
                    for s in report["steps"])
    body = (header("Checks", f"{len(report['checks'])} assert checks passed in the last run") +
            values_banner(report) +
            f"<div class='checks' style='margin-top:22px'>{items}</div>"
            f"<h2>Steps</h2><div class='card'><ul class='steps'>{notes}</ul></div>")
    return page("Checks", "checks", body)


# ---------- files ----------

@app.get("/pipeline/download/<filename>")
def download(filename):
    if filename not in DOWNLOADS:
        return "Unknown file", 404
    return send_from_directory(os.path.abspath(pipe.OUT), filename, as_attachment=True)


@app.get("/pipeline.json")
def pipeline_json():
    report = load_report()
    if report is None:
        return {"error": "no report yet"}, 404
    return report


@app.get("/")
def home():
    return redirect("/pipeline")


if __name__ == "__main__":
    app.run(port=5001)        # 5000 is used by the StudyCompass app.py
