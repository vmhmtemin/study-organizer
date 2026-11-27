# cli.py - command line (argparse). Run: python cli.py <command> [options]
#
#   python cli.py add --title Lab 2 --course python --deadline 2026-12-18 --difficulty hard
#   python cli.py list
#   python cli.py details --number 1
#   python cli.py remind
#   python cli.py monitor --source api
#   python cli.py watch --every 60
import argparse

from main import account_menu, run_menu
from materials import import_files, make_folders, show_file, show_materials
from priority import needs_reminder, order_tasks                 # import the necessary modules and functions from other files in the project
from storage import load_reminded, load_tasks, save_reminded, save_tasks, task_key
from web import run_monitor, run_watch
from tasks import (check_file, check_number, check_task, make_reminder, new_task,
                   show_details, show_tasks)

COMMANDS = ["add", "list", "details", "done", "delete", "open", "import", "materials", "remind", "monitor", "watch", "menu"]  # store all available commands in a list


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

    problem = check_task(title, course, deadline, difficulty)
    if problem == "" and course != "":
        problem = check_file(course, file)     # check the task information
    if problem != "":
        print("Error:", problem)      # display an error message and stop if the information is invalid
        return

    tasks.append(new_task(title, course, deadline, difficulty, file)) # add it to the list and save the updated tasks
    save_tasks(tasks)
    print("Task added:", title)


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
    parser.add_argument("--number", help="task number from 'list' (details, done, delete, open)")
    parser.add_argument("--title", nargs="+", help="task title, several words are fine (add)")
    parser.add_argument("--course", help="python, dsa or diffeq (add)")
    parser.add_argument("--deadline", help="YYYY-MM-DD, example 2026-12-18 (add)")
    parser.add_argument("--difficulty", help="easy, medium or hard (add)")
    parser.add_argument("--file", help="name of a file in materials/<course>/ (add, optional)")
    parser.add_argument("--source", default="api",
                        help="api, html, sample, a URL or a saved .json file (monitor, watch)")
    parser.add_argument("--every", default="60", help="minutes between scans, 1-1440 (watch)")
    args = parser.parse_args()

    tasks = load_tasks() # read the arguments entered by the user

    # Execute the appropriate function based on the selected command
    if args.command == "menu":
        if account_menu():                # the menu needs a login, like main.py
            run_menu(tasks)
    elif args.command == "add":
        add_command(args, tasks)
    elif args.command == "list":
        show_tasks(order_tasks(tasks))
    elif args.command == "import":
        import_files()
    elif args.command == "materials":
        show_materials()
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
