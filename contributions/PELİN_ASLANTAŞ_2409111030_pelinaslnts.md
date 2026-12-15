# Member 2
Name: Pelin Aslantaş
Student ID:  2409111030
GitHub username: pelinaslnts


## Storage
Developed the data storage module that saves and loads study tasks so that information is kept between sessions.

### Key Features
* **Data Persistence:** Saves task data to a file and loads it again when the program starts.
* **Task Creation:** Builds new task records with a title, course, difficulty, and deadline using `new_task()`.
* **Data Safety:** Checks stored and entered data before it is used by the rest of the application.

### Concepts Used
* **File Handling:** Reads from and writes to a file to store tasks permanently.
* **Dictionaries and Lists:** Represent each task as a dictionary and keep all tasks in a list.
* **Functions:** Split the logic into reusable parts such as `new_task()`, `describe()`, `show_tasks()`, and `show_details()`.s
* **Conditional Statements:** `if`, `elif`, and `else`


## Input Validation and Task Display
Developed the validation functions that make sure user input is correct, and the functions that display tasks in the terminal.

### Key Features
* **Input Validation:** Checks titles, choices, numbers, dates, files, and task numbers before processing.
* **Error Prevention:** Rejects empty, invalid, or out-of-range input to avoid crashes.
* **Task Listing:** Shows all tasks in a readable list using `show_tasks()`.
* **Task Details:** Shows full information about a single task using `show_details()`.
* **Task Description:** Creates a short readable summary of a task using `describe()`.

### Concepts Used
* **Validation Functions:** `check_title()`, `check_choice()`, `check_number()`, `check_date()`, `check_file()`, and `check_task()`
* **Date Handling:** Validates deadline format with `date.fromisoformat()`.
* **Conditional Statements:** `if`, `elif`, and `else`
* **Loops:** `for` loops display tasks one by one.
* **String Formatting:** Formats task information for clear terminal output.
* **Exception Handling:** Catches invalid input (e.g., `ValueError`) instead of crashing.


## README
Contributed to preparing the project's README documentation, including project information, installation, and usage instructions.


## Storage
Developed the data storage module that saves and loads study tasks so that information is kept between sessions.

### Key Features
* **Data Persistence:** Saves task data to a file and loads it again when the program starts.
* **Task Creation:** Builds new task records with a title, course, difficulty, and deadline using `new_task()`.
* **Data Safety:** Checks stored and entered data before it is used by the rest of the application.

### Concepts Used
* **File Handling:** Reads from and writes to a file to store tasks permanently.
* **Dictionaries and Lists:** Represent each task as a dictionary and keep all tasks in a list.
* **Functions:** Split the logic into reusable parts such as `new_task()`, `describe()`, `show_tasks()`, and `show_details()`.
* **Conditional Statements:** `if`, `elif`, and `else`


## Input Validation and Task Display
Developed the validation functions that make sure user input is correct, and the functions that display tasks in the terminal.

### Key Features
* **Input Validation:** Checks titles, choices, numbers, dates, files, and task numbers before processing.
* **Error Prevention:** Rejects empty, invalid, or out-of-range input to avoid crashes.
* **Task Listing:** Shows all tasks in a readable list using `show_tasks()`.
* **Task Details:** Shows full information about a single task using `show_details()`.
* **Task Description:** Creates a short readable summary of a task using `describe()`.

### Concepts Used
* **Validation Functions:** `check_title()`, `check_choice()`, `check_number()`, `check_date()`, `check_file()`, and `check_task()`
* **Date Handling:** Validates deadline format with `date.fromisoformat()`.
* **Conditional Statements:** `if`, `elif`, and `else`
* **Loops:** `for` loops display tasks one by one.
* **String Formatting:** Formats task information for clear terminal output.
* **Exception Handling:** Catches invalid input (e.g., `ValueError`) instead of crashing.


## README
Contributed to preparing the project's README documentation, including project information, installation, and usage instructions.

---
## Project 3 – Database Application

### Key Features

- **Business Rules:** Worked on `task_decision()` to determine task status (Start now, On schedule, Overdue).
- **Database Repository:** Worked with `SqlTasks` in `storage.py` to retrieve tasks and manage database operations.
- **CLI:** Updated task management commands, database selection (`--db`), and error handling.
- **User Management:** Implemented registration, login, password validation, and task management menu in `main.py`.
- **Flask Application:** Developed routes for the home page, task status, and course information in `app.py`.
- **Integration:** Connected the CLI, Flask application, and SQLite database using shared business logic.

### Concepts Used

- **Python:** Functions, modules, loops, and exception handling.
- **SQLite:** Database connections, SQL queries, and repository pattern.
- **Flask:** Routes, URL parameters, and JSON responses.
- **Authentication:** Registration, login, and password hashing.
- **Error Handling:** SQLite errors and invalid input handling.

### Testing and Fixes

- Tested task status and deadline conditions.
- Improved handling of invalid task IDs and database errors.
- Checked Flask routes and database integration.
- Updated contribution documentation and pushed changes to GitHub.

### Class Topics

- **Week 9:** SQLite, keys, JOIN, and transactions.
- **Week 10:** Repository Pattern, business rules, and Flask routes.


# Project 4 – Data Cleaning and Dashboard

## My files

- `p4/clean_school_info.py`: Cleans the England School Information dataset.
- `p4/clean_abs.py`: Cleans the England Absence dataset.
- `p4/dashboard/app.py`: Flask dashboard for interactive data visualization.
- `p4/CLEANING_REPORT_pelin.md`: Documents my cleaning decisions, data quality checks and findings.

## My functions

- `clean_school_info.py`: `clean_school_info()`
- `clean_abs.py`: `clean_abs()`
- `dashboard/app.py`: `load_data()`, `story_chart()`, `dashboard()`

## School Information

### Key Features

- **Total rows:** 25,547 schools retained.
- **Data types:** Standardized column names and data types.
- **Missing values:** Identified and handled empty and missing values.
- **URN:** Converted URN values to integers to ensure consistency when merging datasets.
- **School status:** Examined school status values and distinguished genuine closures from academy conversions and planned closures.
- **Validation:** Checked data consistency and documented unusual values and data quality decisions.

## Absence (ABS)

### Key Features

- **Total rows:** 21,318 records retained.
- **URN:** Standardized URN identifiers for compatibility with the School Information dataset.
- **Percentage values:** Converted absence percentage values into numeric format.
- **Missing values:** Handled missing and inconsistent values.
- **Validation:** Checked URN uniqueness and percentage ranges.
- **Output:** Saved the cleaned dataset as `abs_cleaned.csv`.

## Flask Dashboard

### Key Features

- **KPI Cards:** Displays total schools, open schools, genuine closures and average absence rate.
- **School Status Chart:** Visualizes school status categories.
- **Absence Distribution:** Displays the distribution of school absence rates.
- **Local Authority Filter:** Allows users to filter schools by Local Authority.
- **Reset Option:** Allows users to return to the full dataset.
- **School Records:** Displays school URNs, names, Local Authorities and status information.
- **Attendance and KS4 Outcomes:** Includes a hexbin visualization to explore the relationship between absence rates and Attainment 8 scores.

## Concepts Used

- **Pandas:** `read_csv()`, `to_numeric()`, `dropna()`, `replace()`, `astype()`, filtering and data validation.
- **Data Cleaning:** Missing values, inconsistent values, data type conversion and duplicate checks.
- **Flask:** Routes, request handling and `render_template_string()`.
- **Data Visualization:** Chart.js and Matplotlib.
- **SQLite:** Database integration for dashboard data access.

## How I tested it

- Ran both cleaning functions on the raw datasets.
- Verified the cleaned School Information dataset: 25,547 rows × 25 columns.
- Verified the cleaned ABS dataset: 21,318 rows × 5 columns.
- Checked that both cleaned CSV files were saved in `data/processed/`.
- Started the Flask application locally and tested the dashboard in the browser.
- Tested the Local Authority filter and Reset option.
- Checked KPI values and school status visualizations.
