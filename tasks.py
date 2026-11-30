# tasks.py - Creates tasks, checks user inputs, and displays tasks
from datetime import datetime

# Import course information and priority functions from other files
from materials import COURSES, get_course_files
from priority import DIFFICULTY, days_left, get_score, needs_reminder

# Characters that cannot be used in task titles
BAD_TITLE_CHARACTERS = "|\t\r\n"      # "|" separates the fields in reminded.txt

# Create a new task and store its information in a dictionary
def new_task(title, course, deadline, difficulty, file):
    """file = name of a file in materials/<course>/ ("" = no file)."""
    return {
        "id": None,                 # the database gives the id when the task is saved
        "title": title,
        "course": course,
        "deadline": deadline,       # text like "2026-12-18"
        "difficulty": difficulty,
        "done": False,
        "file": file,
    }


# ---- checks: each returns a warning text, or "" when everything is fine ----

def check_title(title):
    if title == "":
        return "Title cannot be empty."
    if len(title) > 40:
        return "Title is too long (maximum 40 characters)."
    for character in BAD_TITLE_CHARACTERS:
        if character in title:  # Check if the title contains this character
            return "Title cannot contain the character | or tabs."
    return ""

# Check if the user selected a valid option
def check_choice(value, choices, name):
    """value must be one of the choices (a dictionary or a list)."""
    options = ", ".join(choices) # Join all available choices into one string
    if value == "":
        return f"{name.capitalize()} is required. Choose one of: {options}."
    if value not in choices:
        return f"'{value[:20]}' is not a valid {name}. Choose one of: {options}."
    return ""

# Check if the input is a number within the allowed range
def check_number(text, smallest, biggest):
    hint = f"Please enter a number from {smallest} to {biggest}."
    try:
        number = int(text)  # Convert the input from string to integer
    except ValueError:                  # the text is not a whole number
        return "Invalid number. " + hint
    if number < 0 and smallest >= 0:
        return "Negative numbers are not allowed. " + hint
    if number < smallest or number > biggest:
        return "Number out of range. " + hint
    return ""

# Check if the deadline has a valid date format
def check_date(text):
    hint = "Use the format YYYY-MM-DD (year-month-day), for example 2026-12-18."
    if text == "":
        return "Deadline is required. " + hint
    if len(text) != 10 or text[4] != "-" or text[7] != "-":  # Check the date format using string indexes
        return "Invalid date. " + hint
    try:
        deadline = datetime.fromisoformat(text)     # fails for days that do not exist
    except ValueError: # Handle invalid dates
        return "Invalid date. " + hint
    if deadline.year < 2000 or deadline.year > 2100:
        return "The year must be between 2000 and 2100."
    return ""

# Check if the selected file exists in the course folder
def check_file(course, filename):
    """The file name must be one of the files stored for the course ("" = no file)."""
    if filename == "" or filename in get_course_files(course): # Get the list of files belonging to the selected course
        return ""
    return f"File '{filename[:30]}' was not found in materials/{course}/."

# Check all important task information
def check_task(title, course, deadline, difficulty):
    """Returns the first problem found, or "" if all values are fine."""
    problems = [
        check_title(title),
        check_choice(course, COURSES, "course"),
        check_date(deadline),
        check_choice(difficulty, DIFFICULTY, "difficulty"),
    ]
    for problem in problems: # Check validation results one by one
        if problem != "":
            return problem
    return ""


# ---- showing tasks ----

def due_text(days):
    """TODAY, tomorrow, or in N days: the same words in the list and in the reminder."""
    if days == 0:
        return "TODAY"
    if days == 1:
        return "tomorrow"
    return f"in {days} days"


def describe(task):
    if task["done"]:  # Access the completion status from the dictionary
        return "done"
    score = get_score(task) # Calculate the task priority score
    if score == "OVERDUE":
        return "OVERDUE"
    days = days_left(task['deadline'])
    text = f"score {score}, {days} days left"
    if needs_reminder(task):
        text += f"  >> REMINDER: due {due_text(days)}"   # shown in list and details
    return text


def make_reminder(task):
    """A message that says what is due, when, and what to do."""
    when = due_text(days_left(task["deadline"]))
    return (f"REMINDER: {task['title']} ({task['course']}) is due {when} "
            f"({task['deadline']}). Difficulty: {task['difficulty']}. Start now.")


# ---- the business rule (Week 10, slide 25): one decision for one task ----

def task_decision(repo, key):
    """repo only needs get(key): a dictionary of tasks or the SqlTasks repository."""
    task = repo.get(key)
    if task is None:
        return "Check task number"
    if task["done"]:
        return "Done: nothing to do"
    if get_score(task) == "OVERDUE":
        return "Overdue: ask for an extension"
    if needs_reminder(task):
        return "Start now"
    return "On schedule"


# Display all tasks as a numbered list
def show_tasks(tasks):
    """Prints the numbered list of tasks."""
    print()
    print("========== YOUR TASKS ==========")

    if len(tasks) == 0:  # Check if the task list is empty
        print("No tasks yet.")
        print("===============================")
        return

    number = 1  # Start task numbering from 1
    for task in tasks: # Iterate through every task in the list
        print()
        print(f"{number}. {task['title']}  (id {task['id']})") # title and database id
        print(f"   Course: {task['course']}")
        print(f"   Deadline: {task['deadline']}")
        print(f"   Difficulty: {task['difficulty']}")
        print(f"   Status: {describe(task)}")
        number += 1 # Increase the task number by one

    print()
    print("================================")


# Display detailed information about one task
def show_details(task):
    print("\n" + task["title"])
    print("ID:", task["id"])
    print("Course:", COURSES[task["course"]])
    print("Deadline:", task["deadline"])
    print("Difficulty:", task["difficulty"])
    print("Status:", describe(task))
    if task["file"] == "":
        print("File: none")
    else:
        print("File:", task["file"])

# ---- report (Week 10, slide 9: duck typing) ----

def write_report(stream, tasks):
    """Writes a plain-text report of the tasks (already in the order to show).
    stream can be anything with write(text): an open text file, sys.stdout (the
    screen) or StringIO (memory, for tests). The function does not check which one."""
    stream.write("STUDYCOMPASS REPORT\n")
    stream.write(f"{len(tasks)} task(s)\n")
    for task in tasks:
        stream.write(f"- {task['title']} ({COURSES[task['course']]}), "
                     f"deadline {task['deadline']}, {task['difficulty']}: {describe(task)}\n")


# Run these tests only when this file is executed directly
if __name__ == "__main__":
    print(check_date("2026-13-45"))
    print(check_number("-3", 1, 7))
    print(check_task("Lab 2", "math", "2100-01-01", "hard"))
    sample = {7: new_task("Lab 7", "python", "2000-01-01", "hard", "")}   # a dictionary as repo
    print(task_decision(sample, 7), "|", task_decision(sample, 8))      # Overdue... | Check...
    from io import StringIO
    preview = StringIO()                                              # same function, memory stream
    write_report(preview, [new_task("Lab 1", "dsa", "2100-01-01", "easy", "")])
    print(preview.getvalue(), end="")
