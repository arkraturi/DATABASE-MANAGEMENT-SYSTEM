import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox


conn = sqlite3.connect("student_database.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    roll INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    class_name TEXT,
    section TEXT,
    physics REAL DEFAULT 0,
    chemistry REAL DEFAULT 0,
    mathematics REAL DEFAULT 0,
    english REAL DEFAULT 0,
    computer_science REAL DEFAULT 0
)
""")
conn.commit()

SUBJECTS = [
    "Physics", "Chemistry", "Mathematics",
    "English", "Computer Science"
]

COLUMNS = (
    "roll", "name", "class_name", "section",
    "physics", "chemistry", "mathematics",
    "english", "computer_science"
)


def analyze_student(marks):
    average = sum(marks) / len(marks)

    if average >= 90:
        performance = "Excellent"
    elif average >= 75:
        performance = "Very Good"
    elif average >= 60:
        performance = "Good"
    elif average >= 40:
        performance = "Average"
    else:
        performance = "Needs Improvement"

    weakest_index = marks.index(min(marks))
    weakest_subject = SUBJECTS[weakest_index]

    recommendations = {
        "Physics": "Revise numerical problems and practise conceptual questions.",
        "Chemistry": "Focus on NCERT concepts, reactions and regular revision.",
        "Mathematics": "Practise problem-solving and revise important formulas.",
        "English": "Improve reading comprehension and writing practice.",
        "Computer Science": "Practise Python programming and SQL queries."
    }

    if average >= 90:
        advice = "Maintain your performance and attempt advanced questions."
    elif average >= 75:
        advice = "Revise difficult concepts and practise regularly."
    elif average >= 60:
        advice = "Create a consistent study schedule and solve practice papers."
    else:
        advice = "Strengthen basic concepts and seek help with difficult topics."

    return average, performance, weakest_subject, recommendations[weakest_subject], advice


def calculate_grade(percentage):
    if percentage >= 90:
        return "A1"
    elif percentage >= 80:
        return "A2"
    elif percentage >= 70:
        return "B1"
    elif percentage >= 60:
        return "B2"
    elif percentage >= 50:
        return "C1"
    elif percentage >= 40:
        return "C2"
    else:
        return "Needs Improvement"


root = tk.Tk()
root.title("AI Student Database Management System")
root.geometry("1150x750")
root.configure(bg="#eef2f7")

style = ttk.Style()
style.theme_use("clam")
style.configure("Treeview", rowheight=28)
style.configure("Treeview.Heading", font=("Arial", 10, "bold"))
style.configure("TButton", font=("Arial", 10))


title = tk.Label(
    root,
    text="AI STUDENT DATABASE MANAGEMENT SYSTEM",
    font=("Arial", 19, "bold"),
    bg="#243b55",
    fg="white",
    pady=18
)
title.pack(fill="x")


dashboard = tk.Frame(root, bg="#eef2f7")
dashboard.pack(fill="x", padx=15, pady=10)

total_label = tk.Label(
    dashboard, font=("Arial", 12, "bold"),
    bg="#dce6f1", padx=20, pady=12
)
total_label.pack(side="left", padx=5)

average_label = tk.Label(
    dashboard, font=("Arial", 12, "bold"),
    bg="#dce6f1", padx=20, pady=12
)
average_label.pack(side="left", padx=5)


form = tk.LabelFrame(
    root, text="Student Information",
    font=("Arial", 12, "bold"),
    bg="#eef2f7", padx=12, pady=10
)
form.pack(fill="x", padx=15, pady=8)

entries = {}

fields = [
    ("Roll Number", "roll"),
    ("Student Name", "name"),
    ("Class", "class_name"),
    ("Section", "section"),
    ("Physics", "physics"),
    ("Chemistry", "chemistry"),
    ("Mathematics", "mathematics"),
    ("English", "english"),
    ("Computer Science", "computer_science")
]

for i, (label, key) in enumerate(fields):
    row = i // 3
    col = (i % 3) * 2

    tk.Label(
        form, text=label, bg="#eef2f7",
        font=("Arial", 10)
    ).grid(row=row, column=col, padx=8, pady=7, sticky="w")

    entry = tk.Entry(form, width=22, font=("Arial", 10))
    entry.grid(row=row, column=col + 1, padx=8, pady=7)
    entries[key] = entry


table_frame = tk.LabelFrame(
    root, text="Student Records",
    font=("Arial", 12, "bold"),
    bg="#eef2f7", padx=10, pady=10
)
table_frame.pack(fill="both", expand=True, padx=15, pady=8)

columns = (
    "roll", "name", "class_name", "section",
    "physics", "chemistry", "mathematics",
    "english", "computer_science"
)

tree = ttk.Treeview(
    table_frame, columns=columns,
    show="headings", height=10
)

headings = [
    "Roll No.", "Name", "Class", "Section",
    "Physics", "Chemistry", "Maths",
    "English", "Computer Science"
]

for col, heading in zip(columns, headings):
    tree.heading(col, text=heading)
    tree.column(col, width=115, anchor="center")

scrollbar = ttk.Scrollbar(
    table_frame, orient="vertical",
    command=tree.yview
)
tree.configure(yscrollcommand=scrollbar.set)

tree.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")


def refresh_records():
    for item in tree.get_children():
        tree.delete(item)

    cursor.execute("SELECT * FROM students ORDER BY roll")
    records = cursor.fetchall()

    for record in records:
        tree.insert("", "end", values=record)

    total_label.config(text=f"Total Students: {len(records)}")

    if records:
        marks = [
            sum(float(record[i] or 0) for i in range(4, 9)) / 5
            for record in records
        ]
        class_average = sum(marks) / len(marks)
    else:
        class_average = 0

    average_label.config(
        text=f"Class Average: {class_average:.2f}%"
    )


def clear_fields():
    for entry in entries.values():
        entry.delete(0, tk.END)


def get_student_data():
    try:
        roll = int(entries["roll"].get())
        name = entries["name"].get().strip()
        class_name = entries["class_name"].get().strip()
        section = entries["section"].get().strip()

        if not name or not class_name or not section:
            raise ValueError("Please fill in all student details.")

        marks = []

        for key in COLUMNS[4:]:
            value = float(entries[key].get())

            if not 0 <= value <= 100:
                raise ValueError("Marks must be between 0 and 100.")

            marks.append(value)

        return (
            roll, name, class_name, section,
            *marks
        )

    except ValueError as error:
        messagebox.showerror("Input Error", str(error))
        return None


def add_student():
    data = get_student_data()

    if data is None:
        return

    try:
        cursor.execute("""
        INSERT INTO students VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, data)

        conn.commit()
        refresh_records()
        clear_fields()

        messagebox.showinfo(
            "Success", "Student added successfully!"
        )

    except sqlite3.IntegrityError:
        messagebox.showerror(
            "Error", "This roll number already exists."
        )


def select_student(event):
    selected = tree.focus()

    if not selected:
        return

    values = tree.item(selected, "values")

    clear_fields()

    for key, value in zip(COLUMNS, values):
        entries[key].insert(0, value)


def update_student():
    data = get_student_data()

    if data is None:
        return

    try:
        cursor.execute("""
        UPDATE students SET
        name=?, class_name=?, section=?,
        physics=?, chemistry=?, mathematics=?,
        english=?, computer_science=?
        WHERE roll=?
        """, (
            data[1], data[2], data[3],
            *data[4:], data[0]
        ))

        if cursor.rowcount == 0:
            messagebox.showwarning(
                "Not Found", "Student record not found."
            )
            return

        conn.commit()
        refresh_records()
        clear_fields()

        messagebox.showinfo(
            "Success", "Student record updated!"
        )

    except sqlite3.Error as error:
        messagebox.showerror("Database Error", str(error))


def delete_student():
    roll = entries["roll"].get()

    if not roll.isdigit():
        messagebox.showerror(
            "Error", "Enter a valid roll number."
        )
        return

    answer = messagebox.askyesno(
        "Confirm Delete",
        "Are you sure you want to delete this student?"
    )

    if answer:
        cursor.execute(
            "DELETE FROM students WHERE roll=?",
            (int(roll),)
        )

        conn.commit()
        refresh_records()
        clear_fields()

        messagebox.showinfo(
            "Success", "Student deleted successfully!"
        )


def ai_analysis():
    roll = entries["roll"].get()

    if not roll.isdigit():
        messagebox.showerror(
            "Error", "Select a student first."
        )
        return

    cursor.execute(
        "SELECT * FROM students WHERE roll=?",
        (int(roll),)
    )

    record = cursor.fetchone()

    if record is None:
        messagebox.showerror(
            "Error", "Student record not found."
        )
        return

    marks = [float(x) for x in record[4:9]]

    average, performance, weakest, recommendation, advice = (
        analyze_student(marks)
    )

    grade = calculate_grade(average)

    result = tk.Toplevel(root)
    result.title("AI Performance Analysis")
    result.geometry("520x430")
    result.configure(bg="#eef2f7")

    tk.Label(
        result,
        text="AI ACADEMIC PERFORMANCE REPORT",
        font=("Arial", 15, "bold"),
        bg="#243b55", fg="white", pady=15
    ).pack(fill="x")

    report = f"""
Student Name: {record[1]}
Roll Number: {record[0]}

Overall Percentage: {average:.2f}%
Grade: {grade}
Performance: {performance}

Subject-wise Marks:
"""

    for subject, mark in zip(SUBJECTS, marks):
        report += f"\n{subject}: {mark}/100"

    report += f"""

AI IDENTIFIED WEAK SUBJECT:
{weakest}

RECOMMENDATION:
{recommendation}

GENERAL STUDY ADVICE:
{advice}
"""

    tk.Label(
        result, text=report,
        font=("Arial", 11),
        justify="left", bg="#eef2f7",
        padx=20, pady=15, anchor="w"
    ).pack(fill="both", expand=True)


def search_student():
    search_window = tk.Toplevel(root)
    search_window.title("Search Student")
    search_window.geometry("350x180")
    search_window.configure(bg="#eef2f7")

    tk.Label(
        search_window, text="Enter Roll Number:",
        font=("Arial", 11), bg="#eef2f7"
    ).pack(pady=15)

    search_entry = tk.Entry(search_window, font=("Arial", 11))
    search_entry.pack()

    def find_record():
        roll = search_entry.get()

        if not roll.isdigit():
            messagebox.showerror(
                "Error", "Enter a valid roll number."
            )
            return

        cursor.execute(
            "SELECT * FROM students WHERE roll=?",
            (int(roll),)
        )

        record = cursor.fetchone()

        if record:
            clear_fields()

            for key, value in zip(COLUMNS, record):
                entries[key].insert(0, value)

            tree.selection_remove(tree.selection())

            for item in tree.get_children():
                if int(tree.item(item, "values")[0]) == int(roll):
                    tree.selection_set(item)
                    tree.focus(item)
                    tree.see(item)
                    break

            search_window.destroy()
        else:
            messagebox.showinfo(
                "Search", "No student found."
            )

    tk.Button(
        search_window, text="Search",
        command=find_record, bg="#243b55",
        fg="white", padx=15
    ).pack(pady=15)


buttons = tk.Frame(root, bg="#eef2f7")
buttons.pack(pady=12)

button_data = [
    ("Add Student", add_student),
    ("Update", update_student),
    ("Delete", delete_student),
    ("Search", search_student),
    ("AI Analysis", ai_analysis),
    ("Clear", clear_fields)
]

for text, command in button_data:
    tk.Button(
        buttons, text=text,
        command=command,
        font=("Arial", 10, "bold"),
        bg="#243b55", fg="white",
        padx=12, pady=8, cursor="hand2"
    ).pack(side="left", padx=5)


tree.bind("<<TreeviewSelect>>", select_student)

refresh_records()


def close_application():
    conn.commit()
    conn.close()
    root.destroy()


root.protocol("WM_DELETE_WINDOW", close_application)

root.mainloop()
