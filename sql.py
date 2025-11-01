import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector

# ---------------------- Database Connection ---------------------- #
def connect_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",             # Change if needed
        password="Jaspreet",     # Your MySQL password
        database="student_management"
    )

# ---------------------- Functions ---------------------- #
def load_data():
    tree.delete(*tree.get_children())
    try:
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("SELECT roll_no, name, course, marks FROM students ORDER BY roll_no")
        for row in cursor.fetchall():
            tree.insert("", "end", values=row)
    except mysql.connector.Error as e:
        messagebox.showerror("Database Error", str(e))
    finally:
        try:
            conn.close()
        except:
            pass

def add_student():
    roll = roll_var.get().strip()
    name = name_var.get().strip()
    course = course_var.get().strip()
    marks = marks_var.get().strip()

    if not (roll and name and course and marks):
        messagebox.showwarning("Input Error", "All fields are required!")
        return

    # Convert numeric fields
    try:
        roll_i = int(roll)
        marks_i = int(marks)
    except ValueError:
        messagebox.showerror("Input Error", "Roll and Marks must be numbers.")
        return

    try:
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO students (roll_no, name, course, marks) VALUES (%s, %s, %s, %s)",
                       (roll_i, name, course, marks_i))
        conn.commit()
        messagebox.showinfo("Success", "Student added successfully!")
        clear_fields()
        load_data()
    except mysql.connector.IntegrityError:
        messagebox.showerror("Database Error", "Roll number already exists!")
    except mysql.connector.Error as e:
        messagebox.showerror("Database Error", str(e))
    finally:
        try:
            conn.close()
        except:
            pass

def delete_student():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Select", "Select a student to delete!")
        return
    roll = tree.item(selected[0])["values"][0]

    if messagebox.askyesno("Confirm Delete", f"Delete student with Roll No {roll}?"):
        try:
            conn = connect_db()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM students WHERE roll_no=%s", (roll,))
            conn.commit()
            messagebox.showinfo("Deleted", "Student deleted!")
            load_data()
        except mysql.connector.Error as e:
            messagebox.showerror("Database Error", str(e))
        finally:
            try:
                conn.close()
            except:
                pass

def update_student():
    roll = roll_var.get().strip()
    name = name_var.get().strip()
    course = course_var.get().strip()
    marks = marks_var.get().strip()

    if not roll:
        messagebox.showwarning("Input Error", "Enter Roll No to update!")
        return

    try:
        roll_i = int(roll)
        marks_i = int(marks) if marks != "" else None
    except ValueError:
        messagebox.showerror("Input Error", "Roll and Marks must be numbers.")
        return

    try:
        conn = connect_db()
        cursor = conn.cursor()
        # only update provided fields
        cursor.execute("UPDATE students SET name=%s, course=%s, marks=%s WHERE roll_no=%s",
                       (name, course, marks_i, roll_i))
        if cursor.rowcount == 0:
            messagebox.showwarning("Not Found", "No student found with that Roll No.")
        else:
            conn.commit()
            messagebox.showinfo("Updated", "Student record updated!")
            load_data()
    except mysql.connector.Error as e:
        messagebox.showerror("Database Error", str(e))
    finally:
        try:
            conn.close()
        except:
            pass

def search_student():
    q = search_var.get().strip()
    tree.delete(*tree.get_children())

    # if query empty -> show all
    if q == "":
        load_data()
        return

    try:
        conn = connect_db()
        cursor = conn.cursor()
        # Search by name, course or roll (cast roll_no to CHAR)
        sql = """
        SELECT roll_no, name, course, marks
        FROM students
        WHERE name LIKE %s
           OR course LIKE %s
           OR CAST(roll_no AS CHAR) LIKE %s
        ORDER BY roll_no
        """
        like_q = '%' + q + '%'
        cursor.execute(sql, (like_q, like_q, like_q))
        results = cursor.fetchall()
        if not results:
            messagebox.showinfo("No Results", "No student found matching your search.")
        for row in results:
            tree.insert("", "end", values=row)
    except mysql.connector.Error as e:
        messagebox.showerror("Database Error", str(e))
    finally:
        try:
            conn.close()
        except:
            pass

def on_tree_select(event):
    sel = tree.selection()
    if not sel:
        return
    row = tree.item(sel[0])["values"]
    # set values to entry fields
    roll_var.set(row[0])
    name_var.set(row[1])
    course_var.set(row[2])
    marks_var.set(row[3])

def clear_fields():
    roll_var.set("")
    name_var.set("")
    course_var.set("")
    marks_var.set("")
    search_var.set("")

# ---------------------- GUI Layout ---------------------- #
root = tk.Tk()
root.title("🎓 Student Management System (SQL)")
root.geometry("900x550")
root.config(bg="#f2f2f2")

tk.Label(root, text="STUDENT MANAGEMENT SYSTEM", font=("Arial", 20, "bold"),
         bg="#1a73e8", fg="white").pack(fill="x")

frame = tk.Frame(root, bg="#f2f2f2")
frame.pack(pady=10, padx=10, fill="x")

roll_var = tk.StringVar()
name_var = tk.StringVar()
course_var = tk.StringVar()
marks_var = tk.StringVar()
search_var = tk.StringVar()

# Row 0 inputs
tk.Label(frame, text="Roll No:", bg="#f2f2f2").grid(row=0, column=0, padx=6, pady=6, sticky="w")
tk.Entry(frame, textvariable=roll_var, width=18).grid(row=0, column=1, padx=6, pady=6)

tk.Label(frame, text="Name:", bg="#f2f2f2").grid(row=0, column=2, padx=6, pady=6, sticky="w")
tk.Entry(frame, textvariable=name_var, width=30).grid(row=0, column=3, padx=6, pady=6)

tk.Label(frame, text="Course:", bg="#f2f2f2").grid(row=1, column=0, padx=6, pady=6, sticky="w")
tk.Entry(frame, textvariable=course_var, width=18).grid(row=1, column=1, padx=6, pady=6)

tk.Label(frame, text="Marks:", bg="#f2f2f2").grid(row=1, column=2, padx=6, pady=6, sticky="w")
tk.Entry(frame, textvariable=marks_var, width=10).grid(row=1, column=3, padx=6, pady=6, sticky="w")

# Search box
tk.Label(frame, text="Search (Roll/Name/Course):", bg="#f2f2f2").grid(row=2, column=0, padx=6, pady=6, sticky="w")
tk.Entry(frame, textvariable=search_var, width=40).grid(row=2, column=1, columnspan=2, padx=6, pady=6, sticky="w")
tk.Button(frame, text="Search", bg="#1a73e8", fg="white", width=12, command=search_student).grid(row=2, column=3, padx=6, pady=6)
tk.Button(frame, text="Show All", bg="#34a853", fg="white", width=12, command=load_data).grid(row=2, column=4, padx=6, pady=6)

# Buttons
btn_frame = tk.Frame(root, bg="#f2f2f2")
btn_frame.pack(pady=8)

tk.Button(btn_frame, text="Add", bg="green", fg="white", width=12, command=add_student).grid(row=0, column=0, padx=6)
tk.Button(btn_frame, text="Update", bg="orange", fg="white", width=12, command=update_student).grid(row=0, column=1, padx=6)
tk.Button(btn_frame, text="Delete", bg="red", fg="white", width=12, command=delete_student).grid(row=0, column=2, padx=6)
tk.Button(btn_frame, text="Clear Fields", bg="gray", fg="white", width=12, command=clear_fields).grid(row=0, column=3, padx=6)

# Treeview (table)
columns = ("roll", "name", "course", "marks")
tree = ttk.Treeview(root, columns=columns, show="headings", height=15)
for col in columns:
    tree.heading(col, text=col.title())
    tree.column(col, width=200 if col=="name" else 100, anchor="center")
tree.pack(fill="both", expand=True, padx=10, pady=10)

tree.bind("<<TreeviewSelect>>", on_tree_select)

# initial load
load_data()

root.mainloop()
