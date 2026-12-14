"""Layout and HTML helpers for the pipeline web interface (pipeline_page.py).

Every page uses layout(): a sidebar with the menu and the page content on the right.
All text that comes from the data goes through escape(), so it is shown, never run.
"""

from html import escape
from urllib.parse import urlencode

MENU = [            # (link, label, key used to mark the open page)
    ("/pipeline", "Overview", "overview"),
    ("/pipeline/run", "Run", "run"),
    ("/pipeline/tables", "Tables", "tables"),
    ("/pipeline/schools", "Schools", "schools"),
    ("/pipeline/checks", "Checks", "checks"),
]

STYLE = """
:root { --ink:#16202e; --muted:#667085; --line:#e4e7ec; --card:#fff; --bg:#f5f7fa; --side:#0f172a;
        --blue:#2563eb; --blue-soft:#e8efff; --green:#15803d; --green-soft:#e7f6ec;
        --amber:#b45309; --amber-soft:#fdf1e2; --red:#b42318; --red-soft:#fef3f2; }
* { box-sizing: border-box; }
body { margin: 0; background: var(--bg); color: var(--ink);
       font: 15px/1.45 -apple-system, "Segoe UI", Arial, sans-serif; }
a { color: inherit; text-decoration: none; }
code { font-family: ui-monospace, Menlo, monospace; font-size: 12.5px; }
.num { font-variant-numeric: tabular-nums; }

.app { display: grid; grid-template-columns: 228px 1fr; min-height: 100vh; }
.side { background: var(--side); color: #cbd5e1; padding: 26px 16px; position: sticky; top: 0; height: 100vh;
        display: flex; flex-direction: column; }
.brand { color: #fff; font-weight: 700; font-size: 16px; padding: 0 10px 22px; letter-spacing: -0.01em; }
.brand span { display: block; color: #94a3b8; font-weight: 400; font-size: 12.5px; margin-top: 2px; }
.nav a { display: block; padding: 9px 12px; border-radius: 9px; margin-bottom: 2px; font-size: 14.5px; }
.nav a:hover { background: #1e293b; color: #fff; }
.nav a.on { background: #1e3a8a; color: #fff; font-weight: 600; }
.side .foot { margin-top: auto; font-size: 12.5px; color: #94a3b8; padding: 0 10px; }
.side .foot b { color: #e2e8f0; font-weight: 600; display: block; }

main { padding: 34px 40px 64px; max-width: 1240px; width: 100%; }
h1 { font-size: 28px; margin: 0; letter-spacing: -0.02em; }
h2 { font-size: 18px; margin: 40px 0 14px; }
.sub, .meta { color: var(--muted); }
.sub { margin: 4px 0 0; }
.meta { font-size: 13px; }
.top { display: flex; justify-content: space-between; align-items: flex-end; gap: 16px; flex-wrap: wrap; }
.actions { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }

.btn { display: inline-block; border: 1px solid var(--line); background: var(--card); color: var(--ink);
       padding: 10px 14px; border-radius: 10px; font-family: inherit; font-size: 14px; font-weight: 600;
       line-height: 1; cursor: pointer; }
.btn:hover { border-color: #b5bfcc; }
.btn.primary { background: var(--blue); border-color: var(--blue); color: #fff; }
.btn.primary:hover { background: #1d4fd7; }
.btn:disabled, .btn.off { opacity: 0.45; pointer-events: none; }
input.text { padding: 10px 12px; border: 1px solid var(--line); border-radius: 10px; font-family: inherit;
             font-size: 14px; width: 320px; background: #fff; }
input.text:focus { outline: 2px solid #bfd3fe; border-color: var(--blue); }

.card { background: var(--card); border: 1px solid var(--line); border-radius: 14px; }
.stats { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-top: 24px; }
.stat { padding: 18px 20px; }
.stat b { display: block; font-size: 30px; letter-spacing: -0.02em; }
.stat span { color: var(--muted); font-size: 13px; }
.stat.ok b { color: var(--green); }
.banner { margin-top: 18px; padding: 12px 16px; border-radius: 12px; background: var(--amber-soft); color: var(--amber); }
.banner.err { background: var(--red-soft); color: var(--red); }
.empty { padding: 48px; text-align: center; color: var(--muted); }

.flow { display: grid; grid-template-columns: 1.1fr 1.1fr 1fr 0.9fr; grid-template-rows: repeat(5, auto);
        column-gap: 46px; row-gap: 10px; margin-top: 36px; }
.col-title { color: var(--muted); font-size: 12px; text-transform: uppercase; letter-spacing: 0.08em; margin-top: -26px; }
.node { position: relative; display: block; background: var(--card); border: 1px solid var(--line);
        border-radius: 12px; padding: 11px 14px; }
a.node:hover { border-color: var(--blue); box-shadow: 0 2px 10px rgba(37, 99, 235, 0.12); }
.node .name { font-weight: 600; font-size: 14px; }
.node.arrow::after { content: "→"; position: absolute; right: -32px; top: 50%; transform: translateY(-50%);
                     color: #98a2b3; font-size: 18px; }
.tall { grid-row: 1 / span 5; align-self: center; padding: 20px 18px; }
.tall .big { font-size: 26px; font-weight: 700; letter-spacing: -0.02em; margin: 6px 0 2px; }
.merge { background: var(--blue-soft); border-color: #c7d7fe; }
.db { background: #f0fdf4; border-color: #bbe5c8; }
.pill { display: inline-block; font-size: 12px; padding: 2px 8px; border-radius: 99px; margin-top: 6px; }
.pill.removed { background: #f2f4f7; color: #475467; }
.pill.ok { background: var(--green-soft); color: var(--green); }
.pill.wait { background: var(--amber-soft); color: var(--amber); }
.pill.no { background: #f2f4f7; color: #667085; }
.links { margin: 10px 0 0; padding: 0; list-style: none; font-size: 13px; }
.links a { display: block; padding: 3px 0; color: #1f6f3a; }
.links a:hover { text-decoration: underline; }

.cov { display: grid; grid-template-columns: 110px 1fr 200px; align-items: center; gap: 16px;
       padding: 14px 22px; border-bottom: 1px solid var(--line); }
.cov:last-child { border-bottom: 0; }
.track { display: flex; height: 12px; border-radius: 6px; overflow: hidden; background: #f2f4f7; }
.track .in { background: var(--blue); } .track .out { background: #f59e0b; }
.cov .why { grid-column: 2 / span 2; color: var(--muted); font-size: 13px; margin-top: -6px; }
.legend { color: var(--muted); font-size: 13px; margin: 0 0 10px; }
.legend i { display: inline-block; width: 10px; height: 10px; border-radius: 3px; margin: 0 5px 0 12px; }

.steps { list-style: none; margin: 0; padding: 0; }
.steps li { display: grid; grid-template-columns: 28px 1fr 160px 70px; gap: 12px; align-items: center;
            padding: 13px 20px; border-bottom: 1px solid var(--line); }
.steps li:last-child { border-bottom: 0; }
.dot { width: 20px; height: 20px; border-radius: 50%; border: 2px solid #d0d5dd; display: grid;
       place-items: center; font-size: 12px; color: #fff; }
.steps li.done .dot { background: var(--green); border-color: var(--green); }
.steps li.active .dot { border-color: var(--blue); border-top-color: transparent; animation: spin 0.8s linear infinite; }
.steps li.fail .dot { background: var(--red); border-color: var(--red); }
.steps li.pending { color: #98a2b3; }
@keyframes spin { to { transform: rotate(360deg); } }

.grid-cards { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin-top: 24px; }
a.tcard { padding: 18px 20px; }
a.tcard:hover { border-color: var(--blue); box-shadow: 0 2px 10px rgba(37, 99, 235, 0.12); }
a.tcard b { font-size: 22px; display: block; margin-top: 8px; }

.scroll { overflow: auto; max-height: 68vh; }
table.data { border-collapse: collapse; font-size: 13px; white-space: nowrap; width: 100%; }
table.data th, table.data td { padding: 8px 12px; border-bottom: 1px solid var(--line); text-align: left; }
table.data th { background: #f9fafb; position: sticky; top: 0; z-index: 1; font-weight: 600; }
table.data th a:hover { color: var(--blue); }
table.data tr:hover td { background: #fafbff; }
table.data td a { color: var(--blue); font-weight: 600; }
.yes { color: var(--green); font-weight: 600; } .no { color: var(--muted); }
.pager { display: flex; justify-content: space-between; align-items: center; padding: 12px 16px;
         border-top: 1px solid var(--line); }

.result { display: flex; justify-content: space-between; align-items: center; padding: 14px 20px;
          border-bottom: 1px solid var(--line); }
.result:last-child { border-bottom: 0; }
.result:hover { background: #fafbff; }
.result b { display: block; }

.section { margin-top: 18px; }
.section h3 { font-size: 15px; margin: 0; padding: 14px 20px; border-bottom: 1px solid var(--line);
              display: flex; justify-content: space-between; align-items: center; }
.fields { display: grid; grid-template-columns: repeat(3, 1fr); }
.field { padding: 11px 20px; border-bottom: 1px solid var(--line); border-right: 1px solid var(--line); min-width: 0; }
.field span { display: block; color: var(--muted); font-size: 12px; }
.field b { font-weight: 500; overflow-wrap: anywhere; }

.checks { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.check { padding: 12px 14px; display: flex; gap: 10px; }
.check b { color: var(--green); }
"""


def layout(title, active, body, last_run=""):
    """The frame of every page: sidebar menu + content."""
    nav = "".join(f"<a class='{'on' if key == active else ''}' href='{link}'>{label}</a>"
                  for link, label, key in MENU)
    foot = f"<b>Last run</b>{escape(last_run)}" if last_run else "<b>No run yet</b>"
    return (f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>"
            f"<meta name='viewport' content='width=device-width, initial-scale=1'>"
            f"<title>{escape(title)} · School Pipeline</title><style>{STYLE}</style></head><body>"
            f"<div class='app'><aside class='side'><div class='brand'>School Pipeline"
            f"<span>StudyCompass · Project 4</span></div><nav class='nav'>{nav}</nav>"
            f"<div class='foot'>{foot}</div></aside><main>{body}</main></div></body></html>")


def header(title, subtitle="", actions=""):
    sub = f"<p class='sub'>{subtitle}</p>" if subtitle else ""
    return f"<div class='top'><div><h1>{title}</h1>{sub}</div><div class='actions'>{actions}</div></div>"


def link_with(path, params, **changes):
    """The same page address with some query values changed (for sorting and paging)."""
    merged = {**params, **changes}
    return f"{path}?{urlencode({k: v for k, v in merged.items() if v not in ('', None)})}"


def cell(column, value):
    if column.startswith("in_"):
        return "<td class='yes'>yes</td>" if value else "<td class='no'>no</td>"
    if value is None:
        return "<td class='no'>–</td>"
    if isinstance(value, float):
        return f"<td class='num'>{value:g}</td>"
    return f"<td>{escape(str(value))}</td>"
