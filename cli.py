# cli.py - command line (argparse). Run: python cli.py <command> [options]
#
#   python cli.py add --title Lab 2 --course python --deadline 2026-12-18 --difficulty hard
#   python cli.py list
#   python cli.py check --id 1
#   python cli.py course --course python
#   python cli.py list --course python --pending
#   python cli.py search --title lab
#   python cli.py urgent
#   python cli.py courses
#   python cli.py backup --file study-backup.db
#   python cli.py --db demo.db list         (another database file)
#   python cli.py details --number 1
#   python cli.py remind
#   python cli.py monitor --source api
#   python cli.py watch --every 60
import argparse
import os
import sqlite3

import storage

from main import account_menu, run_menu
from materials import COURSES, import_files, make_folders, show_file, show_materials
from priority import get_today, needs_reminder, order_tasks       # import the necessary modules and functions from other files in the project
from storage import (SqlTasks, backup_database, connect, course_tasks,
                     courses_without_tasks, filter_tasks, load_reminded, load_tasks,
                     save_reminded, save_tasks, search_tasks, soonest_tasks, task_key)
from web import run_monitor, run_watch, send
from tasks import (check_choice, check_file, check_number, check_task, check_title,
                   describe, due_text, make_reminder, new_task, show_details,
                   show_tasks, task_decision)
from priority import days_left, get_score

COMMANDS = ["add", "list", "details", "done", "delete", "open", "check", "course",
            "courses", "search", "urgent", "backup", "import", "materials", "remind",
            "monitor", "watch", "menu"]
URGENT_LIMIT = 3          # how many tasks "urgent" shows  # store all available commands in a list


def get_task(tasks, text):
    """Finds the task with this list number. Prints a warning and gives None if it is wrong."""
    ordered = order_tasks(tasks)
    if len(ordered) == 0:
        print("Error: there are no tasks yet.")
        return None
    problem = check_number(text, 1, len(ordered))
    if problem != "":
        print("Error:", problem)
        return None
    return ordered[int(text) - 1]
# find a task by its number after checking that the number is valid


def add_command(args, tasks):
    # nargs="+" gives a list of words, join() puts them back together: Lab 2
    title = ""
    if args.title:
        title = " ".join(args.title).strip()    # get the task title and combine multiple words into one string
    course = (args.course or "").strip().lower()
    deadline = (args.deadline or "").strip()
    difficulty = (args.difficulty or "").strip().lower()
    file = (args.file or "").strip()               # get the course, deadline, difficulty and optional file information

    problem = check_task(title, course,
                         deadline, difficulty)
    if problem == "" and course != "":
        problem = check_file(course, file)     # check the task information
    if problem != "":
        print("Error:", problem)      # display an error message and stop if the information is invalid
        return

    task = new_task(title, course, deadline,
                    difficulty, file)
    tasks.append(task)
    save_tasks(tasks)      # one transaction
    print(f"Task added: {title} "
          f"({COURSES[course]}), id {task['id']}.")
    show_alert(task, tasks)


def show_alert(task, tasks):
    """The business rule decides; the alert tells the student what to do next."""
    conn = connect()
    decision = task_decision(SqlTasks(conn), task["id"])   # read back from the database
    conn.close()
    number = order_tasks(tasks).index(task) + 1           # its number in "list"
    if decision == "Start now":
        alert = (f"ALERT: {task['title']} is due {due_text(days_left(task['deadline']))}. "
                 f"Priority score {get_score(task)}.")
        next_step = f"Next step: start it now, then run: python cli.py done --number {number}"
    elif decision.startswith("Overdue"):
        alert = f"ALERT: the deadline {task['deadline']} has already passed."
        next_step = f"Next step: ask for an extension, or run: python cli.py delete --number {number}"
    else:
        print(f"Decision: {decision} (priority score {get_score(task)}).")
        return
    print(alert)
    print(next_step)
    if os.environ.get("STUDY_NTFY_URL", "") != "":         # the same alert on the phone
        print("Phone notification:", send("StudyCompass alert", alert + " " + next_step))


def check_command(text):
    """python cli.py check --id 3: the same rule the web route uses."""
    problem = check_number(text, 1, 1000000)
    if problem != "":
        print("Error:", problem)
        return
    conn = connect()
    print(f"Task {text}: {task_decision(SqlTasks(conn), int(text))}")
    conn.close()


def course_command(code):
    """python cli.py course --course python: one course and all of its tasks (JOIN)."""
    problem = check_choice(code, COURSES, "course")
    if problem != "":
        print("Error:", problem)
        return
    course, tasks = course_tasks(code)
    print(f"Course {course[0]}: {course[2]} ({course[1]})")
    if len(tasks) == 0:
        print("  No tasks for this course.")
    for task in tasks:
        print(f"  id {task['id']}: {task['title']}, deadline {task['deadline']}")


def show_found(tasks, heading):
    """Short lines for a filtered list. The id works with check; numbers belong to 'list'."""
    print(heading)
    if len(tasks) == 0:
        print("  No matching tasks.")
    for task in order_tasks(tasks):
        print(f"  id {task['id']}: {task['title']} ({task['course']}), "
              f"deadline {task['deadline']}, {describe(task)}")


def list_command(args, tasks):
    """list, or list --course python --pending (the filter runs in SQL)."""
    code = (args.course or "").strip().lower()
    if code == "" and not args.pending:
        show_tasks(order_tasks(tasks))
        return
    if code != "":
        problem = check_choice(code, COURSES, "course")
        if problem != "":
            print("Error:", problem)
            return
    heading = "Tasks"
    if code != "":
        heading += f" of {COURSES[code]}"
    if args.pending:
        heading += " that are not done"
    show_found(filter_tasks(code, args.pending), heading + ":")


def search_command(args):
    """search --title lab: titles that contain the words (LIKE)."""
    text = ""
    if args.title:
        text = " ".join(args.title).strip()
    problem = check_title(text)
    if problem != "":
        print("Error:", problem)
        return
    show_found(search_tasks(text), f"Tasks with '{text}' in the title:")


def urgent_command():
    """urgent: the open tasks with the nearest deadlines (ORDER BY ... LIMIT)."""
    today = get_today().strftime("%Y-%m-%d")
    show_found(soonest_tasks(today, URGENT_LIMIT), f"Up to {URGENT_LIMIT} nearest deadlines:")


def courses_command():
    """courses: every course with its number of tasks, then the courses with none."""
    for code in COURSES:
        course, tasks = course_tasks(code)
        print(f"{course[1]}: {course[2]}, {len(tasks)} task(s)")
    empty = courses_without_tasks()
    if len(empty) > 0:
        print("No tasks yet:", ", ".join(empty))


def backup_command(filename):
    """backup --file study-backup.db: a separate copy of the whole database."""
    if not filename.endswith(".db") or "/" in filename or "\\" in filename:
        print("Error: give a file name that ends with .db, without folders.")
        return
    if filename == storage.DB_FILE:
        print("Error: the backup must be a different file from the database.")
        return
    try:
        count = backup_database(filename)
    except sqlite3.Error as error:
        print("Error: the backup failed:", error)
        return
    print(f"Backup saved to {filename}: {count} task(s) copied.")


def remind_command(tasks):
    reminded = load_reminded()            # keys of the tasks we already reminded about
    new_count = 0
    for task in order_tasks(tasks):
        if not needs_reminder(task):
            continue
        key = task_key(task)
        if key in reminded:
            continue                      # same state again is not news
        print(make_reminder(task))
        reminded.append(key)              # remember it, so the next run stays quiet
        new_count += 1
    save_reminded(reminded)
    if new_count == 0:
        print("No new reminders.")


def main():
    make_folders()

    # Create a parser to handle commands and options
    parser = argparse.ArgumentParser(description="Study Organizer")
    # Define the available command and its options
    parser.add_argument("command", choices=COMMANDS, help="what to do")
    parser.add_argument("--db", default="study.db", help="database file (default study.db)")
    parser.add_argument("--id", help="task id from 'list' (check)")
    parser.add_argument("--number", help="task number from 'list' (details, done, delete, open)")
    parser.add_argument("--title", nargs="+", help="task title, several words are fine (add, search)")
    parser.add_argument("--course", help="python, dsa or diffeq (add, course, list)")
    parser.add_argument("--pending", action="store_true", help="only tasks that are not done (list)")
    parser.add_argument("--file", default="", help="file name (add: a file in materials/<course>/; backup: the copy)")
    parser.add_argument("--deadline", help="YYYY-MM-DD, example 2026-12-18 (add)")
    parser.add_argument("--difficulty", help="easy, medium or hard (add)")
    parser.add_argument("--source", default="api",
                        help="api, html, sample, a URL or a saved .json file (monitor, watch)")
    parser.add_argument("--every", default="60", help="minutes between scans, 1-1440 (watch)")
    args = parser.parse_args()

    storage.DB_FILE = args.db.strip() or "study.db"
    tasks = load_tasks() # read the arguments entered by the user

    # Execute the appropriate function based on the selected command
    if args.command == "menu":
        if account_menu():                # the menu needs a login, like main.py
            run_menu(tasks)
    elif args.command == "add":
        add_command(args, tasks)
    elif args.command == "list":
        list_command(args, tasks)
    elif args.command == "search":
        search_command(args)
    elif args.command == "urgent":
        urgent_command()
    elif args.command == "courses":
        courses_command()
    elif args.command == "backup":
        backup_command(args.file.strip() or "study-backup.db")
    elif args.command == "import":
        import_files()
    elif args.command == "materials":
        show_materials()
    elif args.command == "check":
        check_command((args.id or "").strip())
    elif args.command == "course":
        course_command((args.course or "").strip().lower())
    elif args.command == "remind":
        remind_command(tasks)
    elif args.command == "monitor":
        run_monitor(args.source.strip(), tasks)
    elif args.command == "watch":
        problem = check_number(args.every.strip(), 1, 1440)
        if problem != "":
            print("Error:", problem)
            return
        run_watch(args.source.strip(), int(args.every), load_tasks)
    else:
        # details, done and open all need a task number
        task = get_task(tasks, (args.number or "").strip())
        if task is None:
            return
        if args.command == "details":
            show_details(task)
        elif args.command == "done":
            task["done"] = True
            save_tasks(tasks)
            print("Done:", task["title"])
            
        elif args.command == "delete":
            answer = input(
                f"Delete '{task['title']}'? (y/n): "
            ).strip().lower()

            if answer == "y":
                tasks.remove(task)
                save_tasks(tasks)
                print("Task deleted.")
            else:
                print("Deletion cancelled.")

        elif task["file"] == "":
            print("Error: this task has no file.")
        else:
            show_file(task["course"], task["file"])


if __name__ == "__main__":
    main()        # run main() only when this file is executed directly
# cli.py - command line (argparse). Run: python cli.py <command> [options]
#
#   python cli.py add --title Lab 2 --course python --deadline 2026-12-18 --difficulty hard
#   python cli.py list
#   python cli.py check --id 1
#   python cli.py course --course python
#   python cli.py list --course python --pending
#   python cli.py search --title lab
#   python cli.py urgent
#   python cli.py courses
#   python cli.py backup --file study-backup.db
#   python cli.py --db demo.db list         (another database file)
#   python cli.py details --number 1
#   python cli.py remind
#   python cli.py monitor --source api
#   python cli.py watch --every 60
import argparse
import os
import sqlite3

import storage

from main import account_menu, run_menu
from materials import COURSES, import_files, make_folders, show_file, show_materials
from priority import get_today, needs_reminder, order_tasks       # import the necessary modules and functions from other files in the project
from storage import (SqlTasks, backup_database, connect, course_tasks,
                     courses_without_tasks, filter_tasks, load_reminded, load_tasks,
                     save_reminded, save_tasks, search_tasks, soonest_tasks, task_key)
from web import run_monitor, run_watch, send
from tasks import (check_choice, check_file, check_number, check_task, check_title,
                   describe, due_text, make_reminder, new_task, show_details,
                   show_tasks, task_decision)
from priority import days_left, get_score

COMMANDS = ["add", "list", "details", "done", "delete", "open", "check", "course",
            "courses", "search", "urgent", "backup", "import", "materials", "remind",
            "monitor", "watch", "menu"]
URGENT_LIMIT = 3          # how many tasks "urgent" shows  # store all available commands in a list


def get_task(tasks, text):
    """Finds the task with this list number. Prints a warning and gives None if it is wrong."""
    ordered = order_tasks(tasks)
    if len(ordered) == 0:
        print("Error: there are no tasks yet.")
        return None
    problem = check_number(text, 1, len(ordered))
    if problem != "":
        print("Error:", problem)
        return None
    return ordered[int(text) - 1]
# find a task by its number after checking that the number is valid


def add_command(args, tasks):
    # nargs="+" gives a list of words, join() puts them back together: Lab 2
    title = ""
    if args.title:
        title = " ".join(args.title).strip()    # get the task title and combine multiple words into one string
    course = (args.course or "").strip().lower()
    deadline = (args.deadline or "").strip()
    difficulty = (args.difficulty or "").strip().lower()
    file = (args.file or "").strip()               # get the course, deadline, difficulty and optional file information

    problem = check_task(title, course,
                         deadline, difficulty)
    if problem == "" and course != "":
        problem = check_file(course, file)     # check the task information
    if problem != "":
        print("Error:", problem)      # display an error message and stop if the information is invalid
        return

    task = new_task(title, course, deadline,
                    difficulty, file)
    tasks.append(task)
    save_tasks(tasks)      # one transaction
    print(f"Task added: {title} "
          f"({COURSES[course]}), id {task['id']}.")
    show_alert(task, tasks)


def show_alert(task, tasks):
    """The business rule decides; the alert tells the student what to do next."""
    conn = connect()
    decision = task_decision(SqlTasks(conn), task["id"])   # read back from the database
    conn.close()
    number = order_tasks(tasks).index(task) + 1           # its number in "list"
    if decision == "Start now":
        alert = (f"ALERT: {task['title']} is due {due_text(days_left(task['deadline']))}. "
                 f"Priority score {get_score(task)}.")
        next_step = f"Next step: start it now, then run: python cli.py done --number {number}"
    elif decision.startswith("Overdue"):
        alert = f"ALERT: the deadline {task['deadline']} has already passed."
        next_step = f"Next step: ask for an extension, or run: python cli.py delete --number {number}"
    else:
        print(f"Decision: {decision} (priority score {get_score(task)}).")
        return
    print(alert)
    print(next_step)
    if os.environ.get("STUDY_NTFY_URL", "") != "":         # the same alert on the phone
        print("Phone notification:", send("StudyCompass alert", alert + " " + next_step))


def check_command(text):
    """python cli.py check --id 3: the same rule the web route uses."""
    problem = check_number(text, 1, 1000000)
    if problem != "":
        print("Error:", problem)
        return
    conn = connect()
    print(f"Task {text}: {task_decision(SqlTasks(conn), int(text))}")
    conn.close()


def course_command(code):
    """python cli.py course --course python: one course and all of its tasks (JOIN)."""
    problem = check_choice(code, COURSES, "course")
    if problem != "":
        print("Error:", problem)
        return
    course, tasks = course_tasks(code)
    print(f"Course {course[0]}: {course[2]} ({course[1]})")
    if len(tasks) == 0:
        print("  No tasks for this course.")
    for task in tasks:
        print(f"  id {task['id']}: {task['title']}, deadline {task['deadline']}")


def show_found(tasks, heading):
    """Short lines for a filtered list. The id works with check; numbers belong to 'list'."""
    print(heading)
    if len(tasks) == 0:
        print("  No matching tasks.")
    for task in order_tasks(tasks):
        print(f"  id {task['id']}: {task['title']} ({task['course']}), "
              f"deadline {task['deadline']}, {describe(task)}")


def list_command(args, tasks):
    """list, or list --course python --pending (the filter runs in SQL)."""
    code = (args.course or "").strip().lower()
    if code == "" and not args.pending:
        show_tasks(order_tasks(tasks))
        return
    if code != "":
        problem = check_choice(code, COURSES, "course")
        if problem != "":
            print("Error:", problem)
            return
    heading = "Tasks"
    if code != "":
        heading += f" of {COURSES[code]}"
    if args.pending:
        heading += " that are not done"
    show_found(filter_tasks(code, args.pending), heading + ":")


def search_command(args):
    """search --title lab: titles that contain the words (LIKE)."""
    text = ""
    if args.title:
        text = " ".join(args.title).strip()
    problem = check_title(text)
    if problem != "":
        print("Error:", problem)
        return
    show_found(search_tasks(text), f"Tasks with '{text}' in the title:")


def urgent_command():
    """urgent: the open tasks with the nearest deadlines (ORDER BY ... LIMIT)."""
    today = get_today().strftime("%Y-%m-%d")
    show_found(soonest_tasks(today, URGENT_LIMIT), f"Up to {URGENT_LIMIT} nearest deadlines:")


def courses_command():
    """courses: every course with its number of tasks, then the courses with none."""
    for code in COURSES:
        course, tasks = course_tasks(code)
        print(f"{course[1]}: {course[2]}, {len(tasks)} task(s)")
    empty = courses_without_tasks()
    if len(empty) > 0:
        print("No tasks yet:", ", ".join(empty))


def backup_command(filename):
    """backup --file study-backup.db: a separate copy of the whole database."""
    if not filename.endswith(".db") or "/" in filename or "\\" in filename:
        print("Error: give a file name that ends with .db, without folders.")
        return
    if filename == storage.DB_FILE:
        print("Error: the backup must be a different file from the database.")
        return
    try:
        count = backup_database(filename)
    except sqlite3.Error as error:
        print("Error: the backup failed:", error)
        return
    print(f"Backup saved to {filename}: {count} task(s) copied.")


def remind_command(tasks):
    reminded = load_reminded()            # keys of the tasks we already reminded about
    new_count = 0
    for task in order_tasks(tasks):
        if not needs_reminder(task):
            continue
        key = task_key(task)
        if key in reminded:
            continue                      # same state again is not news
        print(make_reminder(task))
        reminded.append(key)              # remember it, so the next run stays quiet
        new_count += 1
    save_reminded(reminded)
    if new_count == 0:
        print("No new reminders.")


def main():
    make_folders()

    # Create a parser to handle commands and options
    parser = argparse.ArgumentParser(description="Study Organizer")
    # Define the available command and its options
    parser.add_argument("command", choices=COMMANDS, help="what to do")
    parser.add_argument("--db", default="study.db", help="database file (default study.db)")
    parser.add_argument("--id", help="task id from 'list' (check)")
    parser.add_argument("--number", help="task number from 'list' (details, done, delete, open)")
    parser.add_argument("--title", nargs="+", help="task title, several words are fine (add, search)")
    parser.add_argument("--course", help="python, dsa or diffeq (add, course, list)")
    parser.add_argument("--pending", action="store_true", help="only tasks that are not done (list)")
    parser.add_argument("--file", default="", help="file name (add: a file in materials/<course>/; backup: the copy)")
    parser.add_argument("--deadline", help="YYYY-MM-DD, example 2026-12-18 (add)")
    parser.add_argument("--difficulty", help="easy, medium or hard (add)")
    parser.add_argument("--source", default="api",
                        help="api, html, sample, a URL or a saved .json file (monitor, watch)")
    parser.add_argument("--every", default="60", help="minutes between scans, 1-1440 (watch)")
    args = parser.parse_args()

    db_name = args.db.strip() or "study.db"
    if not db_name.endswith(".db") or "/" in db_name or "\\" in db_name:
        print("Error: --db needs a file name that ends with .db, inside this folder.")
        return
    storage.DB_FILE = db_name
    try:
        tasks = load_tasks()           # also checks that the database file can be opened
    except sqlite3.Error as error:
        print(f"Error: the database '{storage.DB_FILE}' cannot be opened:", error)
        return

    # Execute the appropriate function based on the selected command
    if args.command == "menu":
        if account_menu():                # the menu needs a login, like main.py
            run_menu(tasks)
    elif args.command == "add":
        add_command(args, tasks)
    elif args.command == "list":
        list_command(args, tasks)
    elif args.command == "search":
        search_command(args)
    elif args.command == "urgent":
        urgent_command()
    elif args.command == "courses":
        courses_command()
    elif args.command == "backup":
        backup_command(args.file.strip() or "study-backup.db")
    elif args.command == "import":
        import_files()
    elif args.command == "materials":
        show_materials()
    elif args.command == "check":
        check_command((args.id or "").strip())
    elif args.command == "course":
        course_command((args.course or "").strip().lower())
    elif args.command == "remind":
        remind_command(tasks)
    elif args.command == "monitor":
        run_monitor(args.source.strip(), tasks)
    elif args.command == "watch":
        problem = check_number(args.every.strip(), 1, 1440)
        if problem != "":
            print("Error:", problem)
            return
        run_watch(args.source.strip(), int(args.every), load_tasks)
    else:
        # details, done and open all need a task number
        task = get_task(tasks, (args.number or "").strip())
        if task is None:
            return
        if args.command == "details":
            show_details(task)
        elif args.command == "done":
            task["done"] = True
            save_tasks(tasks)
            print("Done:", task["title"])
            
        elif args.command == "delete":
            answer = input(
                f"Delete '{task['title']}'? (y/n): "
            ).strip().lower()

            if answer == "y":
                tasks.remove(task)
                save_tasks(tasks)
                print("Task deleted.")
            else:
                print("Deletion cancelled.")

        elif task["file"] == "":
            print("Error: this task has no file.")
        else:
            show_file(task["course"], task["file"])


if __name__ == "__main__":
    try:
        main()        # run main() only when this file is executed directly
    except (KeyboardInterrupt, EOFError):     # Ctrl+C / Ctrl+D at a prompt: stop without a traceback
        print("\nCancelled. Nothing more was changed.")