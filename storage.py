# storage.py - keeps courses and tasks in an SQLite database (Week 9 slides)
#
# Why SQLite: StudyCompass is an offline, personal tool. One student writes at a
# time and the data is small, so a local database file is enough: no server.
#
#   courses                          tasks
#   id  code    name                 id  title  course_id -> courses.id  deadline ...
#   1   python  Advanced Python      1   HW2    1
#
# Reminders that were already shown are still kept in reminded.txt.
import sqlite3

from materials import COURSES
from tasks import new_task

DB_FILE = "study.db"      # cli.py can change this with --db


def connect():
    """Opens (or creates) the database file. SQLite runs inside our Python process."""
    conn = sqlite3.connect(DB_FILE, autocommit=True)   # Python 3.12+
    conn.execute("PRAGMA foreign_keys = ON")           # check every course_id reference
    create_tables(conn)
    return conn


def create_tables(conn):
    """The schema: field names, types and rules. STRICT rejects values of the wrong type."""
    conn.execute("""
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY,
            code TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL
        ) STRICT
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            course_id INTEGER NOT NULL,
            deadline TEXT NOT NULL,
            difficulty TEXT NOT NULL CHECK (difficulty IN ('easy', 'medium', 'hard')),
            done INTEGER NOT NULL CHECK (done IN (0, 1)),
            file TEXT NOT NULL,
            FOREIGN KEY(course_id) REFERENCES courses(id)
        ) STRICT
    """)
    for code in COURSES:                       # one row per course, added only once
        found = conn.execute("SELECT id FROM courses WHERE code = ?", (code,)).fetchone()
        if found is None:
            conn.execute("INSERT INTO courses(code, name) VALUES (?, ?)", (code, COURSES[code]))


def course_id(conn, code):
    """The id of a course code ("python" -> 1), or None if the course does not exist."""
    row = conn.execute("SELECT id FROM courses WHERE code = ?", (code,)).fetchone()
    if row is None:
        return None
    return row[0]


def row_to_task(row):
    """One result row -> the task dictionary the rest of the program uses."""
    task_id, title, code, deadline, difficulty, done, file = row
    task = new_task(title, code, deadline, difficulty, file)
    task["id"] = task_id
    task["done"] = done == 1                   # SQLite stores booleans as 0 / 1
    return task


# The JOIN follows the link task.course_id -> courses.id and returns the course code.
SELECT_TASKS = """
    SELECT t.id, t.title, c.code, t.deadline, t.difficulty, t.done, t.file
    FROM tasks AS t
    INNER JOIN courses AS c ON c.id = t.course_id
"""


def load_tasks():
    """All tasks as a list of dictionaries."""
    conn = connect()
    rows = conn.execute(SELECT_TASKS + " ORDER BY t.id").fetchall()
    conn.close()
    tasks = []
    for row in rows:
        tasks.append(row_to_task(row))
    return tasks


def save_tasks(tasks):
    """Writes the list back as ONE transaction: new tasks are inserted, changed ones
    updated, removed ones deleted. If any step fails, ROLLBACK keeps the old data."""
    conn = connect()
    try:
        conn.execute("BEGIN")
        old_ids = set()
        for row in conn.execute("SELECT id FROM tasks"):
            old_ids.add(row[0])
        kept = set()
        for task in tasks:
            values = (task["title"], course_id(conn, task["course"]), task["deadline"],
                      task["difficulty"], int(task["done"]), task["file"])
            if task.get("id") in old_ids:                          # Update
                conn.execute("""UPDATE tasks SET title = ?, course_id = ?, deadline = ?,
                                difficulty = ?, done = ?, file = ? WHERE id = ?""",
                             values + (task["id"],))
                kept.add(task["id"])
            else:                                                  # Create
                cur = conn.execute("""INSERT INTO tasks(title, course_id, deadline,
                                      difficulty, done, file) VALUES (?, ?, ?, ?, ?, ?)""",
                                   values)
                task["id"] = cur.lastrowid
                kept.add(task["id"])
        for task_id in old_ids - kept:                             # Delete
            conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        conn.execute("COMMIT")
    except sqlite3.Error as error:
        conn.execute("ROLLBACK")
        print("Error: nothing was saved:", error)
    conn.close()


def course_tasks(code):
    """The other direction of the link: one course -> all of its tasks."""
    conn = connect()
    course = conn.execute("SELECT id, code, name FROM courses WHERE code = ?",
                          (code,)).fetchone()
    rows = conn.execute(SELECT_TASKS + " WHERE c.code = ? ORDER BY t.deadline, t.id",
                        (code,)).fetchall()
    conn.close()
    tasks = []
    for row in rows:
        tasks.append(row_to_task(row))
    return course, tasks


def filter_tasks(code, pending):
    """list --course python --pending. The WHERE is built from fixed parts;
    the values are still passed with ? (Week 9, slides 16 and 19)."""
    conditions = []
    values = []
    if code != "":
        conditions.append("c.code = ?")
        values.append(code)
    if pending:
        conditions.append("t.done = 0")
    sql = SELECT_TASKS
    if len(conditions) > 0:
        sql += " WHERE " + " AND ".join(conditions)
    conn = connect()
    rows = conn.execute(sql + " ORDER BY t.id", tuple(values)).fetchall()
    conn.close()
    tasks = []
    for row in rows:
        tasks.append(row_to_task(row))
    return tasks


def search_tasks(text):
    """search --title lab: LIKE with % on both sides (Week 9, slide 22)."""
    conn = connect()
    rows = conn.execute(SELECT_TASKS + " WHERE t.title LIKE ? ORDER BY t.id",
                        ("%" + text + "%",)).fetchall()
    conn.close()
    tasks = []
    for row in rows:
        tasks.append(row_to_task(row))
    return tasks


def soonest_tasks(today, limit):
    """The open tasks with the nearest deadlines: sort first, then LIMIT (slide 24).
    YYYY-MM-DD text sorts like a date (slide 15)."""
    conn = connect()
    rows = conn.execute(SELECT_TASKS + """ WHERE t.done = 0 AND t.deadline >= ?
                        ORDER BY t.deadline ASC, t.id ASC LIMIT ?""",
                        (today, limit)).fetchall()
    conn.close()
    tasks = []
    for row in rows:
        tasks.append(row_to_task(row))
    return tasks


def courses_without_tasks():
    """Courses that have no task yet: all courses minus used courses (set difference, slide 47)."""
    conn = connect()
    all_codes = {row[0] for row in conn.execute("SELECT code FROM courses")}
    used_codes = {row[0] for row in conn.execute(
        "SELECT c.code FROM tasks AS t INNER JOIN courses AS c ON c.id = t.course_id")}
    conn.close()
    return sorted(all_codes - used_codes)


def backup_database(filename):
    """Copies the whole database into another file, then counts the copied tasks (slide 38)."""
    conn = connect()
    copy = sqlite3.connect(filename, autocommit=True)
    conn.backup(copy)
    count = copy.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
    copy.close()
    conn.close()
    return count


class SqlTasks:
    """A repository (Week 10, slide 26): get(key) gives one task, or None for a missing id.
    The business rule in priority.py only needs get(), so it also works with a dictionary."""

    def __init__(self, conn):
        self.conn = conn

    def get(self, key):
        row = self.conn.execute(
            SELECT_TASKS + " WHERE t.id = ?", (key,)
        ).fetchone()
        if row is None:
            return None                   # no task with this id
        return row_to_task(row)


# ---- reminders that were already shown (unchanged) ----

def task_key(task):
    """One text that identifies a task. A new deadline gives a new key, so it is reminded again."""
    return "|".join([task["title"], task["course"], task["deadline"]])


def save_reminded(keys, filename="reminded.txt"):
    # One key per line: the tasks we already reminded the student about.
    with open(filename, "w", encoding="utf-8") as file:
        for key in keys:
            file.write(key + "\n")


def load_reminded(filename="reminded.txt"):
    keys = []
    try:
        with open(filename, encoding="utf-8") as file:
            for line in file:
                if line.strip() != "":
                    keys.append(line.strip())
    except FileNotFoundError:
        pass  # first run: nothing was reminded yet
    return keys


# quick test: runs only with "python storage.py", on a separate test database
if __name__ == "__main__":
    DB_FILE = "test_study.db"
    save_tasks([new_task("Lab 1", "dsa", "2100-01-01", "easy", "")])
    print(load_tasks())                    # one task, read back through the JOIN
    print(course_tasks("dsa")[1])          # the same task, found from its course
    print(search_tasks("lab"))             # LIKE ignores ASCII case: Lab 1
    print(courses_without_tasks())         # ['diffeq', 'python']
