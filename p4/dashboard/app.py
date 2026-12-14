import base64
import io
import sqlite3
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import pandas as pd
from flask import Flask, render_template_string, request

app = Flask(__name__)

# app.py is in p4/dashboard; pipeline.py writes data/processed at repository root.
APP_DIR = Path(__file__).resolve().parent
if APP_DIR.name.lower() == "dashboard" and APP_DIR.parent.name.lower() == "p4":
    PROJECT_DIR = APP_DIR.parent.parent
elif APP_DIR.name.lower() == "dashboard":
    PROJECT_DIR = APP_DIR.parent
else:
    PROJECT_DIR = APP_DIR

DATA_DIR = PROJECT_DIR / "data" / "processed"
DB_FILE = DATA_DIR / "schools.db"


def load_data():
    """Load school information and absence data from the project SQLite database."""
    if not DB_FILE.exists():
        raise FileNotFoundError(
            f"Database not found: {DB_FILE}. Run the project pipeline from the repository root first."
        )

    with sqlite3.connect(DB_FILE) as conn:
        schools = pd.read_sql_query("SELECT * FROM school_info", conn)
        absence = pd.read_sql_query("SELECT * FROM abs", conn)

    schools.columns = schools.columns.str.lower()
    absence.columns = absence.columns.str.lower()
    schools["urn"] = pd.to_numeric(schools["urn"], errors="raise").astype(int)
    absence["urn"] = pd.to_numeric(absence["urn"], errors="raise").astype(int)
    absence["perctot"] = pd.to_numeric(absence["perctot"], errors="coerce")
    return schools, absence


def story_chart(absence):
    """Build an absence-versus-Attainment 8 chart using the KS4 SQLite table."""
    if not DB_FILE.exists():
        return None

    with sqlite3.connect(DB_FILE) as conn:
        ks4 = pd.read_sql_query(
            # rectype 1 = mainstream schools; special schools (2) have very different absence
            "SELECT urn, att8scr FROM ks4 WHERE rectype = '1'", conn
        )

    ks4.columns = ks4.columns.str.lower()
    ks4["urn"] = pd.to_numeric(ks4["urn"], errors="coerce")
    ks4["att8scr"] = pd.to_numeric(ks4["att8scr"], errors="coerce")
    df = (ks4.merge(absence[["urn", "perctot"]], on="urn", how="inner")
          .dropna(subset=["att8scr", "perctot"]))
    if len(df) < 2:
        return None

    fig, ax = plt.subplots(figsize=(7, 4.5), dpi=110)
    hb = ax.hexbin(df["perctot"], df["att8scr"], gridsize=30, cmap="Blues",
                   mincnt=1, extent=(2, 20, 10, 85))
    ax.set_xlabel("Overall absence (%)")
    ax.set_ylabel("Attainment 8 score")
    fig.colorbar(hb, ax=ax, label="Schools")
    fig.tight_layout()

    buf = io.BytesIO()
    fig.savefig(buf, format="png")
    plt.close(fig)
    return {
        "image": base64.b64encode(buf.getvalue()).decode(),
        "corr": round(df["perctot"].corr(df["att8scr"]), 2),
        "n": len(df),
    }


HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>England Schools Dashboard</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body { margin: 0; font-family: Arial, sans-serif; background: #f3f5f9; color: #263247; }
        header { background: #172b4d; color: white; padding: 25px 35px; }
        header h1 { margin: 0 0 8px; }
        main { padding: 25px 35px; }
        .cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 18px; margin-bottom: 25px; }
        .card, .panel { background: white; padding: 22px; border-radius: 12px; box-shadow: 0 2px 9px #0000000d; }
        .card h3 { color: #68758a; font-size: 14px; margin-top: 0; }
        .number { font-size: 30px; font-weight: bold; color: #244d83; }
        .charts { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; margin-bottom: 25px; }
        .chart-container { height: 300px; }
        select, button { padding: 10px; border-radius: 6px; border: 1px solid #ccd3df; margin: 5px; }
        button { background: #244d83; color: white; cursor: pointer; }
        table { width: 100%; border-collapse: collapse; background: white; }
        th, td { padding: 11px; border-bottom: 1px solid #e5e9f0; text-align: left; font-size: 13px; }
        th { background: #edf1f7; }
        .table-wrap { overflow-x: auto; margin-top: 15px; }
        .note { color: #68758a; font-size: 13px; }
        @media (max-width: 600px) { main { padding: 15px; } header { padding: 20px; } }
    </style>
</head>
<body>
<header>
    <h1>England Schools Dashboard</h1>
    <p>School Information and Absence Data Analysis</p>
</header>
<main>
    <section class="panel">
        <h2>Filter Schools</h2>
        <form method="GET">
            <label for="la">Local Authority:</label>
            <select name="la" id="la">
                <option value="">All Local Authorities</option>
                {% for item in authorities %}
                <option value="{{ item.value }}" {% if selected_la == item.value %}selected{% endif %}>{{ item.label }}</option>
                {% endfor %}
            </select>
            <button type="submit">Apply Filter</button>
            <a href="/">Reset</a>
        </form>
    </section>
    <br>
    <section class="cards">
        <div class="card"><h3>Total Schools</h3><div class="number">{{ total }}</div></div>
        <div class="card"><h3>Open Schools</h3><div class="number">{{ open_count }}</div></div>
        <div class="card"><h3>Genuine Closures</h3><div class="number">{{ closed_count }}</div></div>
        <div class="card"><h3>Average Absence (%)</h3><div class="number">{{ average_absence }}%</div></div>
    </section>
    <section class="charts">
        <div class="panel">
            <h2>School Status Categories</h2>
            <div class="chart-container"><canvas id="statusChart"></canvas></div>
            <p class="note">The third category combines academy conversions and schools with a planned closure record.</p>
        </div>
        <div class="panel">
            <h2>Absence Rate Distribution</h2>
            <div class="chart-container"><canvas id="absenceChart"></canvas></div>
        </div>
    </section>
    <section class="panel">
        <h2>School Records</h2>
        <p>Showing up to 100 records.</p>
        <div class="table-wrap">
            <table>
                <thead><tr><th>URN</th><th>Local Authority</th><th>School Name</th><th>Status</th><th>Genuine Closure</th></tr></thead>
                <tbody>
                    {% for row in rows %}
                    <tr>
                        <td>{{ row.urn }}</td><td>{{ row.la_name }}</td><td>{{ row.school_name }}</td>
                        <td>{{ row.status }}</td><td>{{ row.closed }}</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
    </section>
    <section class="panel">
        <h2>Attendance and KS4 Outcomes</h2>
        {% if story %}
        <img src="data:image/png;base64,{{ story.image }}" alt="Hexbin of absence and Attainment 8" style="max-width:100%;">
        <p class="note">Correlation: {{ story.corr }} ({{ story.n }} schools). Hexbin instead of scatter: thousands of schools overlap, colour shows where most of them are.</p>
        {% else %}
        <p class="note">Not enough KS4 data for this selection.</p>
        {% endif %}
    </section>
</main>
<script>
    new Chart(document.getElementById("statusChart"), {
        type: "bar",
        data: {
            labels: {{ status_labels | tojson }},
            datasets: [{ label: "Number of records", data: {{ status_values | tojson }} }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            indexAxis: "y",
            scales: { x: { beginAtZero: true } }
        }
    });

    new Chart(document.getElementById("absenceChart"), {
        type: "bar",
        data: {
            labels: {{ absence_labels | tojson }},
            datasets: [{ label: "Number of schools", data: {{ absence_values | tojson }} }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: { title: { display: true, text: "Total absence rate" } },
                y: { beginAtZero: true, title: { display: true, text: "Number of schools" } }
            }
        }
    });
</script>
</body>
</html>
"""


@app.route("/")
def dashboard():
    schools, absence = load_data()
    selected_la = request.args.get("la", "")

    # Use LA names in the dropdown, while retaining the code as a stable filter value.
    la_code_column = "la"
    la_name_column = "laname" if "laname" in schools.columns else la_code_column

    la_options = (
        schools[[la_code_column, la_name_column]]
        .dropna(subset=[la_code_column])
        .drop_duplicates()
        .sort_values(la_name_column)
    )
    authorities = [
        {"value": str(item[la_code_column]), "label": str(item[la_name_column])}
        for item in la_options.to_dict("records")
    ]

    if selected_la:
        schools = schools[schools[la_code_column].astype(str) == selected_la]

    total = len(schools)
    open_mask = schools["schstatus"].astype(str).str.strip().eq("Open")
    # SQLite stores True/False as 1/0
    closed_mask = schools["is_closed"].fillna(0).astype(int).eq(1)

    open_count = int(open_mask.sum())
    closed_count = int(closed_mask.sum())
    other_count = max(total - open_count - closed_count, 0)

    status_labels = [
        "Open Schools",
        "Genuine Closures",
        "Academy Conversions / Planned Closures",
    ]
    status_values = [open_count, closed_count, other_count]

    filtered_urns = schools["urn"].unique()
    filtered_absence = absence[absence["urn"].isin(filtered_urns)]

    average_absence = (
        round(filtered_absence["perctot"].mean(), 2)
        if not filtered_absence.empty else 0
    )

    absence_data = (
        filtered_absence["perctot"].dropna().round().value_counts().sort_index()
    )
    absence_labels = [f"{value:g}%" for value in absence_data.index]
    absence_values = absence_data.tolist()

    name_column = next(
        (col for col in ["establishmentname", "schname", "schoolname", "name"] if col in schools.columns),
        None,
    )

    # Prepare the table with vectorized pandas operations; no row-by-row iteration.
    table = schools.head(100).copy()
    table["school_name"] = table[name_column] if name_column else "Not available"
    table["la_name"] = table[la_name_column].fillna("Not available").astype(str)
    table["closed"] = closed_mask.loc[table.index].map({True: "Yes", False: "No"})
    table = table.rename(columns={"schstatus": "status"})
    rows = table[["urn", "la_name", "school_name", "status", "closed"]].to_dict("records")

    return render_template_string(
        HTML,
        authorities=authorities,
        selected_la=selected_la,
        total=total,
        open_count=open_count,
        closed_count=closed_count,
        average_absence=average_absence,
        status_labels=status_labels,
        status_values=status_values,
        absence_labels=absence_labels,
        absence_values=absence_values,
        rows=rows,
        story=story_chart(filtered_absence),
    )


if __name__ == "__main__":
    app.run(debug=True)
