import streamlit as st
import json
from datetime import datetime, timedelta
from email_agent import send_email

USER_FILE = "users.json"
TASK_FILE = "tasks.json"

# ---------------- HELPERS ----------------
def load_users():
    with open(USER_FILE, "r") as f:
        return json.load(f)

def save_users(users):
    with open(USER_FILE, "w") as f:
        json.dump(users, f, indent=4)

def load_tasks():
    with open(TASK_FILE, "r") as f:
        return json.load(f)

def save_tasks(tasks):
    with open(TASK_FILE, "w") as f:
        json.dump(tasks, f, indent=4)

# ---------------- PAGE CONFIG ----------------
st.set_page_config(page_title="Agentic AI Task Manager")

# ---------------- SESSION ----------------
if "user" not in st.session_state:
    st.session_state.user = None

# ================= AUTH =================
if st.session_state.user is None:
    st.title("🔐 Agentic AI Task Manager")

    option = st.radio("Choose Option", ["Login", "Register"])

    # -------- REGISTER --------
    if option == "Register":
        st.subheader("📝 New User Registration")

        name = st.text_input("Full Name")
        email = st.text_input("Email ID")
        username = st.text_input("Username (lowercase only)")
        password = st.text_input("Password", type="password")
        confirm = st.text_input("Confirm Password", type="password")

        if st.button("Register"):
            users = load_users()

            if not all([name, email, username, password, confirm]):
                st.error("All fields are required")
            elif not username.islower():
                st.error("Username must be lowercase")
            elif username in users:
                st.error("Username already exists")
            elif password != confirm:
                st.error("Passwords do not match")
            else:
                users[username] = {
                    "name": name,
                    "email": email,
                    "password": password
                }
                save_users(users)
                st.success("✅ Registration successful. Please login.")

    # -------- LOGIN --------
    else:
        st.subheader("🔑 Login")

        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Login"):
            users = load_users()
            if username in users and users[username]["password"] == password:
                st.session_state.user = username
                st.session_state.email = users[username]["email"]
                st.success("✅ Login successful")
                st.rerun()
            else:
                st.error("Invalid credentials")

    st.stop()

# ================= NAVIGATION =================
st.sidebar.title("📌 Navigation")
page = st.sidebar.radio("Go to", ["Home", "Tasks", "History", "Contact"])

# ================= HOME =================
if page == "Home":
    st.title("🏠 Home")
    st.write(f"Welcome **{st.session_state.user}** 👋")
    st.write("Your Agentic AI Task Reminder System")

# ================= TASKS =================
elif page == "Tasks":
    st.title("📝 Create Task")

    task_name = st.text_input("Task Name")
    deadline_date = st.date_input("Deadline Date")

    st.subheader("🕒 Deadline Time (Drag Gesture)")
    d_hour = st.slider("Hour", 0, 23, 12)
    d_min = st.slider("Minute", 0, 59, 0, step=1)
    deadline_time = datetime.strptime(f"{d_hour}:{d_min}", "%H:%M").time()

    reminder_date = st.date_input("Reminder Date")

    st.subheader("⏰ Reminder Time (Drag Gesture)")
    r_hour = st.slider("Reminder Hour", 0, 23, 9)
    r_min = st.slider("Reminder Minute", 0, 59, 0, step=1)
    reminder_time = datetime.strptime(f"{r_hour}:{r_min}", "%H:%M").time()

    if st.button("Add Task"):
        tasks = load_tasks()

        deadline_dt = datetime.combine(deadline_date, deadline_time)
        reminder_dt = datetime.combine(reminder_date, reminder_time)
        one_day_before = deadline_dt - timedelta(days=1)

        tasks.append({
            "user": st.session_state.user,
            "email": st.session_state.email,
            "task": task_name,
            "deadline": deadline_dt.strftime("%Y-%m-%d %H:%M"),
            "reminder": reminder_dt.strftime("%Y-%m-%d %H:%M"),
            "one_day_before": one_day_before.strftime("%Y-%m-%d %H:%M"),
            "status": "pending",
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M")
        })

        save_tasks(tasks)
        st.success("✅ Task added successfully")

# ================= HISTORY =================
elif page == "History":
    st.title("📜 Task History")

    tasks = load_tasks()
    user_tasks = [t for t in tasks if t["user"] == st.session_state.user]

    if not user_tasks:
        st.info("No tasks found")
    else:
        for t in user_tasks:
            st.markdown(f"""
**Task:** {t['task']}  
**Deadline:** {t['deadline']}  
**Reminder:** {t['reminder']}  
**Created:** {t['created_at']}  
**Status:** {t['status']}
---
""")

# ================= CONTACT =================
elif page == "Contact":
    st.title("📞 Contact")
    st.write("Developer: Naveen Raj")
    st.write("Email: naveenmadhan86@gmail.com")

# ================= REMINDER AGENT =================
tasks = load_tasks()
now = datetime.now()

for task in tasks:
    if task["status"] == "pending":
        reminder_time = datetime.strptime(task["reminder"], "%Y-%m-%d %H:%M")
        one_day_before = datetime.strptime(task["one_day_before"], "%Y-%m-%d %H:%M")

        if now >= reminder_time:
            send_email(
                task["email"],
                "⏰ Task Reminder",
                f"Task: {task['task']}\nDeadline: {task['deadline']}"
            )
            task["status"] = "reminded"

        elif now >= one_day_before:
            send_email(
                task["email"],
                "📅 Reminder: Deadline Tomorrow",
                f"Your task '{task['task']}' is due tomorrow.\nDeadline: {task['deadline']}"
            )
            task["status"] = "1-day-reminder"

save_tasks(tasks)
