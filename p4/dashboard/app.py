
from pathlib import Path

import pandas as pd
from flask import Flask, render_template_string, request

app = Flask(__name__)

DATA_DIR = Path("data/processed")

SCHOOL_FILE = DATA_DIR / "school_information_cleaned.csv"
ABSENCE_FILE = DATA_DIR / "abs_cleaned.csv"


def load_data():
    schools = pd.read_csv(SCHOOL_FILE)
    absence = pd.read_csv(ABSENCE_FILE)

    schools.columns = schools.columns.str.lower()
    absence.columns = absence.columns.str.lower()

    schools["urn"] = pd.to_numeric(schools["urn"], errors="raise").astype(int)
    absence["urn"] = pd.to_numeric(absence["urn"], errors="raise").astype(int)

    return schools, absence


HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>England Schools Dashboard</title>

    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>

    <style>
        body {
            margin: 0;
            font-family: Arial, sans-serif;
            background: #f3f5f9;
            color: #263247;
        }

        header {
            background: #172b4d;
            color: white;
            padding: 25px 35px;
        }

        header h1 { margin: 0 0 8px; }

        main { padding: 25px 35px; }

        .cards {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
            gap: 18px;
            margin-bottom: 25px;
        }

        .card, .panel {
            background: white;
            padding: 22px;
            border-radius: 12px;
            box-shadow: 0 2px 9px #0000000d;
        }

        .card h3 {
            color: #68758a;
            font-size: 14px;
            margin-top: 0;
        }

        .number {
            font-size: 30px;
            font-weight: bold;
            color: #244d83;
        }

        .charts {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-bottom: 25px;
        }

        .chart-container { height: 300px; }

        select, button {
            padding: 10px;
            border-radius: 6px;
            border: 1px solid #ccd3df;
            margin: 5px;
        }

        button {
            background: #244d83;
            color: white;
            cursor: pointer;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            background: white;
        }

        th, td {
            padding: 11px;
            border-bottom: 1px solid #e5e9f0;
            text-align: left;
            font-size: 13px;
        }

        th { background: #edf1f7; }

        .table-wrap {
            overflow-x: auto;
            margin-top: 15px;
        }

        @media (max-width: 600px) {
            main { padding: 15px; }
            header { padding: 20px; }
        }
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
            <label for="la">Local Authority (LA):</label>

            <select name="la" id="la">
                <option value="">All Local Authorities</option>

                {% for item in authorities %}
                <option value="{{ item }}"
                    {% if selected_la == item %}selected{% endif %}>
                    {{ item }}
                </option>
                {% endfor %}
            </select>

            <button type="submit">Apply Filter</button>
            <a href="/">Reset</a>
        </form>
    </section>

    <br>

    <section class="cards">

        <div class="card">
            <h3>Total Schools</h3>
            <div class="number">{{ total }}</div>
        </div>

        <div class="card">
            <h3>Open Schools</h3>
            <div class="number">{{ open_count }}</div>
        </div>

        <div class="card">
            <h3>Genuine Closures</h3>
            <div class="number">{{ closed_count }}</div>
        </div>

        <div class="card">
            <h3>Average Absence (%)</h3>
            <div class="number">{{ average_absence }}</div>
        </div>

    </section>

    <section class="charts">

        <div class="panel">
            <h2>School Status Distribution</h2>
            <div class="chart-container">
                <canvas id="statusChart"></canvas>
            </div>
        </div>

        <div class="panel">
            <h2>Absence Rate Distribution</h2>
            <div class="chart-container">
                <canvas id="absenceChart"></canvas>
            </div>
        </div>

    </section>

    <section class="panel">
        <h2>School Records</h2>
        <p>Showing up to 100 records.</p>

        <div class="table-wrap">
            <table>
                <thead>
                    <tr>
                        <th>URN</th>
                        <th>LA</th>
                        <th>School Name</th>
                        <th>Status</th>
                        <th>Genuine Closure</th>
                    </tr>
                </thead>

                <tbody>
                    {% for row in rows %}
                    <tr>
                        <td>{{ row.urn }}</td>
                        <td>{{ row.la }}</td>
                        <td>{{ row.school_name }}</td>
                        <td>{{ row.status }}</td>
                        <td>{{ row.closed }}</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
    </section>

</main>

<script>
    new Chart(document.getElementById("statusChart"), {
        type: "doughnut",
        data: {
            labels: {{ status_labels | tojson }},
            datasets: [{
                label: "Number of schools",
                data: {{ status_values | tojson }}
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false
        }
    });

    new Chart(document.getElementById("absenceChart"), {
        type: "bar",
        data: {
            labels: {{ absence_labels | tojson }},
            datasets: [{
                label: "Number of schools",
                data: {{ absence_values | tojson }}
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: { beginAtZero: true }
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

    authorities = sorted(
        schools["la"].dropna().astype(str).unique().tolist()
    )

    if selected_la:
        schools = schools[
            schools["la"].astype(str) == selected_la
        ]

    total = len(schools)

    open_mask = schools["schstatus"].astype(str).str.strip().eq("Open")

    closed_mask = (
        schools["is_closed"]
        .astype(str)
        .str.lower()
        .eq("true")
    )

    open_count = int(open_mask.sum())
    closed_count = int(closed_mask.sum())

    other_count = total - open_count - closed_count

    status_labels = [
        "Open Schools",
        "Genuine Closures",
        "Other Records"
    ]

    status_values = [
        open_count,
        closed_count,
        other_count
    ]

    filtered_urns = schools["urn"].unique()

    filtered_absence = absence[
        absence["urn"].isin(filtered_urns)
    ]

    average_absence = (
        round(filtered_absence["perctot"].mean(), 2)
        if not filtered_absence.empty else 0
    )

    absence_data = (
        filtered_absence["perctot"]
        .dropna()
        .round()
        .value_counts()
        .sort_index()
    )

    absence_labels = absence_data.index.astype(str).tolist()
    absence_values = absence_data.tolist()

    name_column = next(
        (
            col for col in [
                "establishmentname",
                "schname",
                "schoolname",
                "name"
            ]
            if col in schools.columns
        ),
        None
    )

    rows = []

    for _, row in schools.head(100).iterrows():

        school_name = (
            row[name_column]
            if name_column else "Not available"
        )

        rows.append({
            "urn": row["urn"],
            "la": row["la"],
            "school_name": school_name,
            "status": row["schstatus"],
            "closed": "Yes" if row["is_closed"] else "No"
        })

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
        rows=rows
    )


if __name__ == "__main__":
    app.run(debug=True)
