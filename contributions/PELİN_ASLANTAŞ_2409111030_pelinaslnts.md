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

- **tasks.py – Business Rules:** Worked on the `task_decision()` function, which evaluates task deadlines and determines whether a task should be started now, is on schedule, or is overdue. Helped implement the decision-making logic used by both the command-line interface and the web application.

- **storage.py – Database Repository:** Worked with the `SqlTasks` repository to retrieve task information by ID and connect database operations with the application. Helped ensure that the same database logic could be reused by different parts of the system.

- **cli.py – Command-Line Interface:** Implemented and updated command-line functionality for task management. Worked on commands such as adding, listing, searching, checking, and managing tasks. Also worked on database selection using the `--db` option and improved error handling for invalid database operations.

- **main.py – User Interface and Account Management:** Worked on the main application menu, including user registration, login, password validation, and task management. Implemented menu operations for adding new tasks, displaying task details, marking tasks as completed, deleting tasks, and accessing study materials.

- **app.py – Flask Web Application:** Developed the web application using Flask. Implemented routes for the home page (`/`), individual task status (`/tasks/<int:key>`), and course information (`/courses/<code>`). Connected the web routes to the shared `task_decision()` function and SQLite repository.

- **Error Handling and Reliability:** Worked on handling SQLite database errors, invalid task IDs, missing records, and unexpected interruptions. Improved application reliability by preventing certain errors from causing unexpected crashes.

- **Integration:** Helped connect the task management logic, SQLite database, command-line interface, and Flask application so that the same business rules could be used across different interfaces.

- **Presentation:** Prepared the Project 3 presentation slides together with Cevahir Esma Morina, covering the implemented features, database structure, business rules, and application functionality.

**Class Topics:** Week 9 (SQLite, database errors, transactions), Week 10 (Repository Pattern, business rules, Flask routes, CLI and web integration).
