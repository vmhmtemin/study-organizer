# main.py - sign up, login and the task menu (run it with: python main.py)
from materials import (COURSES, get_course_files, import_files,
                       make_folders, open_file, show_materials)
from priority import DIFFICULTY, order_tasks
from storage import load_tasks, save_tasks
from tasks import (check_choice, check_date, check_number, check_title,
                   new_task, show_details, show_tasks)
from accounts import MIN_PASSWORD_LENGTH, check_password, hash_password

MENU = [
    "1. Add task",
    "2. Show tasks",
    "3. Task details / open file",
    "4. Mark task as done",
    "5. Import files from inbox",
    "6. Show materials",
    "7. Delete task",
    "0. Save and exit",
]


# ---- keep asking until the answer is fine ----

def ask_title(question):
    while True:
        answer = input(question).strip()          # strip(): remove spaces at both ends
        problem = check_title(answer)
        if problem == "":
            return answer
        print("  Warning:", problem)


def ask_choice(question, choices, name):
    while True:
        answer = input(question).strip().lower()  # lower(): "Python" is accepted as "python"
        problem = check_choice(answer, choices, name)
        if problem == "":
            return answer
        print("  Warning:", problem)


def ask_date(question):
    while True:
        answer = input(question).strip()
        problem = check_date(answer)
        if problem == "":
            return answer
        print("  Warning:", problem)


def ask_number(question, smallest, biggest):
    while True:
        answer = input(question).strip()
        problem = check_number(answer, smallest, biggest)
        if problem == "":
            return int(answer)
        print("  Warning:", problem)


# ---- menu actions ----

def pick_task(tasks):
    """Shows the list and lets the user choose a task (None if there are no tasks)."""
    ordered = order_tasks(tasks)
    if len(ordered) == 0:
        print("No tasks yet.")
        return None
    show_tasks(ordered)
    number = ask_number("Task number: ", 1, len(ordered))
    return ordered[number - 1]



def add_task(tasks):
    print()
    print("==============================")
    print("        ADD A NEW TASK")
    print("==============================")

    title = ask_title("Task title: ")
    course = ask_choice(f"Course ({', '.join(COURSES)}): ", COURSES, "course")
    deadline = ask_date("Deadline (YYYY-MM-DD, example 2026-12-18): ")
    difficulty = ask_choice(f"Difficulty ({', '.join(DIFFICULTY)}): ", DIFFICULTY, "difficulty")

    # Optional: choose a file for this course
    chosen_file = ""
    files = get_course_files(course)

    if len(files) > 0:
        for i in range(len(files)):
            print(f"{i + 1}. {files[i]}")

        number = ask_number("File number (0 = no file): ", 0, len(files))

        if number > 0:
            chosen_file = files[number - 1]

    tasks.append(new_task(title, course, deadline, difficulty, chosen_file))
    print("Task added!")



def show_task_details(tasks):
    task = pick_task(tasks)
    if task is not None:
        show_details(task)
        if task["file"] != "":
            answer = ask_choice("Open the file? (y/n): ", ["y", "n"], "answer")
            if answer == "y":
                open_file(task["course"], task["file"])


def mark_done(tasks):
    task = pick_task(tasks)
    if task is not None:
        task["done"] = True
        print("Done:", task["title"])


        
def delete_task(tasks):
    task = pick_task(tasks)

    if task is not None:
        answer = ask_choice(
            f"Delete '{task['title']}'? (y/n): ",
            ["y", "n"],
            "answer"
        )

        if answer == "y":
            tasks.remove(task)
            print("Task deleted!")
        else:
            print("Deletion cancelled.")



def run_menu(tasks):
    try:
        while True:
            print()
            for line in MENU:
                print(line)
            choice = ask_number("Choose: ", 0, 7)

            if choice == 1:
                add_task(tasks)
            elif choice == 2:
                show_tasks(order_tasks(tasks))
                input("\nPress Enter to the main menu...")
            elif choice == 3:
                show_task_details(tasks)
                input("\nPress Enter to the main menu...")
            elif choice == 4:
                mark_done(tasks)
                input("\nPress Enter to the main menu...")
            elif choice == 5:
                import_files()
                input("\nPress Enter to return to the main menu...")
            elif choice == 6:
                show_materials()
                input("\nPress Enter to the main menu...")
            elif choice == 7:
                delete_task(tasks)
                input("\nPress Enter to return to the main menu...")

            save_tasks(tasks)                 # save after every action
            if choice == 0:
                break
    except (EOFError, KeyboardInterrupt):     # Ctrl+C / Ctrl+D: leave without an error text
        print("\nSaving and exiting...")
        save_tasks(tasks)
    print("Successfully saved!")


def show_welcome():
    print("==============================")
    print("        STUDY COMPASS")
    print("==============================")
    print("Welcome to Study Compass!")
    print("Organize your tasks and study materials.")
    print()



def register():
    print()
    print("========== CREATE ACCOUNT ==========")
    # show the rules before the user types, so they know what is accepted
    print("Username rules:")
    print("  - cannot be empty, cannot contain |")
    print("Password rules:")
    print(f"  - at least {MIN_PASSWORD_LENGTH} characters")
    print("  - must contain both letters and numbers")
    print("  - cannot contain |")
    print("====================================")

    users = load_users()
    username = input("Create username: ").strip()
    password = input("Create password: ").strip()

    if username == "" or password == "":
        print("Username and password cannot be empty.")
        return False

    if "|" in username or "|" in password:
        print("The character | cannot be used.")
        return False
    
    problem = check_password(password)
    if problem != "":
        print(problem)
        return False

    if username in users:
        print("This username already exists.")
        return False

    with open("users.txt", "a", encoding="utf-8") as file:
        file.write(username + "|" + str(hash_password(username, password)) + "\n")

    print("Account created successfully!")
    return True


def login():
    print()
    print("================================")
    print("            USER LOGIN")
    print("================================")

    users = load_users()
    max_attempts = 4
    attempts = 0

    if len(users) == 0:
        print("No registered accounts found.")
        print("Please create an account first.")
        return False

    while attempts < max_attempts:
        username = input("Username: ").strip()
        password = input("Password: ").strip()

        if username in users and users[username] == str(hash_password(username, password)):
            print()
            print("================================")
            print("        LOGIN SUCCESSFUL!")
            print("================================")
            return True

        attempts += 1
        remaining = max_attempts - attempts

        print()
        print("================================")
        print("          LOGIN FAILED")
        print("================================")
        print("Incorrect username or password.")

        if remaining > 0:
            print("Attempts remaining:", remaining)
            print("Please try again.")
        else:
            print("You have used all login attempts.")
            print("Returning to account menu.")

        print("================================")

    return False



def load_users():
    users = {}

    try:
        with open("users.txt", "r", encoding="utf-8") as file:
            for line in file:
                parts = line.rstrip("\r\n").split("|")

                if len(parts) == 2:
                    username = parts[0]
                    password = parts[1]

                    if username != "" and password != "":
                        users[username] = password

    except FileNotFoundError:
        pass

    return users





def account_menu():
    while True:
        print()
        print("================================")
        print("        STUDY COMPASS")
        print("================================")
        print("1. Sign up")
        print("2. Log in")
        print("0. Exit")
        print("================================")

        choice = input("Choose: ").strip()

        if choice == "1":
            register()
        elif choice == "2":
            if login():
                return True
        elif choice == "0":
            return False
        else:
            print("Invalid choice. Please select 1, 2 or 0.")




def main():
    make_folders()
    show_welcome()

    if account_menu():
        run_menu(load_tasks())
    else:
        print("Goodbye!")



if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nProgram interrupted by user.")
        print("Goodbye!")

# main.py - sign up, login and the task menu (run it with: python main.py)
import sqlite3

from materials import (COURSES, get_course_files, import_files,
                       make_folders, open_file, show_materials)
from priority import DIFFICULTY, order_tasks
from storage import load_tasks, save_tasks
from tasks import (check_choice, check_date, check_number, check_title,
                   new_task, show_details, show_tasks)
from accounts import MIN_PASSWORD_LENGTH, check_password, hash_password

MENU = [
    "1. Add task",
    "2. Show tasks",
    "3. Task details / open file",
    "4. Mark task as done",
    "5. Import files from inbox",
    "6. Show materials",
    "7. Delete task",
    "0. Save and exit",
]


# ---- keep asking until the answer is fine ----

def ask_title(question):
    while True:
        answer = input(question).strip()          # strip(): remove spaces at both ends
        problem = check_title(answer)
        if problem == "":
            return answer
        print("  Warning:", problem)


def ask_choice(question, choices, name):
    while True:
        answer = input(question).strip().lower()  # lower(): "Python" is accepted as "python"
        problem = check_choice(answer, choices, name)
        if problem == "":
            return answer
        print("  Warning:", problem)


def ask_date(question):
    while True:
        answer = input(question).strip()
        problem = check_date(answer)
        if problem == "":
            return answer
        print("  Warning:", problem)


def ask_number(question, smallest, biggest):
    while True:
        answer = input(question).strip()
        problem = check_number(answer, smallest, biggest)
        if problem == "":
            return int(answer)
        print("  Warning:", problem)


# ---- menu actions ----

def pick_task(tasks):
    """Shows the list and lets the user choose a task (None if there are no tasks)."""
    ordered = order_tasks(tasks)
    if len(ordered) == 0:
        print("No tasks yet.")
        return None
    show_tasks(ordered)
    number = ask_number("Task number: ", 1, len(ordered))
    return ordered[number - 1]



def add_task(tasks):
    print()
    print("==============================")
    print("        ADD A NEW TASK")
    print("==============================")

    title = ask_title("Task title: ")
    course = ask_choice(f"Course ({', '.join(COURSES)}): ", COURSES, "course")
    deadline = ask_date("Deadline (YYYY-MM-DD, example 2026-12-18): ")
    difficulty = ask_choice(f"Difficulty ({', '.join(DIFFICULTY)}): ", DIFFICULTY, "difficulty")

    # Optional: choose a file for this course
    chosen_file = ""
    files = get_course_files(course)

    if len(files) > 0:
        for i in range(len(files)):
            print(f"{i + 1}. {files[i]}")

        number = ask_number("File number (0 = no file): ", 0, len(files))

        if number > 0:
            chosen_file = files[number - 1]

    tasks.append(new_task(title, course, deadline, difficulty, chosen_file))
    print("Task added!")



def show_task_details(tasks):
    task = pick_task(tasks)
    if task is not None:
        show_details(task)
        if task["file"] != "":
            answer = ask_choice("Open the file? (y/n): ", ["y", "n"], "answer")
            if answer == "y":
                open_file(task["course"], task["file"])


def mark_done(tasks):
    task = pick_task(tasks)
    if task is not None:
        task["done"] = True
        print("Done:", task["title"])


        
def delete_task(tasks):
    task = pick_task(tasks)

    if task is not None:
        answer = ask_choice(
            f"Delete '{task['title']}'? (y/n): ",
            ["y", "n"],
            "answer"
        )

        if answer == "y":
            tasks.remove(task)
            print("Task deleted!")
        else:
            print("Deletion cancelled.")



def run_menu(tasks):
    try:
        while True:
            print()
            for line in MENU:
                print(line)
            choice = ask_number("Choose: ", 0, 7)

            if choice == 1:
                add_task(tasks)
            elif choice == 2:
                show_tasks(order_tasks(tasks))
                input("\nPress Enter to the main menu...")
            elif choice == 3:
                show_task_details(tasks)
                input("\nPress Enter to the main menu...")
            elif choice == 4:
                mark_done(tasks)
                input("\nPress Enter to the main menu...")
            elif choice == 5:
                import_files()
                input("\nPress Enter to return to the main menu...")
            elif choice == 6:
                show_materials()
                input("\nPress Enter to the main menu...")
            elif choice == 7:
                delete_task(tasks)
                input("\nPress Enter to return to the main menu...")

            save_tasks(tasks)                 # save after every action
            if choice == 0:
                break
    except (EOFError, KeyboardInterrupt):     # Ctrl+C / Ctrl+D: leave without an error text
        print("\nSaving and exiting...")
        save_tasks(tasks)
    print("Successfully saved!")


def show_welcome():
    print("==============================")
    print("        STUDY COMPASS")
    print("==============================")
    print("Welcome to Study Compass!")
    print("Organize your tasks and study materials.")
    print()



def register():
    print()
    print("========== CREATE ACCOUNT ==========")
    # show the rules before the user types, so they know what is accepted
    print("Username rules:")
    print("  - cannot be empty, cannot contain |")
    print("Password rules:")
    print(f"  - at least {MIN_PASSWORD_LENGTH} characters")
    print("  - must contain both letters and numbers")
    print("  - cannot contain |")
    print("====================================")

    users = load_users()
    username = input("Create username: ").strip()
    password = input("Create password: ").strip()

    if username == "" or password == "":
        print("Username and password cannot be empty.")
        return False

    if "|" in username or "|" in password:
        print("The character | cannot be used.")
        return False
    
    problem = check_password(password)
    if problem != "":
        print(problem)
        return False

    if username in users:
        print("This username already exists.")
        return False

    with open("users.txt", "a", encoding="utf-8") as file:
        file.write(username + "|" + str(hash_password(username, password)) + "\n")

    print("Account created successfully!")
    return True


def login():
    print()
    print("================================")
    print("            USER LOGIN")
    print("================================")

    users = load_users()
    max_attempts = 4
    attempts = 0

    if len(users) == 0:
        print("No registered accounts found.")
        print("Please create an account first.")
        return False

    while attempts < max_attempts:
        username = input("Username: ").strip()
        password = input("Password: ").strip()

        if username in users and users[username] == str(hash_password(username, password)):
            print()
            print("================================")
            print("        LOGIN SUCCESSFUL!")
            print("================================")
            return True

        attempts += 1
        remaining = max_attempts - attempts

        print()
        print("================================")
        print("          LOGIN FAILED")
        print("================================")
        print("Incorrect username or password.")

        if remaining > 0:
            print("Attempts remaining:", remaining)
            print("Please try again.")
        else:
            print("You have used all login attempts.")
            print("Returning to account menu.")

        print("================================")

    return False



def load_users():
    users = {}

    try:
        with open("users.txt", "r", encoding="utf-8") as file:
            for line in file:
                parts = line.rstrip("\r\n").split("|")

                if len(parts) == 2:
                    username = parts[0]
                    password = parts[1]

                    if username != "" and password != "":
                        users[username] = password

    except FileNotFoundError:
        pass

    return users





def account_menu():
    while True:
        print()
        print("================================")
        print("        STUDY COMPASS")
        print("================================")
        print("1. Sign up")
        print("2. Log in")
        print("0. Exit")
        print("================================")

        choice = input("Choose: ").strip()

        if choice == "1":
            register()
        elif choice == "2":
            if login():
                return True
        elif choice == "0":
            return False
        else:
            print("Invalid choice. Please select 1, 2 or 0.")




def main():
    make_folders()
    show_welcome()

    if account_menu():
        try:
            tasks = load_tasks()
        except sqlite3.Error as error:
            print("Error: the database cannot be opened:", error)
            return
        run_menu(tasks)
    else:
        print("Goodbye!")



if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):     # Ctrl+C / Ctrl+D at a prompt
        print("\n\nProgram interrupted by user.")
        print("Goodbye!")