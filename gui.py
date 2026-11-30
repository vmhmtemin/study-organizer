# gui.py - a small desktop window (Week 10, slide 20: the third entry point)
#
#   python gui.py
#
# CLI:     python cli.py check --id 1   -> argparse receives 1
# Browser: /tasks/1                     -> the Flask route receives 1
# Window:  click a task in the list     -> the event handler receives its id
# All three call task_decision() with the same SQLite repository.
# tkinter comes with Python, so nothing has to be installed.
import sqlite3
import tkinter as tk

from materials import COURSES
from priority import order_tasks
from storage import SqlTasks, connect, load_tasks
from tasks import describe, task_decision


class TaskWindow:
    """One window: the task list on top, the decision for the clicked task below."""

    def __init__(self, root):
        self.root = root
        self.tasks = []                               # same order as the lines in the list
        root.title("StudyCompass")

        tk.Label(root, text="Click a task to see the decision").pack(padx=10, pady=(10, 0))
        self.listbox = tk.Listbox(root, width=60, height=12)
        self.listbox.pack(padx=10, pady=5)
        self.listbox.bind("<<ListboxSelect>>", self.on_select)    # click -> event handler

        self.decision = tk.Label(root, text="", font=("Arial", 14, "bold"))
        self.decision.pack(padx=10)
        self.details = tk.Label(root, text="")
        self.details.pack(padx=10, pady=(0, 5))

        tk.Button(root, text="Refresh", command=self.refresh).pack(pady=(0, 10))
        self.refresh()

    def refresh(self):
        """Reads the tasks again, so tasks added in the CLI appear here too."""
        self.listbox.delete(0, tk.END)
        self.decision.config(text="")
        self.details.config(text="")
        try:
            self.tasks = order_tasks(load_tasks())
        except sqlite3.Error as error:
            self.decision.config(text="Database error")
            self.details.config(text=str(error))
            self.tasks = []
            return
        if len(self.tasks) == 0:
            self.listbox.insert(tk.END, "No tasks yet. Add one with: python cli.py add ...")
        for task in self.tasks:
            self.listbox.insert(tk.END, f"id {task['id']}: {task['title']} "
                                        f"({task['course']}), {task['deadline']}")

    def on_select(self, event):
        """The event handler: the clicked line -> the task id -> the business rule."""
        chosen = self.listbox.curselection()
        if len(chosen) == 0 or len(self.tasks) == 0:
            return
        task = self.tasks[chosen[0]]
        try:
            conn = connect()
            message = task_decision(SqlTasks(conn), task["id"])   # the same rule as the CLI
            conn.close()
        except sqlite3.Error:
            message = "Database error"
        self.decision.config(text=message)
        self.details.config(text=f"{COURSES[task['course']]}, {task['difficulty']}: {describe(task)}")


if __name__ == "__main__":
    root = tk.Tk()
    TaskWindow(root)
    root.mainloop()            # waits for clicks until the window is closed
