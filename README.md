# StudyCompass – Study Organizer
A command-line study management application designed to help students organize academic tasks, prioritize deadlines, and manage study materials efficiently.

## Project Overview
Students often need to manage multiple assignments, exams, deadlines, and course materials simultaneously. StudyCompass is a Python-based command-line application that brings these academic responsibilities together in one organized system. The application allows users to create accounts, manage academic tasks, calculate task priorities automatically, track deadlines, organize study materials by course, and monitor academic announcements through its Web Monitoring system.

## Problems
Students often struggle to manage multiple assignments, exams, and deadlines while keeping their course materials organized. Tracking different tasks manually can lead to missed deadlines, poor time management, and difficulty identifying which tasks require immediate attention. Additionally, study materials stored in different locations can make it harder to maintain an organized study routine and quickly access the required resources. Students may also miss important academic announcements and deadline changes when following multiple sources manually.

## Solutions
StudyCompass addresses these challenges by providing a centralized command-line study management system. It allows students to create and track academic tasks, automatically calculate priorities based on task difficulty and deadline urgency, and organize study materials into course-specific folders.

Its Web Monitoring feature processes academic announcements, detects deadline changes, and creates study tasks from relevant updates. By combining task management, deadline tracking, material organization, and announcement monitoring, StudyCompass helps students manage their academic responsibilities more efficiently.

## Key Features

### 1. Task Management
* Add tasks with a title, course, deadline, and difficulty level.
* View all tasks in an organized list.
* Display detailed information about individual tasks.
* Mark completed tasks as done.
* Delete tasks when they are no longer needed.
* Filter tasks by course and show only unfinished tasks.
* Search tasks by title.
* Show the open tasks with the nearest deadlines.
* Sort the list by priority score or by deadline (`list --sort`).
* Write a text report of all tasks to the screen or to a file (`export`).
* Get a clear decision for each task (start now, on schedule, overdue, done).
* Store all tasks in an SQLite database and back it up to a separate file.

### 2. Priority Calculation
* Automatically calculate task priority scores.
* Consider both task difficulty and deadline urgency.
* Sort tasks from highest to lowest priority.
* Display overdue tasks with an `OVERDUE` label.

### 3. Deadline Tracking
* Calculate the remaining days until each deadline.
* Identify approaching deadlines.
* Automatically detect overdue tasks.

### 4. Study Material Organization
* Import files through the `inbox/` folder.
* Organize materials into course-specific folders.
* Support different file types, including documents, images, presentations, and audio files.
* View imported materials.
* Connect study files to tasks where supported.

### 5. User Authentication
* Create a user account through the sign-up system.
* Log in using a username and password.
* Validate account information.
* Limit login attempts.

### 6. Web Monitoring
* Read academic announcements from the GitHub REST API (the milestones of this repository) with `requests`.
* Parse an HTML announcement page with Beautiful Soup (`--source html`).
* Handle HTTP failures: timeouts, `401/403` and API limit (stop), `429` (wait), `5xx` (retry up to 3 times).
* Read the API page by page (maximum five pages) and keep one record per announcement ID.
* Validate every record: ID, cleaned title, allowed https link and a deadline with a UTC offset.
* Compare each scan with the saved state and detect new announcements and deadline changes.
* Create study tasks and move task deadlines automatically.
* Send a push notification once per change (ntfy) and retry failed notifications on the next scan.
* Notification channels share one abstract `Notice` class, so a new channel needs no change in the monitor.
* Run scans on a schedule (`watch`) and keep a log of every scan.

### 7. Web Interface
* A small Flask app (`app.py`) shows the same task decisions, course lists and nearest deadlines in the browser.
* The browser and the command line use the same business rule and the same database.

### 8. Desktop Window
* A tkinter window (`gui.py`) lists the tasks; clicking a task shows its decision.
* The window is a third entry point to the same business rule.

## Technologies Used
* Python 3.12 or newer
* Object-Oriented Programming concepts
* Argparse
* File Handling
* SQLite (`sqlite3`)
* JSON Processing
* Date and Time Operations (`datetime`, `zoneinfo`)
* URL Parsing (`urllib.parse`)
* HTTP requests (`requests`)
* HTML parsing (Beautiful Soup)
* Scheduling (APScheduler)
* Push notifications (ntfy)
* Web framework (Flask)
* Desktop GUI (tkinter)
* Abstract classes (`abc`), strategy functions and duck typing
* Data cleaning and merging (pandas), Parquet (pyarrow), charts (matplotlib) – Project 4

## Project Structure

| **File / Folder** | **Description**                                                                                     |
| ----------------- | --------------------------------------------------------------------------------------------------- |
| `main.py`         | Main menu, sign-up, and login operations                                                            |
| `cli.py`          | Command-line interface and command management                                                       |
| `accounts.py`     | User authentication and password handling                                                           |
| `tasks.py`        | Task creation, validation, display and the task decision rule                                       |
| `priority.py`     | Priority score calculation, reminders and task sorting                                              |
| `materials.py`    | Study material importing and organization                                                           |
| `storage.py`      | SQLite database: tables, saving, loading, filtering, search and backup                              |
| `web.py`          | Web monitoring: HTTP/JSON/HTML reading, validation, change detection, tasks, notifications and scheduling |
| `notify.py`       | Notification channels: abstract `Notice` class, `TerminalNotice` and `NtfyNotice`                   |
| `app.py`          | Flask web interface for task decisions, courses and nearest deadlines                               |
| `gui.py`          | tkinter desktop window: click a task to see its decision                                            |
| `p4/`             | Project 4: school data cleaning, merge, SQLite, dashboard and pipeline interface (see below)        |
| `requirements.txt` | Libraries to install                                                                               |
| `contributions/`  | Individual group member contributions                                                               |

The following folders and files are used by the application:

* `inbox/` – Files waiting to be imported.
* `materials/` – Imported study materials organized by course.
* `study.db` – SQLite database with the `courses` and `tasks` tables.
* `users.txt` – User accounts (username and password hash).
* `reminded.txt` – Tasks that were already reminded, so the same reminder is not repeated.
* `monitor_state.json` – Announcements seen in the last successful scan.
* `monitor_log.json` – Result of every scan (time, pages, valid/rejected records, notifications).

## How to Use

### Installation
Python 3.12 or newer is required.
```bash
python -m pip install -r requirements.txt
```

### Starting the Application
```bash
python main.py
```
On the first run, create an account using the Sign Up option. Then log in to access the main menu.

### Command-Line Operations
You can also use individual commands through `cli.py`.

| **Command** | **Description**                                       |
| ----------- | ----------------------------------------------------- |
| `add`       | Add a new task                                        |
| `list`      | Display tasks sorted by priority (`--course`, `--pending` to filter, `--sort score` or `--sort deadline`) |
| `details`   | View task details                                     |
| `done`      | Mark a task as completed                              |
| `delete`    | Delete a task                                         |
| `open`      | Access associated file information                    |
| `check`     | Show the decision for one task (`--id`)               |
| `course`    | Show one course and all of its tasks                  |
| `courses`   | Show every course with its number of tasks            |
| `search`    | Find tasks whose title contains the given words       |
| `urgent`    | Show the 3 open tasks with the nearest deadlines      |
| `backup`    | Copy the whole database into another `.db` file       |
| `export`    | Write a task report to the screen, or to a `.txt` file with `--file` (an existing file is only replaced if it is an earlier report) |
| `import`    | Import study materials                                |
| `materials` | Display imported materials                            |
| `remind`    | Show reminders for tasks due within 3 days            |
| `monitor`   | Scan academic announcements once and update study tasks |
| `watch`     | Scan announcements on a schedule (`--every` minutes)  |
| `menu`      | Open the application menu                             |

### Example Commands
Add a task:
```bash
python cli.py add --title Lab 2 --course python --deadline 2026-12-18 --difficulty hard
```

Display tasks:
```bash
python cli.py list
```

View task details:
```bash
python cli.py details --number 1
```

Mark a task as completed:
```bash
python cli.py done --number 1
```

Delete a task:
```bash
python cli.py delete --number 1
```

Filter, search and check tasks:
```bash
python cli.py list --course python --pending
python cli.py search --title lab
python cli.py urgent
python cli.py check --id 1
python cli.py course --course python
python cli.py courses
```

Back up the database or use another database file:
```bash
python cli.py backup --file study-backup.db
python cli.py --db demo.db list
```

Sort by deadline and write a report:
```bash
python cli.py list --sort deadline
python cli.py export
python cli.py export --file report.txt
```

`--number` is the position of a task in `list`; `--id` is the task's id in the database.

## Task Priority System
StudyCompass calculates task priorities using difficulty and deadline urgency.

**Difficulty Points:**
| **Difficulty** | **Points** |
| -------------- | ---------- |
| Easy           | 1          |
| Medium         | 3          |
| Hard           | 5          |

**Deadline Urgency:**
| **Days Remaining** | **Urgency** |
| ------------------ | ----------- |
| 0–1 days           | 5           |
| 2–3 days           | 4           |
| 4–7 days           | 3           |
| 8–14 days          | 2           |
| More than 14 days  | 1           |

**Priority Formula:**
`Priority Score = Difficulty Points + (Urgency × 2)`
Tasks with higher scores appear first. Overdue tasks are identified separately.

**Task Decision:**
Each task also gets one decision, used by `check`, by `add` and by the web interface:

| **Situation** | **Decision** |
| ------------- | ------------ |
| No task with this id | Check task number |
| Task is done | Done: nothing to do |
| Deadline has passed | Overdue: ask for an extension |
| Deadline is within 3 days | Start now |
| Otherwise | On schedule |

When a new task needs to be started now or is already overdue, `add` prints an alert and the next step.

**Sorting Strategies:**
`order_tasks(tasks, better)` receives the sorting rule as a function (the Strategy pattern). The default is `is_better`; another rule can be passed without changing `order_tasks`.

| **`--sort`** | **Strategy** | **Rule** |
| ------------ | ------------ | -------- |
| `score` (default) | `is_better` | Higher priority score first, then the nearer deadline |
| `deadline` | `deadline_first` | Nearer deadline first, then the higher priority score |

Overdue tasks and done tasks always come after the open tasks.

**Report (duck typing):**
`write_report(stream, tasks)` only calls `stream.write(text)`. `export` passes `sys.stdout` (the screen) or an open text file, and the test in `tasks.py` passes a `StringIO`. The function works with all three without checking which one it got.

## Data Storage
Tasks and courses are stored in a local SQLite database (`study.db`). StudyCompass is a personal, offline tool, so a database file is enough and no server is needed.

| **Table** | **Fields** |
| --------- | ---------- |
| `courses` | `id`, `code`, `name` |
| `tasks`   | `id`, `title`, `course_id` → `courses.id`, `deadline`, `difficulty`, `done`, `file` |

* Tables use `STRICT` types and `CHECK` rules (difficulty must be easy/medium/hard, done must be 0/1).
* Foreign keys are switched on, so every task must belong to an existing course.
* Saving runs as one transaction: if a step fails, `ROLLBACK` keeps the old data.
* All values are passed with `?` placeholders.

## Study Material Management
Study materials can be imported by placing files inside the `inbox/` folder.
Run:
```bash
python cli.py import
```
Imported files are organized into course folders:
```text
materials/
    python/
    dsa/
    diffeq/
    unsorted/
```
To display imported materials:
```bash
python cli.py materials
```

## Web Interface
`app.py` serves the same data in the browser with Flask:
```bash
python app.py
```

| **Address** | **Result** |
| ----------- | ---------- |
| `http://127.0.0.1:5000/` | Start page |
| `/tasks/<id>` | The decision for one task |
| `/courses` | Every course with its number of tasks (JSON) |
| `/courses/<code>` | One course and its tasks with their decisions (JSON) |
| `/urgent` | The 3 open tasks with the nearest deadlines and their decisions (JSON) |

The app runs only on your own computer.

## Desktop Window
```bash
python gui.py
```
The window lists every task. Clicking a task calls its event handler, which asks `task_decision()` for the decision and shows it under the list. **Refresh** reads the database again, so tasks added from the command line appear too. tkinter comes with Python (on macOS with Homebrew Python, install it with `brew install python-tk`).

**One rule, three entry points:**
| **Interface** | **User action** | **Python entry point** |
| ------------- | --------------- | ---------------------- |
| CLI | `python cli.py check --id 1` | argparse receives 1 |
| Web browser | Open `/tasks/1` | The Flask route receives 1 |
| Desktop window | Click task 1 in the list | The event handler receives its id |

All three call the same `task_decision()` with the same SQLite database, so the rule is changed in one place only.

## Web Monitoring
The Web Monitoring module (`web.py`) follows four steps: **Acquire → Structure → Compare → Act**.

**1. Acquire.** Announcements are the **milestones** of this repository. GitHub publishes them through its documented REST API, so no extra files are needed and we only read data we are allowed to read:

```text
GET https://api.github.com/repos/vmhmtemin/study-organizer/milestones?state=open&per_page=10&page=1
```

The query is built with `urlencode()`. Each milestone gives the fields we need:

| **API field** | **Our field** |
| ------------- | ------------- |
| `number`      | `id`          |
| `title`       | `title`       |
| `html_url`    | `url`         |
| `due_on`      | `deadline` (UTC) |

To publish a new announcement, open **Issues → Milestones → New milestone** in the repository, write a title that contains a course keyword (for example *Python Lab 3*) and choose a due date.

| **Source** | **How it is read** |
| ---------- | ------------------ |
| `api` (default) | `requests.get()` + `json.loads()` on the GitHub API |
| `sample` | Saved API response, no network |
| `html` | Saved HTML page, parsed with Beautiful Soup CSS selectors |
| a `.json` or `.html` file | Your own saved source |

Every request has a 5-second timeout. HTTP failures get different responses:

| **Response** | **What the monitor does** |
| ------------ | ------------------------- |
| `200` | Parse the data |
| `401` / `403` | Stop: access is denied |
| `403` with no requests left | Stop: the API limit is reached, try later |
| `404` | Stop: the page does not exist |
| `429` | Wait (`Retry-After`) and try again |
| Timeout / `5xx` | Retry, at most 3 attempts (waits of 1 s and 2 s) |

Without a token GitHub allows 60 requests per hour. To get more, set a personal access token in `GITHUB_TOKEN` (it is read from the environment, never written in the code).

A failed scan never replaces the saved state with "no announcements". An empty `items` list is valid and means there are no current announcements.

**2. Structure.** Records are validated before they are used: the ID must not be empty, titles are cleaned (`strip`, `split`, `join`, Unicode NFC), links are resolved with `urljoin()` and must point to this repository over https, and deadlines need an explicit UTC offset. A milestone without a due date is rejected as unknown, never guessed. A full API page means another page may follow (maximum five pages, repeated pages are detected) and each ID is kept once. If the HTML page no longer contains `main#events`, the scan stops with a "page structure changed" error.

**3. Compare.** The current scan is compared with `monitor_state.json`:

| **Comparison** | **Event** |
| -------------- | --------- |
| ID not seen before | New announcement → a task is created if the course matches |
| Same ID, different deadline | Deadline changed → the task deadline is moved |
| Same ID, different title | Renamed → the task title is updated (no alert, no duplicate task) |
| Same ID, same deadline | No event (no repeated alert) |

**4. Act.** Each event becomes a message with the title, course, deadline in Istanbul time and the link. If `STUDY_NTFY_URL` is set, the message is published to that ntfy topic; otherwise it is only shown in the terminal. The channel is chosen in `notify.py`: both `NtfyNotice` and `TerminalNotice` inherit from the abstract `Notice` class and implement `send(title, body)`, which always returns a result text. `Notice()` itself cannot be created, and a new channel (for example e-mail) only needs a new subclass. A message is sent only once, and a failed notification is retried on the next scan. Every scan is written to `monitor_log.json`.

### Running Web Monitoring
```bash
python cli.py monitor                    # GitHub API
python cli.py monitor --source sample    # saved API response (offline)
python cli.py monitor --source html      # saved HTML page (offline)
python cli.py watch --every 60           # scan every 60 minutes, Ctrl+C to stop
```
`watch` uses APScheduler: only one scan runs at a time, and missed scans are combined into one fresh scan.

### Push Notifications (optional)
Install the ntfy app, subscribe to a topic name that is hard to guess, then set the topic address before running the monitor:
```bash
set STUDY_NTFY_URL=https://ntfy.sh/your-topic-name        # Windows
export STUDY_NTFY_URL=https://ntfy.sh/your-topic-name     # macOS / Linux
```
For a protected topic, also set `STUDY_NTFY_TOKEN`. Secrets are read from environment variables and are never written in the code.

## User Authentication
Users can create accounts and log in through the application menu.
Account features include:
* Username validation.
* Unique username checking.
* Password validation.
* Limited login attempts.
* Password hashing.
The application stores password hashes rather than plain-text passwords.

## Project 4 – School Data Pipeline
The Project 4 part of the repository cleans real, messy public data and turns it into one database:
the 2023/24 school performance tables of England (Department for Education), five CSV files with one row per school.

**Pipeline:** raw CSV → one cleaning function per file → merge on the school ID `urn` → SQLite (`schools.db`) → web pages.

### Data
The raw files are not in the repository (`data/` is in `.gitignore`). Put the five CSV files in a `data/` folder in the repository root:

| File | Content |
| ---- | ------- |
| `england_school_information.csv` | Every school once: name, address, type, status, open/close dates |
| `england_census.csv` | Pupil numbers |
| `england_abs.csv` | Absence |
| `england_ks4.csv` | KS4 (GCSE) results, 429 columns |
| `england_ks4-pupdest.csv` | Pupil destinations after KS4 |

Source: [DfE, Historic accountability data, 2023-24](https://explore-education-statistics.service.gov.uk/find-statistics/historic-accountability-data/2025/explore).

### Running
On macOS with Homebrew Python, install the libraries in a virtual environment:
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```
Then, from the repository root:
```bash
python p4/pipeline.py             # clean -> merge -> SQLite -> report
python p4/dashboard/app.py        # dashboard: http://127.0.0.1:5000
python p4/pipeline_page.py        # bonus, pipeline interface: http://127.0.0.1:5001/pipeline
python p4/parquet_write.py        # bonus, Parquet (then python p4/parquet_read.py)
```
`pipeline.py` must run first: the dashboard and the pipeline interface read the database it writes.

### Pipeline steps
| Step | File | Function | Rows in | Rows out |
| ---- | ---- | -------- | ------: | -------: |
| School information | `p4/clean_school_info.py` | `clean_school_info()` | 25,547 | 25,547 |
| Census | `p4/clean_census.py` | `clean_census()` | 24,447 | 24,444 |
| Absence | `p4/clean_abs.py` | `clean_abs()` | 21,321 | 21,318 |
| KS4 rows | `p4/clean_ks4_rows.py` | `clean_ks4_rows()` | 5,864 | 5,709 |
| KS4 values | `p4/clean_ks4_values.py` | `clean_ks4_values()` | 5,709 | 5,709 |
| Pupil destinations | `p4/clean_pupdest.py` | `clean_pupdest()` | 4,134 | 3,983 |
| Merge | `p4/merge_tables.py` | `merge_schools()` | 5 tables | 25,547 schools × 131 columns |
| SQLite | `p4/pipeline.py` | `save_to_sqlite()` | | 6 tables |

Rules shared by every cleaning function: column names in lower case, `urn` as a unique integer, codes such as `SUPP`, `NE`, `NP` and `NA` become missing values (never 0), and every function checks its result with `assert`.

**Merge:** `school_information` is the base, because it lists every school once. The other tables are joined with `how="left"`, `validate="one_to_one"` and `indicator` (`in_census`, `in_abs`, `in_ks4`, `in_pupdest`). 716 census rows and 2 absence rows have no match: the school information file does not list nurseries or alternative provision schools. They stay in their own tables.

Every problem, number and decision is in [`p4/CLEANING_REPORT.md`](p4/CLEANING_REPORT.md).

### Output
* `data/processed/schools.db` – SQLite: `school_info`, `census`, `abs`, `ks4`, `pupdest` (cleaned) and `schools` (merged), each with a unique index on `urn`.
* `data/processed/schools.csv` – the merged table.
* `data/processed/pipeline_report.json` – rows in, rows out and time of every step.

### Web pages
* **Dashboard** (`p4/dashboard/app.py`): filter by local authority, school status counts, an absence chart and absence vs Attainment 8.
* **Pipeline interface** (bonus, `p4/pipeline_page.py`): the pipeline as a flow, a **Run** button that shows every step finishing, every SQLite table with paging, sorting and search, school search with a profile grouped by source table, and the list of checks.
* **Parquet** (bonus, `p4/parquet_write.py`, `p4/parquet_read.py`): the cleaned KS4 table as Parquet (11.5 MB → 3.3 MB); reading 7 columns with a filter is about 36–48× faster than reading the CSV.
