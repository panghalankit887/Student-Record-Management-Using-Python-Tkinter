import tkinter as tk
from tkinter import ttk, messagebox
import csv, os
import matplotlib.pyplot as plt

FILE = "students.csv"

# ---------------- CSV FUNCTIONS ----------------
def load_data():
    if not os.path.exists(FILE):
        with open(FILE, "w", newline="") as f:
            csv.writer(f).writerow(["ID","Name","Subject","Marks"])

    data = []
    with open(FILE, "r") as f:
        for row in csv.reader(f):
            if len(row)==4 and row[0]!="ID":
                data.append(row)
    return data

def save_data(data):
    with open(FILE, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ID","Name","Subject","Marks"])
        w.writerows(data)

# ---------------- MAIN APP ----------------
class StudentApp:
    def __init__(self, root):
        self.root = root
        self.root.title("📘 Student Marks Manager")
        self.root.geometry("980x620")
        self.root.config(bg="#dbeafe")

        tk.Label(root, text="📘 Student Marks Manager", font=("Segoe UI", 24, "bold"),
                 bg="#1e3a8a", fg="white", pady=8).pack(fill="x")

        # Search Bar
        s_frame = tk.Frame(root, bg="#dbeafe")
        s_frame.pack(pady=10)

        tk.Label(s_frame, text="🔍 Search Name:", font=("Segoe UI", 11, "bold"), bg="#dbeafe").grid(row=0,column=0)
        self.search_entry = tk.Entry(s_frame, font=("Segoe UI", 11), width=28)
        self.search_entry.grid(row=0, column=1, padx=5)

        ttk.Button(s_frame, text="Search", command=self.search).grid(row=0, column=2, padx=5)
        ttk.Button(s_frame, text="Reset", command=self.load_table).grid(row=0, column=3, padx=5)

        # Input Fields
        form = tk.Frame(root, bg="#dbeafe")
        form.pack(pady=5)

        self.entries = {}
        for i,f in enumerate(["ID","Name","Subject","Marks"]):
            tk.Label(form, text=f, font=("Segoe UI",11,"bold"), bg="#dbeafe").grid(row=0,column=i)
            e = tk.Entry(form, font=("Segoe UI", 11), width=18)
            e.grid(row=1, column=i, padx=4)
            self.entries[f] = e

        # Buttons
        btn = tk.Frame(root, bg="#dbeafe")
        btn.pack(pady=10)

        style = ttk.Style()
        style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=6)

        ttk.Button(btn, text="Add", command=self.add).grid(row=0, column=0, padx=6)
        ttk.Button(btn, text="Update", command=self.update).grid(row=0, column=1, padx=6)
        ttk.Button(btn, text="Delete", command=self.delete).grid(row=0, column=2, padx=6)
        ttk.Button(btn, text="📊 Graphs", command=self.open_graph_window).grid(row=0, column=3, padx=6)

        # Table
        columns = ("ID","Name","Subject","Marks")
        self.tree = ttk.Treeview(root, columns=columns, show="headings", height=15)
        for c in columns:
            self.tree.heading(c, text=c)
            self.tree.column(c, anchor="center", width=200)
        self.tree.pack(fill="x", pady=10)
        self.tree.bind("<ButtonRelease-1>", self.select_row)

        self.load_table()

    # ---------------- TABLE FUNCTIONS ----------------
    def load_table(self):
        self.tree.delete(*self.tree.get_children())
        for row in load_data():
            self.tree.insert("", tk.END, values=row)

    def search(self):
        name = self.search_entry.get().lower()
        self.tree.delete(*self.tree.get_children())
        for r in load_data():
            if name in r[1].lower():
                self.tree.insert("", tk.END, values=r)

    def select_row(self, event):
        item = self.tree.focus()
        data = self.tree.item(item)["values"]
        if len(data)!=4: return
        for f, v in zip(self.entries.keys(), data):
            self.entries[f].delete(0, tk.END)
            self.entries[f].insert(0, v)

    # ---------------- CRUD ----------------
    def add(self):
        vals = [e.get() for e in self.entries.values()]
        if "" in vals:
            return messagebox.showwarning("Warning","Fill all fields")
        try: int(vals[3])
        except: return messagebox.showerror("Error","Marks must be number")
        data = load_data()
        data.append(vals)
        save_data(data)
        self.load_table()

    def update(self):
        if not self.tree.focus():
            return messagebox.showwarning("Error","Select row")
        vals = [e.get() for e in self.entries.values()]
        try: int(vals[3])
        except: return messagebox.showerror("Error","Marks numeric")
        data = load_data()
        data[self.tree.index(self.tree.focus())] = vals
        save_data(data)
        self.load_table()

    def delete(self):
        if not self.tree.focus():
            return messagebox.showwarning("Error","Select row")
        data = load_data()
        data.pop(self.tree.index(self.tree.focus()))
        save_data(data)
        self.load_table()

    # ---------------- GRAPH WINDOW ----------------
    def open_graph_window(self):
        win = tk.Toplevel(self.root)
        win.title("📊 Select Graph Type")
        win.geometry("320x330")
        win.config(bg="#e0f2fe")

        tk.Label(win, text="Select Graph Type", font=("Segoe UI", 16, "bold"),
                 bg="#0284c7", fg="white").pack(fill="x", pady=6)

        graph_types = [
            ("Bar Chart", self.plot_bar),
            ("Line Chart", self.plot_line),
            ("Pie Chart", self.plot_pie),
            ("Scatter Plot", self.plot_scatter),
            ("Histogram", self.plot_hist)
        ]

        for name, func in graph_types:
            ttk.Button(win, text=name, command=func).pack(pady=8, fill="x", padx=20)

    # ---------------- GRAPH HELPERS ----------------
    def get_student_data(self):
        name = self.entries["Name"].get()
        if not name:
            messagebox.showinfo("Error", "Select a student")
            return None
        
        subs, marks = [], []
        for r in load_data():
            if r[1] == name:
                subs.append(r[2])
                marks.append(int(r[3]))

        if not subs:
            messagebox.showerror("Error","No data for student")
            return None

        return name, subs, marks

    # ---------------- GRAPH PLOTS ----------------
    def plot_bar(self):
        data = self.get_student_data()
        if not data: return
        name, subs, marks = data
        plt.figure(figsize=(6,4))
        plt.title(f"{name} - Bar Chart")
        plt.bar(subs, marks)
        plt.ylabel("Marks")
        plt.show()

    def plot_line(self):
        data = self.get_student_data()
        if not data: return
        name, subs, marks = data
        plt.figure(figsize=(6,4))
        plt.title(f"{name} - Line Chart")
        plt.plot(subs, marks, marker="o")
        plt.ylabel("Marks")
        plt.show()

    def plot_pie(self):
        data = self.get_student_data()
        if not data: return
        name, subs, marks = data
        plt.figure(figsize=(6,6))
        plt.title(f"{name} - Pie Chart")
        plt.pie(marks, labels=subs, autopct="%1.1f%%")
        plt.show()

    def plot_scatter(self):
        data = self.get_student_data()
        if not data: return
        name, subs, marks = data
        plt.figure(figsize=(6,4))
        plt.title(f"{name} - Scatter Plot")
        plt.scatter(subs, marks, s=100, marker="o")
        plt.ylabel("Marks")
        plt.show()

    def plot_hist(self):
        data = self.get_student_data()
        if not data: return
        name, subs, marks = data
        plt.figure(figsize=(6,4))
        plt.title(f"{name} - Marks Histogram")
        plt.hist(marks, bins=5)
        plt.xlabel("Marks")
        plt.show()

# ---------------- RUN ----------------
root = tk.Tk()
StudentApp(root)
root.mainloop()


