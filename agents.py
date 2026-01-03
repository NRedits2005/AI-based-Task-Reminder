import json
from datetime import datetime, timedelta

TASK_FILE = "tasks.json"

def load_tasks():
    with open(TASK_FILE, "r") as f:
        return json.load(f)

def save_tasks(tasks):
    with open(TASK_FILE, "w") as f:
        json.dump(tasks, f, indent=4)

# -------- Task Intake Agent --------
def add_task(title, urgency):
    tasks = load_tasks()

    priority = assign_priority(urgency)
    deadline = set_deadline(priority)

    task = {
        "title": title,
        "priority": priority,
        "deadline": deadline,
        "status": "pending"
    }

    tasks.append(task)
    save_tasks(tasks)

# -------- Priority Agent --------
def assign_priority(urgency):
    if urgency == "high":
        return 1
    elif urgency == "medium":
        return 2
    else:
        return 3

# -------- Scheduler Agent --------
def set_deadline(priority):
    if priority == 1:
        return (datetime.now() + timedelta(hours=6)).strftime("%Y-%m-%d %H:%M")
    elif priority == 2:
        return (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d %H:%M")
    else:
        return (datetime.now() + timedelta(days=3)).strftime("%Y-%m-%d %H:%M")
