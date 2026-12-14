"""Runs the whole Project 4 pipeline: clean -> merge -> SQLite -> report.

    python p4/pipeline.py            (run from the repository root)

Reads   data/england_*.csv           (the five raw files, not in the repository)
Writes  data/processed/schools.db    (every cleaned table + the merged "schools" table)
        data/processed/schools.csv   (the merged table)
        data/processed/pipeline_report.json   (what each step did; shown by pipeline_page.py)
"""

import json
import os
import sqlite3
import time

import pandas as pd

from clean_abs import clean_abs
from clean_census import clean_census
from clean_ks4_rows import clean_ks4_rows
from clean_pupdest import clean_pupdest
from clean_school_info import clean_school_info
from merge_tables import merge_schools

try:                                    # Efe's step: SUPP/NE/NP -> NaN, "53.10%" -> 53.1
    from clean_ks4_values import clean_ks4_values
except ImportError:
    clean_ks4_values = None

RAW = "data"
OUT = "data/processed"
DB_PATH = f"{OUT}/schools.db"

# KS4 has 430 columns; the merged table keeps the main measures only.
KS4_COLUMNS = ["urn", "tpup", "att8scr", "p8mea", "ptl2basics_94", "ptfsm6cla1a"]

STEPS = [   # table name, cleaning function, raw file
    ("school_info", clean_school_info, "england_school_information.csv"),
    ("census", clean_census, "england_census.csv"),
    ("abs", clean_abs, "england_abs.csv"),
    ("ks4", clean_ks4_rows, "england_ks4.csv"),
    ("pupdest", clean_pupdest, "england_ks4-pupdest.csv"),
]


STEP_NAMES = [f"clean {name}" for name, _, _ in STEPS] + [
    "clean ks4 values", "merge on urn", "save to SQLite"]
_progress = None          # optional function(step) called after every step (used by the web page)


def add_step(report, step):
    """Records one finished step in the report and tells the web page, if it is listening."""
    report["steps"].append(step)
    if _progress is not None:
        _progress(step)


def raw_rows(path):
    """Data rows in the raw file (header not counted), to compare with the cleaned table."""
    with open(path, encoding="utf-8-sig") as file:
        return sum(1 for _ in file) - 1


def run_ks4_values(ks4):
    """Runs Efe's clean_ks4_values() on the text columns of Esma's table.

    Efe's function works on text columns only (it was tested on the raw file), so urn
    (int) and no_results (True/False) are kept aside and put back afterwards. It returns
    (DataFrame, report). The KS4 measures used in the merge are then made numeric, so
    SQL can calculate with them; the codes were already turned into NaN by Efe's step.
    """
    keep = ["urn", "no_results"]
    values, values_report = clean_ks4_values(ks4.drop(columns=keep))
    cleaned = values.copy()
    for column in keep:
        cleaned[column] = ks4[column]
    cleaned = cleaned[list(ks4.columns)]          # same column order as Esma's table
    assert len(cleaned) == len(ks4)
    return cleaned, values_report


def numeric_measures(ks4):
    """Makes the KS4 measures used in the merge numeric, so SQL can calculate with them.
    "53.1%" -> 53.1; codes that are left (SUPP, NE, ...) -> NaN."""
    ks4 = ks4.copy()
    for column in KS4_COLUMNS[1:]:
        text = ks4[column].astype("string").str.strip().str.rstrip("%")
        ks4[column] = pd.to_numeric(text, errors="coerce")
    return ks4


def clean_all(report):
    """Cleans the five raw files. Returns {table name: cleaned DataFrame}."""
    tables = {}
    for name, clean, filename in STEPS:
        path = f"{RAW}/{filename}"
        start = time.perf_counter()
        table = clean(path)
        rows_in = raw_rows(path)
        add_step(report, {"step": f"clean {name}", "table": name, "file": filename,
                          "function": clean.__name__, "rows_in": rows_in,
                          "rows_out": len(table), "columns": table.shape[1],
                          "seconds": round(time.perf_counter() - start, 2)})
        tables[name] = table

    start = time.perf_counter()
    if clean_ks4_values is None:
        status = "missing"
        note = "skipped: clean_ks4_values.py is not in p4/ yet, ks4 values stay as text"
    else:
        try:
            tables["ks4"], values_report = run_ks4_values(tables["ks4"])
            status = "ok"
            note = (f"{sum(values_report['special_codes'].values()):,} codes -> NaN, "
                    f"{values_report['percentage_values_converted']:,} percentages -> numbers")
        except Exception as error:      # any error in this step: report it, keep the text values
            status = "failed"
            note = f"failed: {type(error).__name__} in clean_ks4_values(), ks4 values stay as text"
    report["ks4_values"] = status
    tables["ks4"] = numeric_measures(tables["ks4"])
    add_step(report, {"step": "clean ks4 values", "rows_in": len(tables["ks4"]),
                      "rows_out": len(tables["ks4"]), "columns": tables["ks4"].shape[1],
                      "seconds": round(time.perf_counter() - start, 2), "note": note})
    return tables


def save_to_sqlite(tables, merged, report):
    """Writes every table to one SQLite file and checks it by reading it back with SQL."""
    start = time.perf_counter()
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)                        # a fresh file every run
    conn = sqlite3.connect(DB_PATH)
    try:
        for name, table in {**tables, "schools": merged}.items():
            table.to_sql(name, conn, index=False)
            # the database itself now refuses a second row with the same URN
            conn.execute(f"CREATE UNIQUE INDEX idx_{name}_urn ON {name}(urn)")
            count = conn.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
            assert count == len(table), f"{name}: {count} rows in SQLite, {len(table)} in pandas"
        conn.commit()

        # The same join in SQL must give the same numbers as the pandas merge.
        for name in tables:
            if name == "school_info":
                continue
            sql_count = conn.execute(
                f"SELECT COUNT(*) FROM school_info AS s INNER JOIN {name} AS t ON t.urn = s.urn"
            ).fetchone()[0]
            assert sql_count == int(merged[f"in_{name}"].sum()), f"{name}: SQL join differs"
    finally:
        conn.close()

    add_step(report, {"step": "save to SQLite", "rows_in": len(merged),
                      "rows_out": len(merged), "columns": merged.shape[1],
                      "seconds": round(time.perf_counter() - start, 2),
                      "note": f"{len(tables) + 1} tables in {DB_PATH}"})


def run(progress=None):
    """Runs every step. progress: optional function(step) called after each step."""
    global _progress
    _progress = progress
    report = {"started": time.strftime("%Y-%m-%d %H:%M:%S"), "steps": [], "checks": []}
    os.makedirs(OUT, exist_ok=True)

    tables = clean_all(report)
    merge_input = dict(tables)
    merge_input["ks4"] = tables["ks4"][KS4_COLUMNS + ["no_results"]]

    start = time.perf_counter()
    merged, coverage = merge_schools(merge_input)
    add_step(report, {"step": "merge on urn", "rows_in": len(tables["school_info"]),
                      "rows_out": len(merged), "columns": merged.shape[1],
                      "seconds": round(time.perf_counter() - start, 2),
                      "note": "how='left', validate='one_to_one', indicator"})
    # Which kinds of schools did not match? (census has a schooltype column)
    base_urns = tables["school_info"]["urn"]
    for row in coverage:
        table = tables[row["table"]]
        unmatched = table[~table["urn"].isin(base_urns)]
        if "schooltype" in unmatched.columns and len(unmatched) > 0:
            row["unmatched_types"] = unmatched["schooltype"].value_counts().to_dict()
    report["coverage"] = coverage

    save_to_sqlite(tables, merged, report)
    merged.to_csv(f"{OUT}/schools.csv", index=False)

    # Every assert above passed if we got here; list them for the report page.
    report["checks"] = [
        "every table: urn is a unique integer",
        "merge: one_to_one, no rows added or lost",
        "merge: no column name clashes between tables",
        "ks4: no_results set for every ks4 school, empty for the others",
        "pupdest schools are all ks4 schools",
        "SQLite: row counts equal pandas, URN unique index on every table",
        "SQLite: INNER JOIN counts equal the pandas merge",
    ]
    report["result"] = {"schools": len(merged), "columns": merged.shape[1],
                        "sqlite_tables": len(tables) + 1,
                        "ks4_values": report["ks4_values"],
                        "with_ks4_results": int((merged["no_results"] == False).sum()),
                        "ks4_without_results": int((merged["no_results"] == True).sum())}

    with open(f"{OUT}/pipeline_report.json", "w", encoding="utf-8") as file:
        json.dump(report, file, indent=2)
    return report


if __name__ == "__main__":
    result = run()
    print()
    print("PIPELINE")
    for step in result["steps"]:
        print(f"  {step['step']:<18} {step['rows_in']:>7,} -> {step['rows_out']:>7,} rows"
              f"  {step['seconds']:>5}s  {step.get('note', '')}")
    print("COVERAGE (rows of each table found in school_info)")
    for row in result["coverage"]:
        print(f"  {row['table']:<12} {row['matched']:>7,} / {row['rows']:>7,}"
              f"   not in school_info: {row['not_in_base']}")
    print(f"Saved: {DB_PATH}, {OUT}/schools.csv, {OUT}/pipeline_report.json")
