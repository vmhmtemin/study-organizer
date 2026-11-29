# app.py - the same business rule behind a web address (Week 10, slides 29-30)
#
#   python app.py
#   open http://127.0.0.1:5000                  the start page
#   open http://127.0.0.1:5000/tasks/1          the decision for task 1
#   open http://127.0.0.1:5000/courses/python   one course and its tasks (JSON)
#
# CLI:     python cli.py check --id 1   -> argparse receives 1
# Browser: /tasks/1                     -> the Flask route receives 1
# Both call task_decision() with the same SQLite repository.
from flask import Flask                     # pip install flask

from materials import COURSES
from storage import SqlTasks, connect, course_tasks
from tasks import task_decision

app = Flask(__name__)


@app.get("/")
def home():
    """The start page: which addresses this app answers."""
    return "StudyCompass is running. Open /tasks/1 or /courses/python"


@app.get("/tasks/<int:key>")
def task_status(key):
    conn = connect()
    message = task_decision(SqlTasks(conn), key)
    conn.close()
    if message == "Check task number":
        return message, 404                 # no task with this id
    return message


@app.get("/courses/<code>")
def course_page(code):
    """Follows the link course -> tasks in the browser. A dictionary is sent as JSON."""
    if code not in COURSES:
        return "Unknown course", 404
    course, tasks = course_tasks(code)
    conn = connect()
    repo = SqlTasks(conn)
    items = [{"id": task["id"], "title": task["title"], "deadline": task["deadline"],
              "decision": task_decision(repo, task["id"])} for task in tasks]
    conn.close()
    return {"course": course[2], "code": course[1], "tasks": items}


if __name__ == "__main__":
    app.run()                               # local only: http://127.0.0.1:5000
# app.py - the same business rule behind a web address (Week 10, slides 29-30)
#
#   python app.py
#   open http://127.0.0.1:5000                  the start page
#   open http://127.0.0.1:5000/tasks/1          the decision for task 1
#   open http://127.0.0.1:5000/courses/python   one course and its tasks (JSON)
#
# CLI:     python cli.py check --id 1   -> argparse receives 1
# Browser: /tasks/1                     -> the Flask route receives 1
# Both call task_decision() with the same SQLite repository.
import sqlite3

from flask import Flask                     # pip install flask

from materials import COURSES
from storage import SqlTasks, connect, course_tasks
from tasks import task_decision

app = Flask(__name__)


@app.get("/")
def home():
    """The start page: which addresses this app answers."""
    return "StudyCompass is running. Open /tasks/1 or /courses/python"


@app.get("/tasks/<int:key>")
def task_status(key):
    try:
        conn = connect()
        message = task_decision(SqlTasks(conn), key)
        conn.close()
    except sqlite3.Error:
        return "Database error", 500
    if message == "Check task number":
        return message, 404                 # no task with this id
    return message


@app.get("/courses/<code>")
def course_page(code):
    """Follows the link course -> tasks in the browser. A dictionary is sent as JSON."""
    if code not in COURSES:
        return "Unknown course", 404
    try:
        course, tasks = course_tasks(code)
        conn = connect()
        repo = SqlTasks(conn)
        items = [{"id": task["id"], "title": task["title"], "deadline": task["deadline"],
                  "decision": task_decision(repo, task["id"])} for task in tasks]
        conn.close()
    except sqlite3.Error:
        return "Database error", 500
    return {"course": course[2], "code": course[1], "tasks": items}


if __name__ == "__main__":
    app.run()                               # local only: http://127.0.0.1:5000
