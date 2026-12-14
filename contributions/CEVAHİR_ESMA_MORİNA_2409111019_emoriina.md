# Member 4
Name: Cevahir Esma Morina
Student ID: 2409111019
GitHub username: emoriina

## Task Management

Added explanatory comments to the existing `tasks.py` module to make task creation, input validation, and task display easier to understand.

### Key Features

- **Task Structure:** Explained how task information is organized using dictionaries.
- **Input Checking:** Documented how the program identifies invalid user inputs.
- **Deadline Validation:** Added comments explaining date format checks and error handling.
- **Task Status:** Explained how priority scores and completion status are processed.
- **Task Display:** Documented how tasks are numbered and displayed.

### Concepts Used

- **Dictionaries:** Storing and accessing task information.
- **Functions:** Understanding reusable parts of the program.
- **Conditional Statements:** Checking different conditions using `if`.
- **Loops:** Processing and displaying tasks.
- **Exception Handling:** Handling invalid inputs with `try` and `except`.
- **Modules:** Understanding functions imported from other Python files.

## What I did

- Added comments to explain important operations in `tasks.py`.
- Documented how task information is stored and accessed.
- Explained input validation for titles, numbers, and dates.
- Added explanations for file checking and priority calculations.
- Documented loops, task numbering, and dictionary access.
- Improved code readability without changing the original functionality.

## How I tested my part

I reviewed the example validation calls included at the end of `tasks.py`, such as `check_date()`, `check_number()` and `check_task()`.

These examples show how the program can respond to different inputs. My work focused on explaining the existing code and documenting its behavior.

## Project3 – Database Application

Contributed to the Flask-based database application by
implementing routes, maintaining consistent decision logic,
and handling invalid task IDs.

### Key Features

- **Flask Routes:** Implemented `/` and `/tasks/<id>` routes.
- **Consistent Decision Logic:** Used the same decision logic
  as `python cli.py check`.
- **Course Information:** Implemented the `/courses` route
  to display each course with its number of tasks.
- **JSON Response:** Returned course information in JSON format.
- **Error Handling:** Ensured that very large task IDs return
  a 404 error instead of a server error.

### Concepts Used

- **Flask:** Creating routes for a web application.
- **Routing:** Handling different URL requests.
- **JSON:** Returning structured data.
- **Error Handling:** Managing invalid task IDs.
- **Shared Logic:** Using the same rules for CLI and browser.

### What I did

- Implemented the `/` and `/tasks/<id>` routes in `app.py`.
- Implemented the `/courses` route.
- Maintained consistent decision logic between CLI and browser.
- Improved error handling for very large task IDs.
- Prepared the presentation slides with Pelin Aslantaş.

### Class Topics

- Week 10, slides 20–21.
- Flask routes.
- One rule for CLI and browser. 

## Project 4 - Data Cleaning

### What I Did

- Analyzed the structure of the raw KS4 dataset.
- Identified inconsistent row lengths.
- Used Pandas to handle missing trailing fields automatically.
- Replaced explicit loops with vectorized Pandas operations.
- Filtered school-level records using rectype.
- Removed 155 aggregate records.
- Preserved 119 school records without reported KS4 results.
- Created a Boolean no_results column.
- Standardized column names to lowercase.
- Validated missing and duplicate URN values.
- Converted school identifiers to integers.
- Implemented optional column selection.
- Created a reusable cleaning function for pipeline integration.
- Exported the structurally cleaned dataset as a CSV file.
- Prepared and updated a detailed data cleaning report.

### Concepts Used

- Pandas DataFrames
- Vectorized operations
- Boolean filtering
- Missing data handling
- Data type conversion
- Data validation
- Modular functions
- CSV file operations

### How I Tested

- Executed the cleaning script in VS Code.
- Verified that the output contains 5,709 rows and 430 columns.
- Checked that all school URNs are unique and non-empty.
- Verified that 119 schools are flagged with no_results.
- Verified optional column selection and automatic retention of no_results.
- Read the exported CSV again and verified its structure and Boolean values.

### Files I Created

- p4/clean_ks4_rows.py
- p4/CLEANING_REPORT_esma.md

### Presentation

- Responsible for preparing the Project 4 presentation
  together with Pelin Aslantaş.

### Result

Successfully completed the KS4 structural cleaning stage
using Pandas library functions without explicit loops.

Preserved valid school records and prepared the dataset
for value cleaning and integration with other datasets.