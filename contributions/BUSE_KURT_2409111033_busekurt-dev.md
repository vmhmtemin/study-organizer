**Member 1**
**Name:** Buse Kurt, **Student ID:** 2409111033, **GitHub username:** busekurt-dev

### Priority
Developed a priority system that organizes study tasks based on difficulty, deadline urgency, and completion status.

**Key Features**
* **Priority Scoring:** Calculates scores using task difficulty and deadline urgency.
* **Deadline Tracking:** Calculates remaining days and identifies overdue tasks.
* **Task Sorting:** Orders pending tasks by priority, followed by overdue and completed tasks.
* **Task Comparison:** Uses deadline proximity to break ties between tasks with equal scores.

**Concepts Used**
* **Dictionaries:** Stores difficulty scores; `DIFFICULTY`
* **Functions:** Divide the logic into reusable parts; `days_left()`, `get_score()`, `is_better()`, and `order_tasks()`
* **Conditional Statements:** `if`, `elif`, and `else`
* **Loops:** `for` loops categorize and compare tasks; a `while` loop builds the priority order.
* **Lists:** Store tasks according to their status; `waiting`, `late`, and `finished`
* **Date Handling:** `datetime.fromisoformat()` and `ZoneInfo("Europe/Istanbul")` calculate the time remaining until deadlines in Istanbul time.
* **Comparison Logic and Manual Sorting:** `is_better()` compares priority scores and deadlines to determine which task comes first.

### Command-Line Interface (CLI)
Developed a command-line interface that allows users to manage study tasks and access study materials through terminal commands.

**Key Features**
* **Task Management:** Supports adding, listing, viewing details, and marking tasks as completed.
* **Argument Handling:** Accepts commands and options such as task titles, deadlines, difficulty levels, and course names.
* **Input Validation:** Checks task information and task numbers before processing commands.
* **Material Access:** Supports importing, listing, and opening study materials.
* **Data Persistence:** Saves task changes and loads existing tasks.

**Concepts Used**
* **Modules and Imports:** Imports functions from `main`, `materials`, `priority`, `storage`, and `tasks`.
* **Functions:** `main()`, `get_task()`, and `add_command()` organize CLI operations.
* **`argparse`:** Defines commands and optional arguments using `ArgumentParser()` and `add_argument()`.
* **Conditional Statements:** `if`, `elif`, and `else`
* **Lists and Dictionaries:** Stores available commands; `COMMANDS`
* **Input Validation:** `check_task()`, `check_number()`, and `check_file()` validate user inputs.
* **File and Data Handling:** Supports data storage and material access; `load_tasks()`, `save_tasks()`, and `open_file()`

### Web Monitoring
Developed and uploaded `web.py`, which reads academic announcements from the web and turns them into study tasks and notifications.

**Key Features**
* **Announcement Reading:** Reads the milestones of this repository from the GitHub REST API with `requests`, and a saved HTML page with Beautiful Soup.
* **HTTP Error Handling:** Uses timeouts; stops on `401/403/404` and the API limit, waits on `429`, and retries timeouts and `5xx` errors.
* **Data Validation:** Checks IDs, titles, links, and deadline formats; rejects records without a deadline instead of guessing.
* **Multi-Page Monitoring:** Reads the API page by page and keeps one record per announcement ID.
* **Change Detection:** Compares each scan with the saved state and finds new announcements, deadline changes, and renamed announcements.
* **Automatic Task Creation:** Converts relevant announcements into study tasks and moves task deadlines.
* **Notifications and Scheduling:** Sends each change once through ntfy and runs scans on a schedule with APScheduler (`watch`).

**Concepts Used**
* **Modules and Imports:** Uses `requests`, `bs4`, `json`, `datetime`, `urllib.parse`, and APScheduler, along with functions from other project modules.
* **Functions:** `fetch()`, `read_page()`, `read_pages()`, `parse_html()`, `clean_record()`, `find_events()`, `send()`, `run_monitor()`, and `run_watch()`
* **Dictionaries and Lists:** Stores and processes announcement records.
* **Loops and Conditional Statements:** Processes pages, checks records, and controls monitoring operations.
* **Exception Handling:** Uses `try` and `except` to handle network, file, and data errors.
* **File and Date Handling:** Saves the state and the log as JSON files and validates deadlines using `datetime.fromisoformat()`.
* **URL Handling:** Builds the query with `urlencode()`, resolves links with `urljoin()`, and checks allowed website addresses.
* **Environment Variables:** Reads `GITHUB_TOKEN`, `STUDY_NTFY_URL`, and `STUDY_NTFY_TOKEN` so that secrets stay out of the code.

### README and Testing
Contributed to preparing parts of the project's README documentation, including project information and usage instructions. Participated in testing the code to verify that the application's features worked as expected, identify potential errors, and observe unexpected behavior. Also supported the improvement of the application by helping identify issues during testing.

## Project 3 – Database Application

### SQLite Storage
Moved the task data from a file to an SQLite database, so courses and tasks are stored in two linked tables.

**Key Features**
* **Database Choice:** SQLite, because StudyCompass is an offline, personal tool: one student, one computer, one write at a time.
* **Two Linked Tables:** `courses` and `tasks`; every task points to a real course through `course_id`.
* **Data Rules in the Database:** `STRICT` types, `PRIMARY KEY`, `UNIQUE` course codes, and `CHECK` rules for difficulty and done.
* **Safe Saving:** All changes are saved in one transaction; if a step fails, `ROLLBACK` keeps the old data.
* **Backup and Other Databases:** `python cli.py backup --file study-backup.db` copies the whole database, and `--db` opens another database file.

**Concepts Used**
* **`sqlite3`:** `connect()`, `execute()`, `fetchone()`, `fetchall()`, and `backup()`
* **SQL:** `CREATE TABLE`, `INSERT`, `UPDATE`, `DELETE`, `SELECT`, and `INNER JOIN` (`SELECT_TASKS`)
* **Keys:** `PRIMARY KEY`, `UNIQUE`, and `FOREIGN KEY` with `PRAGMA foreign_keys = ON`
* **Transactions:** `BEGIN`, `COMMIT`, and `ROLLBACK` in `save_tasks()`
* **Parameter Binding:** All values are passed with `?` placeholders, so input cannot change the SQL.
* **Functions:** `connect()`, `create_tables()`, `course_id()`, `row_to_task()`, `load_tasks()`, `save_tasks()`, and `backup_database()`
* **Class Topics:** Week 9 (SQLite, keys, JOIN, transactions)

### Testing and Fixes
* Tested the whole application with normal and malicious input (SQL text in titles, invalid dates, negative numbers, wrong file names, broken databases).
* Fixed a crash in `export` when the file name belongs to a folder or a non-text file.
* Fixed the web monitor so that the same deadline written in two formats (`Z` and `+00:00`) is not reported as a change.
* Cleaned the repository: removed an extra file and updated `.gitignore` to ignore every database file. 

## Project 4 – Data Cleaning and Pipeline

### My files
- `p4/clean_census.py` (new file): cleans `england_census.csv`
- `p4/clean_pupdest.py` (new file): cleans `england_ks4-pupdest.csv`
- `p4/parquet_write.py`, `p4/parquet_read.py` (new files, bonus): Parquet
- `p4/CLEANING_REPORT_buse.md`: my problems, numbers and decisions
- `p4/CLEANING_REPORT.md`: merged the five members' reports into one report

### My functions
- `clean_census.py`: `clean_census`
- `clean_pupdest.py`: `clean_pupdest`

### Census
**Key Features**
* **Total rows:** removed the 3 national (`NAT`) rows, so no total counts pupils twice.
* **Header typo:** `PNUMUNCLF` does not match the metadata `PNUMUNCFL`; fixed while lower-casing the names.
* **0 vs missing:** `NA` in 2,847 schools (2,421 of them independent schools, which are not asked for this data) became NaN, not 0.
* **Percentages:** `"45.9%"` → 45.9 in 8 columns; counts → `Int64`.
* **0/0:** 62 schools with 0 pupils show 0% girls and 0% boys; the percentages became NaN, the pupil count 0 stays.

### Pupil Destinations
**Key Features**
* **Total rows:** kept `RECTYPE` 1 and 2; 151 LA and national rows removed (the undocumented `SN` code disappears with them).
* **Privacy rule found in the data:** every school with a cohort of 5 or fewer is `SUPP` (91 of 91), proven with `assert`; `SUPP` → NaN, never guessed.
* **`SP` = "between 0% and 0.5%":** set to 0.25, the midpoint (max error 0.25 points), because NaN would hide a known value and 0 would say "nobody".
* **Undocumented `ICLOSE = 2`:** 13 schools; `is_closed` is unknown (NA), no meaning invented.
* **Checks:** destinations ≤ cohort, disadvantaged + other = cohort, percentages recalculated from counts (±0.5), 0–100%.

### Bonus: Parquet
* `parquet_write.py` cleans `england_ks4.csv` with the same two functions as the pipeline (`clean_ks4_rows` → `clean_ks4_values`) and saves it once as Parquet: 11.5 MB → 3.3 MB.
* `parquet_read.py` is a separate script that reads only 7 columns (`columns=`) and only schools with 100+ pupils (`filters=`): about 36–48× faster than reading the CSV (best of 3).

**Concepts Used**
* **pandas:** `read_csv(dtype=str, keep_default_na=False)`, `mask()`, `isin()`, `replace()`, `str.rstrip()`, `to_numeric()`, `astype("Int64")`, `.loc`
* **Parquet:** `to_parquet()`, `read_parquet(columns=, filters=)` with `pyarrow`
* **`assert`:** unique URNs, totals, ranges and the SUPP rule
* **Class Topics:** Week 12 (dtype, 0 vs NaN, `.loc` flags, asserts, Parquet)

### How I tested it
- Ran both functions on the raw 2023/24 files: census (24,444, 23), pupdest (3,983, 81); every `assert` passes.
- Tested on pandas 2.2 and 3.x, alone and inside `pipeline.py`.
- `python p4/parquet_write.py` then `python p4/parquet_read.py`: 7 columns × 4,656 rows, timings best of 3.
- Checked the merged `CLEANING_REPORT.md` numbers against every member's report.
