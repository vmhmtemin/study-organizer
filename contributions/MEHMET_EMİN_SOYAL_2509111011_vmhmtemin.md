# Member 5
Name: Mehmet Emin Soyal
Student ID: 2509111011
GitHub username: vmhmtemin

## My files
- `accounts.py` (new file): password hashing and password checks
- `main.py`: connected the hashing to `register()` and `login()`
- `materials.py`: bug fixes and comments
- `cli.py`: bug fixes, login for `python cli.py menu`
- `README.md`, `.gitignore`

## My functions
- `accounts.py`: `simple_hash`, `hash_password`, `check_password`
- `main.py`: hashing inside `register()` and `login()`
- `materials.py`: `open_file` (restored), the checks inside `import_files`

## What I did
- Created the GitHub repository and invited the group members.
- **Password hashing:** at first the login compared plain-text passwords from `users.txt`, so anyone who opened the file could read every password. I wrote `simple_hash()`, which turns a text into a number: it starts from 7 and, for every character, multiplies by 31 and adds `ord(character)`, then takes `% 1000000007` so the number stays in a fixed range.
- **Salt:** `hash_password()` puts the username in front of the password before hashing. Two users with the same password now get different hashes.
- **Password rules:** `check_password()` refuses passwords shorter than 8 characters or without both letters and numbers.
- **Login:** `register()` now saves `username|hash` instead of the password, and `login()` hashes the typed password and compares the two hashes.
- **Git:** fixed `.gitignore` so `users.txt` and `.DS_Store` are not uploaded, and removed them from the repository.
- **Bug fixes:** restored `open_file` (the menu could not start), fixed a duplicate `--number` argument (every CLI command crashed), and fixed a typo in `import_files` (importing any file crashed).
- `python cli.py menu` now asks for a login, like `main.py`.
- Added comments to `materials.py` and updated the README (login, passwords, files, things not from the slides).

## Class topics I used
- **Strings and loops:** `for character in text` to go through every character of the password
- **Arithmetic operators:** `*`, `+` and `%` in the hash formula
- **Type conversion:** `str(hash_password(...))`, because `users.txt` is read as text and the hash is a number
- **Functions and return values:** every check returns a warning text, or `""` when the input is fine
- **Conditionals and booleans:** `has_letter` / `has_digit` flags with `not` and `or`
- **String methods:** `lower()`, `strip()`
- **Modules and imports:** `from accounts import check_password, hash_password`
- **`if __name__ == "__main__":`** for quick tests
- **Not from the slides:** `ord()` (character → number), `isalpha()` / `isdigit()` (letter / digit check)

## Problems I had and how I fixed them
- **The hash could be reversed:** with short passwords the modulo does nothing, so the number can be split back into characters ("asd" → 305419 → 97, 115, 100). I added the username as a salt and a minimum password length. I wrote the remaining limitation in the README.
- **`users.txt` was still uploaded:** `.gitignore` had `users.txt/`; the `/` at the end means "folder", so the file was not ignored. I removed the `/` and ran `git rm --cached users.txt`.
- **Login always failed after hashing:** `load_users()` reads the hash as text (`"895676405"`) but `hash_password()` returns a number. I converted the number with `str()` before comparing.
- **`ImportError: cannot import name 'open_file'`:** a new version of `materials.py` had replaced `open_file` with `show_file`, but `main.py` still used `open_file`. I added `open_file` back and kept `show_file` for the CLI.
- **`argparse.ArgumentError: conflicting option string: --number`:** `--number` was added twice in `cli.py`. I kept only one.
- **`AttributeError: ... no attribute 'istifle'`:** a typo in `import_files`. I replaced it with `os.path.islink` (skip symbolic links) and `os.path.isfile` (skip folders).

## How I tested my part
- `python accounts.py`: checked the example hashes ("asd" → 305419) against a hand calculation.
- Sign up with `123` → "Password must be at least 8 characters".
- Sign up with a valid password → `users.txt` contains `username|number`, not the password.
- Same username again → "This username already exists".
- Correct password → login successful; wrong password → "Attempts remaining: 3".
- Empty line in `users.txt` → login still works, no crash.
- `python cli.py menu` → asks for a login.
- Put a `.pdf`, an `.exe` and a file with `;` in its name into `inbox/` and ran `python cli.py import` → only the `.pdf` is imported, the other two are skipped.

## Project 3 – Database Application

### My files
- `notify.py` (new file): notification channels with an abstract class
- `gui.py` (new file): desktop window
- `priority.py`: sorting strategies; `tasks.py`: report writer; `cli.py`: `--sort` and `export`; `app.py`: `/urgent`
- `cli.py`: `is_old_report`, `PROJECT_FILES` (safe export)
- `README.md`, `.gitignore`

### My functions
- `notify.py`: `Notice`, `TerminalNotice`, `NtfyNotice`, `pick_notice`
- `priority.py`: `deadline_first`, `SORTS`, the `better` parameter of `order_tasks`
- `tasks.py`: `write_report`; `cli.py`: `export_command`, `--sort` in `list_command`
- `app.py`: `urgent` (`/urgent` route); `gui.py`: `TaskWindow` (`refresh`, `on_select`)

### Week 10 Extras
Added the Week 10 class topics on top of the database application, so the same business rule can be reached from three interfaces.

**Key Features**
* **Notification Channels (abstraction):** `send()` in `web.py` used an `if` to choose between the terminal and ntfy. I moved this into `notify.py`: `Notice(ABC)` declares `send(title, body)` with `@abstractmethod` and gives a shared `clean()` helper. `TerminalNotice` and `NtfyNotice` each implement `send()` and always return a result text, so a new channel only needs a new subclass.
* **Sorting Rules (strategy):** `order_tasks(tasks, better)` receives the sorting rule as a function, like `total(subtotal, shipping)` on the slide. `is_better` (score first) is the default and `deadline_first` is the second rule; `python cli.py list --sort deadline` picks it from the `SORTS` dictionary.
* **Report (duck typing):** `write_report(stream, tasks)` only calls `stream.write()`. `python cli.py export` passes `sys.stdout`, `export --file report.txt` passes an open file, and the test in `tasks.py` passes a `StringIO`.
* **Desktop Window:** `gui.py` is the third entry point. Clicking a task calls the `on_select` event handler, which calls the same `task_decision()` as `python cli.py check` and the `/tasks/<id>` route.
* **Web Browser:** added the `/urgent` route, the browser version of `python cli.py urgent`.

**Concepts Used**
* **Abstract classes:** `ABC`, `@abstractmethod`, inheritance and overriding `send()`
* **Functions as arguments:** `better=is_better`, the `SORTS` dictionary of functions
* **Duck typing:** any object with `write()`; `sys.stdout`, an open file and `StringIO`
* **Event handlers:** `tkinter` `Listbox.bind("<<ListboxSelect>>", ...)`
* **Flask routes:** `@app.get("/urgent")`, the same database and business rule as the CLI
* **Class Topics:** Week 10 (abstraction, strategy, duck typing, CLI / GUI / web browser entry points)

### Safe Export
* `export` never writes over `users.txt`, `reminded.txt` or `requirements.txt`, because that would delete every account or break the reminders.
* An existing `.txt` file is only replaced if it is an earlier report (its first line is `STUDYCOMPASS REPORT`); any other file is refused, so no data is overwritten.
* Added `report.txt` to `.gitignore`, so a report does not end up in the repository.

### README and Presentation
* Updated the README to match the SQLite code: `study.db` instead of `tasks.txt`, the `courses` and `tasks` tables, the task decision table, every CLI command (`check`, `course`, `courses`, `search`, `urgent`, `backup`, `export`, `--sort`, `--db`), the web addresses, the desktop window and the Python 3.12 requirement.
* Changed the install line to `python -m pip install -r requirements.txt`, because `pip` alone is not found on some Windows computers.
* Prepared the slides for the Week 10 extras (abstraction, strategy and duck typing, desktop window), with code from the project and real terminal, browser and window output.

### How I tested it
- `python notify.py`: one loop sends through two channels; `Notice()` raises `TypeError`.
- `python priority.py`: the same two tasks come out in a different order with `deadline_first`.
- `python cli.py list --sort deadline` and `--sort xyz` (error message); `export` and `export --file report.txt`; `export --file a/b.txt` is refused; `export --file users.txt`, `reminded.txt` or `requirements.txt` is refused; an existing `notes.txt` is refused, an earlier `report.txt` is replaced.
- `STUDY_NTFY_URL` set to an address that does not answer → "FAILED: could not reach the notification service".
- `python app.py` → `/urgent` lists the nearest open tasks with their decisions.
- `python gui.py` → clicking a task shows the same decision as `python cli.py check --id <id>`.

## Project 4 – Data Cleaning and Pipeline

### My files
- `p4/merge_tables.py` (new file): joins the five cleaned tables on `urn`
- `p4/pipeline.py` (new file): runs all cleaning steps, the merge and the SQLite export with one command
- `p4/pipeline_page.py`, `p4/pipeline_ui.py` (new files, bonus): web interface for the pipeline and the data
- `p4/PIPELINE_REPORT_mehmet.md` and section 7 of `p4/CLEANING_REPORT.md`: my decisions, coverage and checks
- `requirements.txt` (`pandas`, `pyarrow`, `matplotlib`), `.gitignore` (`data/`, `.venv/`), the Project 4 part of `README.md`

### My functions
- `merge_tables.py`: `merge_schools`
- `pipeline.py`: `add_step`, `raw_rows`, `clean_all`, `save_to_sqlite`, `run`
- `pipeline_page.py`: `overview`, `run_page`, `start_run`, `run_status`, `tables`, `table`, `schools`, `school`, `checks`, `download`
- `pipeline_ui.py`: `layout`, `header`, `link_with`, `cell`

### Merge
**Key Features**
* **Base table:** `school_information` lists every school once (25,547), so the other four tables are joined to it with `how="left"`; no school is lost because one file has no row for it.
* **`validate="one_to_one"`:** a repeated URN on either side raises `MergeError` instead of copying rows.
* **`indicator`:** turned into `in_census`, `in_abs`, `in_ks4`, `in_pupdest` (True/False), so "no data" is never read as 0.
* **Coverage found in the data:** 716 census rows and 2 absence rows are not in `school_information`. The reason: that file does not list nurseries (381) or alternative provision schools (333). They stay in their own SQLite tables.
* **Name clashes:** identity columns (`schname`, `town`, `la`, …) are kept only from the base, so pandas never makes `schname_x` / `schname_y`.
* **KS4:** 5 measures (`tpup`, `att8scr`, `p8mea`, `ptl2basics_94`, `ptfsm6cla1a`) join the merged table; `no_results` keeps three states (with results 5,590 / without results 119 / not a KS4 school).

### SQLite and Pipeline
**Key Features**
* **One command:** `python p4/pipeline.py` runs the 6 cleaning functions in order (Esma's `clean_ks4_rows` → Efe's `clean_ks4_values`), the merge and the export.
* **Integration:** found and reported that the KS4 values step did not work on the cleaned rows (`urn` is int, `no_results` is True/False); after Efe's fix it is called directly. If a step ever fails, the pipeline reports it instead of stopping.
* **SQLite:** every cleaned table and the merged `schools` table (25,547 × 131) in one file with `to_sql()`; a `UNIQUE INDEX` on `urn` lets the database refuse a repeated school.
* **Read back:** row counts and `INNER JOIN` counts in SQL must equal the pandas numbers.
* **Report:** rows in, rows out and time of every step in `pipeline_report.json`.

**Concepts Used**
* **pandas:** `merge(on, how, validate, indicator)`, `isin()`, `eq()`, `drop()`, `pop()`, `to_sql()`, `read_csv(usecols=)`
* **SQLite:** `CREATE UNIQUE INDEX`, `SELECT COUNT(*)`, `INNER JOIN`, `?` parameters
* **`assert`:** row counts, unique URNs, column clashes, subset checks, SQL vs pandas
* **Class Topics:** Week 9 (SQLite), Week 12 (merge, `validate`, `indicator`, asserts)

### Bonus: Web Interface
* `python p4/pipeline_page.py` → `http://127.0.0.1:5001/pipeline`: a Flask app with a side menu.
* **Overview:** the pipeline as a flow (raw CSV → cleaned → merge → SQLite) and the merge coverage of every table.
* **Run:** starts the pipeline in a background thread; every step turns green as it finishes. A lock allows one run at a time.
* **Tables:** pages, sorts and searches every SQLite table (`LIMIT ? OFFSET ?`, `ORDER BY`, `LIKE ?`).
* **Schools:** finds a school by name, town or URN; its profile is grouped by source table.
* **Safety:** the database is opened read-only; only known table and column names are accepted; values are `?` parameters.

### How I tested it
- `python p4/merge_tables.py`: three small tables; the URN outside the base is counted, a repeated URN is refused by `validate`.
- `python p4/pipeline.py` on the raw 2023/24 files, on pandas 2.3 and 3.x: 25,547 schools, 131 columns, every `assert` passes.
- KS4 values: 789,623 codes → NaN, 362,958 percentages → numbers; the merged averages (Attainment 8 39.51, Progress 8 −0.195) are the same as with my own conversion before.
- SQLite: 6 tables; inserting a school with an existing URN → `UNIQUE constraint failed`.
- Web interface: every page answers 200; unknown table names (`users`, `x;drop`) → 404; URN `abc` → 400; a run from the browser rebuilds the database.
- Pelin's dashboard runs on the database the pipeline writes.
