import tkinter as tk
from tkinter import messagebox, ttk, filedialog
import csv
import os
from PIL import Image, ImageDraw, ImageFont

# GLOBALS
students = {}
current_teacher = None

# ------------------------ TEACHER ACCOUNT FUNCTIONS ------------------------
def save_teacher_account(name, password):
    with open("teachers.csv", "a", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([name, password])

def teacher_exists(name):
    if not os.path.exists("teachers.csv"):
        return False
    with open("teachers.csv", "r") as file:
        reader = csv.reader(file)
        for row in reader:
            if row and row[0] == name:
                return True
    return False

def validate_login(name, password):
    if not os.path.exists("teachers.csv"):
        return False
    with open("teachers.csv", "r") as file:
        reader = csv.reader(file)
        for row in reader:
            if row and row[0] == name and row[1] == password:
                return True
    return False

# ------------------------ STUDENT DATA ------------------------
def save_students():
    if not current_teacher:
        return
    filename = f"students_{current_teacher}.csv"
    with open(filename, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["ID", "Name", "P1", "P2", "P3"])
        for student_id, data in students.items():
            p1, p2, p3 = data["scores"]
            writer.writerow([student_id, data["name"], p1, p2, p3])

def load_students():
    global students
    students = {}
    if not current_teacher:
        return
    filename = f"students_{current_teacher}.csv"
    if not os.path.exists(filename):
        return
    with open(filename, "r") as file:
        reader = csv.reader(file)
        next(reader, None)
        for row in reader:
            if len(row) == 5:
                student_id, name, p1, p2, p3 = row
                scores = [
                    float(p1) if p1 else "",
                    float(p2) if p2 else "",
                    float(p3) if p3 else ""
                ]
                students[student_id] = {"name": name, "scores": scores}

# ------------------------ VALIDATION ------------------------
def valid_teacher_name(name):
    return bool(name.isalnum())

def valid_teacher_password(pw):
    if len(pw) < 8:
        return False
    if not pw[0].isupper():
        return False
    if not any(c.isdigit() for c in pw):
        return False
    return True

def valid_student_name(name):
    return bool(name.replace(" ", "").isalpha())

def valid_grade(value):
    if value == "":
        return True
    try:
        num = float(value)
    except:
        return False
    if "." in value and len(value.split(".")[1]) > 2:
        return False
    if num < 0 or num > 100:
        return False
    return True

def student_id_validator(value):
    if value == "":
        return True
    if len(value) > 17:
        return False
    return all(c.isdigit() or c == "-" for c in value)

# ------------------------ MAIN SYSTEM WINDOW ------------------------
def open_main_system():
    load_students()
    main = tk.Tk()
    main.title("Academic Grade Viewer System")
    main.geometry("1100x600")
    main.configure(bg="#F0F4F8")

    vcmd_grade = main.register(valid_grade)
    vcmd_id = main.register(student_id_validator)

    # ------------------------ TOP BAR ------------------------
    top_frame = tk.Frame(main, bg="#1A237E", height=60)
    top_frame.pack(side="top", fill="x")
    tk.Label(top_frame, text=f"Academic Grade Viewer System - {current_teacher}",
             font=("Arial", 16, "bold"), bg="#1A237E", fg="white").pack(side="left", padx=20, pady=15)

    def logout():
        save_students()
        main.destroy()
        open_login_register_window()
    tk.Button(top_frame, text="Logout", bg="#F44336", fg="white",
              font=("Arial",12,"bold"), command=logout).pack(side="right", padx=20, pady=10)

    # ------------------------ LEFT PANEL ------------------------
    left_frame = tk.Frame(main, bg="#FFFFFF", bd=2, relief="ridge", padx=15, pady=15)
    left_frame.pack(side="left", fill="y", padx=10, pady=10)
    tk.Label(left_frame, text="Record / Encode Grades",
             font=("Arial", 16, "bold"), bg="#FFFFFF", fg="#1A237E").pack(pady=10)

    tk.Label(left_frame, text="Student ID:", bg="#FFFFFF").pack(anchor="w")
    entry_id = tk.Entry(left_frame, width=25, validate="key", validatecommand=(vcmd_id,"%P"))
    entry_id.pack(pady=5)

    tk.Label(left_frame, text="Student Name:", bg="#FFFFFF").pack(anchor="w")
    entry_name = tk.Entry(left_frame, width=25)
    entry_name.pack(pady=5)

    def add_student():
        student_id = entry_id.get()
        name = entry_name.get()
        if not student_id or not name:
            messagebox.showerror("Error", "Student ID and Name are required!")
            return
        if not valid_student_name(name):
            messagebox.showerror("Error", "Name must contain letters only!")
            return
        if student_id in students:
            messagebox.showerror("Error", "Student ID already exists!")
            return
        for sid, data in students.items():
            if data["name"] == name:
                messagebox.showerror("Error", "Student name already exists!")
                return
        students[student_id] = {"name": name, "scores": ["", "", ""]}
        update_table()
        messagebox.showinfo("Success", f"Student {name} added!")
        entry_id.delete(0, tk.END)
        entry_name.delete(0, tk.END)

    tk.Button(left_frame, text="Add Student", width=20, bg="#4CAF50", fg="white",
              command=add_student).pack(pady=10)

    # GRADE INPUTS
    tk.Label(left_frame, text="P1 Grade:", bg="#FFFFFF").pack(anchor="w")
    entry_p1 = tk.Entry(left_frame, width=25, validate="key", validatecommand=(vcmd_grade,"%P"))
    entry_p1.pack(pady=5)

    tk.Label(left_frame, text="P2 Grade:", bg="#FFFFFF").pack(anchor="w")
    entry_p2 = tk.Entry(left_frame, width=25, validate="key", validatecommand=(vcmd_grade,"%P"))
    entry_p2.pack(pady=5)

    tk.Label(left_frame, text="P3 Grade:", bg="#FFFFFF").pack(anchor="w")
    entry_p3 = tk.Entry(left_frame, width=25, validate="key", validatecommand=(vcmd_grade,"%P"))
    entry_p3.pack(pady=5)

    def add_or_update_grades(update=False):
        student_id = entry_id.get()
        if student_id not in students:
            messagebox.showerror("Error", "Student ID not found!")
            return
        p1 = entry_p1.get()
        p2 = entry_p2.get()
        p3 = entry_p3.get()
        if not valid_grade(p1) or not valid_grade(p2) or not valid_grade(p3):
            messagebox.showerror("Error", "Invalid grade format!")
            return
        if p1!="": students[student_id]["scores"][0] = round(float(p1),2)
        if p2!="": students[student_id]["scores"][1] = round(float(p2),2)
        if p3!="": students[student_id]["scores"][2] = round(float(p3),2)
        update_table()
        messagebox.showinfo("Updated", f"{students[student_id]['name']}'s grades updated!")

    tk.Button(left_frame, text="Add / Update Grades", width=20,
              bg="#2196F3", fg="white", command=lambda:add_or_update_grades(True)).pack(pady=10)

    tk.Label(left_frame, text="Search Student ID:", bg="#FFFFFF").pack(anchor="w")
    entry_search = tk.Entry(left_frame, width=25)
    entry_search.pack(pady=5)

    def search_student():
        student_id = entry_search.get()
        if student_id not in students:
            messagebox.showerror("Error", "Student ID not found!")
            return
        entry_id.delete(0, tk.END)
        entry_id.insert(0, student_id)
        entry_name.delete(0, tk.END)
        entry_name.insert(0, students[student_id]["name"])
        entry_p1.delete(0, tk.END)
        entry_p1.insert(0, students[student_id]["scores"][0])
        entry_p2.delete(0, tk.END)
        entry_p2.insert(0, students[student_id]["scores"][1])
        entry_p3.delete(0, tk.END)
        entry_p3.insert(0, students[student_id]["scores"][2])

    tk.Button(left_frame, text="Search", width=20, bg="#2196F3",
              fg="white", command=search_student).pack(pady=5)

    def delete_student():
        selected = grade_table.selection()
        if selected:
            for sel in selected:
                values = grade_table.item(sel, "values")
                if values:
                    student_id = values[0]
                    if student_id in students:
                        del students[student_id]
            update_table()
            messagebox.showinfo("Deleted", "Selected student record(s) deleted.")
            return

        student_id = entry_search.get()
        if student_id in students:
            del students[student_id]
            update_table()
            messagebox.showinfo("Deleted","Student record deleted.")
        else:
            messagebox.showerror("Error","Student ID not found!")

    tk.Button(left_frame, text="Delete Student", width=20, bg="#F44336",
              fg="white", command=delete_student).pack(pady=10)

    # ------------------------ RIGHT PANEL / TABLE ------------------------
    right_frame = tk.Frame(main, bg="#FFFFFF", bd=2, relief="ridge", padx=10, pady=10)
    right_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)
    tk.Label(right_frame, text="Student Grade Records",
             font=("Arial",16,"bold"), bg="#FFFFFF", fg="#1A237E").pack(pady=10)

    # UPDATED COLUMNS WITH STATUS
    columns = ("ID","Name","P1","P2","P3","Average","Status")
    grade_table = ttk.Treeview(right_frame, columns=columns, show="headings", height=20)
    for col in columns:
        grade_table.heading(col, text=col)
        grade_table.column(col, width=120, anchor="center")
    grade_table.pack(fill="both", expand=True)

    # ------------------------ UPDATE TABLE ------------------------
    def update_table():
        for row in grade_table.get_children():
            grade_table.delete(row)
        for student_id, data in students.items():
            p1, p2, p3 = data["scores"]

            if p1 != "" and p2 != "" and p3 != "":
                avg = (p1 + p2 + p3) / 3
                avg_str = f"{avg:.2f}"
                status = "Pass" if avg >= 50 else "Fail"
            else:
                avg_str = ""
                status = ""

            grade_table.insert("", "end",
                               values=(student_id, data["name"], p1, p2, p3, avg_str, status))

    update_table()

    # ------------------------ TABLE CLICK BEHAVIOR ------------------------
    def on_table_click(event):
        region = grade_table.identify("region", event.x, event.y)
        if region == "cell":
            selected = grade_table.identify_row(event.y)
            if selected:
                values = grade_table.item(selected, "values")
                if values:
                    student_id, name, p1, p2, p3, avg, status = values
                    entry_id.delete(0, tk.END)
                    entry_id.insert(0, student_id)
                    entry_name.delete(0, tk.END)
                    entry_name.insert(0, name)
                    entry_p1.delete(0, tk.END)
                    entry_p1.insert(0, p1)
                    entry_p2.delete(0, tk.END)
                    entry_p2.insert(0, p2)
                    entry_p3.delete(0, tk.END)
                    entry_p3.insert(0, p3)
        else:
            grade_table.selection_remove(grade_table.selection())
            entry_id.delete(0, tk.END)
            entry_name.delete(0, tk.END)
            entry_p1.delete(0, tk.END)
            entry_p2.delete(0, tk.END)
            entry_p3.delete(0, tk.END)

    grade_table.bind("<Button-1>", on_table_click)

    # ------------------------ EXPORT TABLE AS PNG ------------------------
    def export_table_as_png():
        if not students:
            messagebox.showerror("Error","No student data to export!")
            return
        filepath = filedialog.asksaveasfilename(defaultextension=".png",
                                                filetypes=[("PNG files","*.png")])
        if not filepath:
            return

        row_height = 30
        col_widths = [150, 200, 100, 100, 100, 100, 100]
        width = sum(col_widths) + 20
        height = (len(students)+1) * row_height + 20

        img = Image.new("RGB", (width, height), color="white")
        draw = ImageDraw.Draw(img)

        try:
            font = ImageFont.truetype("arial.ttf", 14)
        except:
            font = ImageFont.load_default()

        x = 10; y = 10

        # UPDATED HEADER
        png_columns = ("ID","Name","P1","P2","P3","Average","Status")

        for i, col in enumerate(png_columns):
            draw.text((x, y), col, fill="black", font=font)
            x += col_widths[i]

        y += row_height

        for student_id, data in students.items():
            x = 10
            p1, p2, p3 = data["scores"]

            if p1 != "" and p2 != "" and p3 != "":
                avg = (p1 + p2 + p3) / 3
                avg_str = f"{avg:.2f}"
                status = "Pass" if avg >= 50 else "Fail"
            else:
                avg_str = ""
                status = ""

            row = [student_id, data["name"], str(p1), str(p2), str(p3), avg_str, status]

            for i, val in enumerate(row):
                draw.text((x, y), val, fill="black", font=font)
                x += col_widths[i]

            y += row_height

        img.save(filepath)
        messagebox.showinfo("Success", f"Student list exported to {filepath}")

    tk.Button(right_frame, text="Export List as PNG", bg="#4CAF50", fg="white",
              width=20, command=export_table_as_png).pack(pady=10)

    main.mainloop()

# ------------------------ LOGIN + REGISTER WINDOW ------------------------
def open_login_register_window():
    root = tk.Tk()
    root.title("Teacher Login / Register")
    root.geometry("450x500")
    root.configure(bg="#F0F4F8")

    login_frame = tk.Frame(root, bg="#F0F4F8")
    register_frame = tk.Frame(root, bg="#F0F4F8")
    for frame in (login_frame, register_frame):
        frame.place(relwidth=1, relheight=1)

    # LOGIN FRAME
    tk.Label(login_frame, text="Teacher Login", font=("Arial",16,"bold"), bg="#F0F4F8").pack(pady=20)
    tk.Label(login_frame, text="Username:", bg="#F0F4F8").pack()
    login_name = tk.Entry(login_frame, width=30)
    login_name.pack(pady=5)

    tk.Label(login_frame, text="Password:", bg="#F0F4F8").pack()
    login_pass = tk.Entry(login_frame, width=30, show="*")
    login_pass.pack(pady=5)

    show_pw = tk.BooleanVar()
    tk.Checkbutton(login_frame, text="Show Password", variable=show_pw,
                   command=lambda: login_pass.config(show="" if show_pw.get() else "*"),
                   bg="#F0F4F8").pack(pady=5)

    def login_action():
        global current_teacher
        name = login_name.get()
        pw = login_pass.get()
        if not validate_login(name,pw):
            messagebox.showerror("Error","Wrong username or password!")
            return
        current_teacher = name
        root.destroy()
        open_main_system()

    tk.Button(login_frame, text="Login", width=20, bg="#1E88E5", fg="white",
              command=login_action).pack(pady=10)

    tk.Button(login_frame, text="Go to Register", width=20, bg="#43A047", fg="white",
              command=lambda: register_frame.tkraise()).pack(pady=5)

    # REGISTER FRAME
    tk.Label(register_frame, text="Teacher Registration", font=("Arial",16,"bold"),
             bg="#F0F4F8").pack(pady=15)

    tk.Label(register_frame, text="Username:", bg="#F0F4F8").pack()
    entry_user = tk.Entry(register_frame, width=30)
    entry_user.pack(pady=5)

    tk.Label(register_frame, text="Password:", bg="#F0F4F8").pack()
    entry_pw = tk.Entry(register_frame, width=30, show="*")
    entry_pw.pack(pady=5)

    guide = (
        "Password must:\n"
        "• Start with a CAPITAL letter\n"
        "• Contain at least 1 number\n"
        "• Be at least 8 characters long"
    )
    tk.Label(register_frame, text=guide, bg="#F0F4F8", fg="gray",
             font=("Arial",9), justify="left").pack()

    tk.Label(register_frame, text="Confirm Password:", bg="#F0F4F8").pack()
    entry_confirm = tk.Entry(register_frame, width=30, show="*")
    entry_confirm.pack(pady=5)

    show_pw2 = tk.BooleanVar()
    tk.Checkbutton(register_frame, text="Show Password", variable=show_pw2,
                   command=lambda: entry_pw.config(show="" if show_pw2.get() else "*"),
                   bg="#F0F4F8").pack(pady=5)

    def register_account():
        name = entry_user.get()
        pw = entry_pw.get()
        confirm = entry_confirm.get()

        if not name or not pw:
            messagebox.showerror("Error","All fields are required!")
            return

        if not valid_teacher_name(name):
            messagebox.showerror("Error","Username can only contain letters and numbers!")
            return

        if not valid_teacher_password(pw):
            messagebox.showerror("Error","Password format invalid!\nCheck the password guide.")
            return

        if pw != confirm:
            messagebox.showerror("Error","Passwords do not match!")
            return

        if teacher_exists(name):
            messagebox.showerror("Error","Teacher already registered!")
            return

        save_teacher_account(name, pw)
        messagebox.showinfo("Success","Account created successfully!")
        login_frame.tkraise()

    tk.Button(register_frame, text="Register", width=20, bg="#43A047", fg="white",
              command=register_account).pack(pady=10)

    tk.Button(register_frame, text="Back to Login", width=20, bg="#1E3FE5", fg="white",
              command=lambda: login_frame.tkraise()).pack(pady=5)

    login_frame.tkraise()
    root.mainloop()

# ------------------------ START PROGRAM ------------------------
open_login_register_window()
