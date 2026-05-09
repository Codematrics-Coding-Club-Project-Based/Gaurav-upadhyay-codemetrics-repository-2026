"""
Dialog windows: Add/Edit Student, Add Grade, Add Attendance, Add Fee.
"""
import tkinter as tk
from tkinter import messagebox, ttk
from datetime import date
import database as db
from theme import *
from widgets import (styled_entry, styled_combobox, ModernButton,
                     danger_button, success_button, form_row, label,
                     heading_label, muted_label, hsep)


DEPARTMENTS = ["Computer Science", "Information Technology", "Electronics",
               "Mechanical", "Civil", "Chemical", "Business", "Physics",
               "Mathematics", "Architecture"]

COURSES     = ["B.Tech", "M.Tech", "BCA", "MCA", "B.Sc", "M.Sc",
               "BBA", "MBA", "B.Arch", "Diploma"]

GENDERS     = ["Male", "Female", "Other", "Prefer not to say"]
STATUSES    = ["Active", "Inactive", "Suspended", "Graduated"]
YEARS       = ["1", "2", "3", "4", "5"]
SEMESTERS   = ["Sem 1", "Sem 2", "Sem 3", "Sem 4",
               "Sem 5", "Sem 6", "Sem 7", "Sem 8"]
ATT_STATUS  = ["Present", "Absent", "Late"]
FEE_TYPES   = ["Tuition", "Hostel", "Lab", "Library", "Exam", "Other"]
FEE_STATUS  = ["Paid", "Pending", "Partial"]


# ────────────────────────── BASE DIALOG ─────────────────────────────

class BaseDialog(tk.Toplevel):
    """Centred modal dialog with dark theme."""

    def __init__(self, parent, title, width=560, height=600):
        super().__init__(parent)
        self.title(title)
        self.configure(bg=BG_DARK)
        self.resizable(False, False)
        self.grab_set()
        self._centre(width, height)
        self.result = None

    def _centre(self, w, h):
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x  = (sw - w) // 2
        y  = (sh - h) // 2
        self.geometry(f"{w}x{h}+{x}+{y}")

    def _header(self, title, subtitle=""):
        hdr = tk.Frame(self, bg=BG_SIDEBAR, pady=16)
        hdr.pack(fill="x")
        tk.Label(hdr, text=title, font=FONT_HEADING,
                 bg=BG_SIDEBAR, fg=TEXT_PRI).pack(padx=20, anchor="w")
        if subtitle:
            tk.Label(hdr, text=subtitle, font=FONT_SMALL,
                     bg=BG_SIDEBAR, fg=TEXT_SEC).pack(padx=20, anchor="w")
        hsep(self).pack(fill="x")

    def _footer(self, save_cmd, cancel_cmd=None):
        hsep(self).pack(fill="x", pady=(8, 0))
        foot = tk.Frame(self, bg=BG_DARK, pady=12)
        foot.pack(fill="x", side="bottom")
        ModernButton(foot, "💾  Save", command=save_cmd,
                     bg=ACCENT).pack(side="right", padx=10)
        ModernButton(foot, "✖  Cancel",
                     command=cancel_cmd or self.destroy,
                     bg=BG_CARD).pack(side="right")


# ─────────────────────── ADD / EDIT STUDENT ─────────────────────────

class StudentDialog(BaseDialog):

    def __init__(self, parent, existing=None):
        mode = "Edit Student" if existing else "Add New Student"
        super().__init__(parent, mode, width=620, height=660)
        self._existing = existing
        self._build()
        if existing:
            self._populate(existing)

    # ── UI ──────────────────────────────────────────────────────────

    def _build(self):
        self._header("🎓 Student Information",
                     "Fill in the student details below")

        scroll_canvas = tk.Canvas(self, bg=BG_DARK, highlightthickness=0)
        scrollbar     = ttk.Scrollbar(self, orient="vertical",
                                      command=scroll_canvas.yview)
        scroll_canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        scroll_canvas.pack(fill="both", expand=True, padx=0)

        inner = tk.Frame(scroll_canvas, bg=BG_DARK, padx=24, pady=16)
        win   = scroll_canvas.create_window((0, 0), window=inner, anchor="nw")

        def on_configure(e):
            scroll_canvas.configure(scrollregion=scroll_canvas.bbox("all"))
            scroll_canvas.itemconfigure(win, width=scroll_canvas.winfo_width())

        inner.bind("<Configure>", on_configure)
        scroll_canvas.bind("<Configure>", lambda e: scroll_canvas.itemconfigure(
            win, width=e.width))

        self._vars = {}
        fields = [
            ("Student ID *", "student_id"),
            ("First Name *", "first_name"),
            ("Last Name *",  "last_name"),
            ("Email",        "email"),
            ("Phone",        "phone"),
            ("Date of Birth (YYYY-MM-DD)", "dob"),
            ("Address",      "address"),
        ]

        row = 0
        for lbl_text, key in fields:
            var = tk.StringVar()
            self._vars[key] = var
            entry = styled_entry(inner, textvariable=var, width=28)
            if key == "student_id" and self._existing:
                entry.config(state="disabled")
            form_row(inner, lbl_text, entry, row)
            row += 1

        # Combo fields
        combo_fields = [
            ("Gender",     "gender",     GENDERS),
            ("Department", "department", DEPARTMENTS),
            ("Course",     "course",     COURSES),
            ("Year",       "year",       YEARS),
            ("Status",     "status",     STATUSES),
        ]
        for lbl_text, key, vals in combo_fields:
            var = tk.StringVar()
            self._vars[key] = var
            cb = styled_combobox(inner, values=vals, textvariable=var, width=26)
            form_row(inner, lbl_text, cb, row)
            row += 1

        # Enrollment date
        var = tk.StringVar(value=str(date.today()))
        self._vars["enrollment_date"] = var
        form_row(inner, "Enrollment Date", styled_entry(inner, textvariable=var, width=28), row)

        self._footer(self._save)

    def _populate(self, data):
        for key, var in self._vars.items():
            var.set(data.get(key, "") or "")

    # ── Save ────────────────────────────────────────────────────────

    def _save(self):
        vals = {k: v.get().strip() for k, v in self._vars.items()}

        if not vals["student_id"]:
            messagebox.showerror("Validation", "Student ID is required.", parent=self)
            return
        if not vals["first_name"]:
            messagebox.showerror("Validation", "First name is required.", parent=self)
            return
        if not vals["last_name"]:
            messagebox.showerror("Validation", "Last name is required.", parent=self)
            return

        try:
            vals["year"] = int(vals["year"]) if vals["year"] else None
        except ValueError:
            vals["year"] = None

        vals.setdefault("status", "Active")

        if self._existing:
            ok = db.update_student(vals)
            msg = "Student updated successfully!" if ok else "Update failed."
        else:
            ok = db.add_student(vals)
            msg = "Student added successfully!" if ok else "Student ID already exists!"

        if ok:
            self.result = vals
            messagebox.showinfo("Success", msg, parent=self)
            self.destroy()
        else:
            messagebox.showerror("Error", msg, parent=self)


# ───────────────────────── ADD GRADE DIALOG ─────────────────────────

class GradeDialog(BaseDialog):

    def __init__(self, parent, student_id):
        super().__init__(parent, "Add Grade", width=460, height=420)
        self._sid = student_id
        self._build()

    def _build(self):
        self._header(f"📝 Add Grade", f"Student: {self._sid}")

        inner = tk.Frame(self, bg=BG_DARK, padx=24, pady=16)
        inner.pack(fill="both", expand=True)
        inner.columnconfigure(1, weight=1)

        self._vars = {}
        fields = [
            ("Subject *", "subject"),
            ("Marks *",   "marks"),
            ("Max Marks", "max_marks"),
            ("Exam Date (YYYY-MM-DD)", "exam_date"),
        ]
        for row, (lbl_text, key) in enumerate(fields):
            var = tk.StringVar()
            self._vars[key] = var
            e = styled_entry(inner, textvariable=var, width=24)
            form_row(inner, lbl_text, e, row)

        # Default max marks
        self._vars["max_marks"].set("100")
        self._vars["exam_date"].set(str(date.today()))

        # Semester
        sem_var = tk.StringVar()
        self._vars["semester"] = sem_var
        cb = styled_combobox(inner, values=SEMESTERS, textvariable=sem_var, width=22)
        form_row(inner, "Semester", cb, len(fields))

        self._footer(self._save)

    def _save(self):
        vals = {k: v.get().strip() for k, v in self._vars.items()}
        if not vals["subject"]:
            messagebox.showerror("Validation", "Subject is required.", parent=self)
            return
        try:
            vals["marks"]     = float(vals["marks"])
            vals["max_marks"] = float(vals["max_marks"] or 100)
        except ValueError:
            messagebox.showerror("Validation", "Marks must be numeric.", parent=self)
            return

        vals["student_id"] = self._sid
        db.add_grade(vals)
        self.result = vals
        messagebox.showinfo("Success", "Grade added!", parent=self)
        self.destroy()


# ─────────────────────── ADD ATTENDANCE DIALOG ──────────────────────

class AttendanceDialog(BaseDialog):

    def __init__(self, parent, student_id):
        super().__init__(parent, "Mark Attendance", width=420, height=340)
        self._sid = student_id
        self._build()

    def _build(self):
        self._header("📅 Mark Attendance", f"Student: {self._sid}")

        inner = tk.Frame(self, bg=BG_DARK, padx=24, pady=16)
        inner.pack(fill="both", expand=True)
        inner.columnconfigure(1, weight=1)

        self._vars = {}
        date_var = tk.StringVar(value=str(date.today()))
        self._vars["date"] = date_var
        form_row(inner, "Date (YYYY-MM-DD)", styled_entry(inner, textvariable=date_var, width=22), 0)

        subj_var = tk.StringVar()
        self._vars["subject"] = subj_var
        form_row(inner, "Subject", styled_entry(inner, textvariable=subj_var, width=22), 1)

        status_var = tk.StringVar(value="Present")
        self._vars["status"] = status_var
        cb = styled_combobox(inner, values=ATT_STATUS, textvariable=status_var, width=20)
        form_row(inner, "Status", cb, 2)

        self._footer(self._save)

    def _save(self):
        vals = {k: v.get().strip() for k, v in self._vars.items()}
        if not vals["date"]:
            messagebox.showerror("Validation", "Date is required.", parent=self)
            return
        vals["student_id"] = self._sid
        db.add_attendance(vals)
        self.result = vals
        messagebox.showinfo("Success", "Attendance marked!", parent=self)
        self.destroy()


# ──────────────────────────── FEE DIALOG ────────────────────────────

class FeeDialog(BaseDialog):

    def __init__(self, parent, student_id):
        super().__init__(parent, "Record Fee Payment", width=460, height=380)
        self._sid = student_id
        self._build()

    def _build(self):
        self._header("💳 Fee Payment", f"Student: {self._sid}")

        inner = tk.Frame(self, bg=BG_DARK, padx=24, pady=16)
        inner.pack(fill="both", expand=True)
        inner.columnconfigure(1, weight=1)

        self._vars = {}
        amount_var = tk.StringVar()
        self._vars["amount"] = amount_var
        form_row(inner, "Amount *", styled_entry(inner, textvariable=amount_var, width=22), 0)

        paid_var = tk.StringVar(value=str(date.today()))
        self._vars["paid_date"] = paid_var
        form_row(inner, "Paid Date *", styled_entry(inner, textvariable=paid_var, width=22), 1)

        due_var = tk.StringVar()
        self._vars["due_date"] = due_var
        form_row(inner, "Due Date", styled_entry(inner, textvariable=due_var, width=22), 2)

        type_var = tk.StringVar(value="Tuition")
        self._vars["fee_type"] = type_var
        cb = styled_combobox(inner, values=FEE_TYPES, textvariable=type_var, width=20)
        form_row(inner, "Fee Type", cb, 3)

        status_var = tk.StringVar(value="Paid")
        self._vars["status"] = status_var
        cb2 = styled_combobox(inner, values=FEE_STATUS, textvariable=status_var, width=20)
        form_row(inner, "Status", cb2, 4)

        self._footer(self._save)

    def _save(self):
        vals = {k: v.get().strip() for k, v in self._vars.items()}
        try:
            vals["amount"] = float(vals["amount"])
        except ValueError:
            messagebox.showerror("Validation", "Amount must be numeric.", parent=self)
            return
        vals["student_id"] = self._sid
        db.add_fee(vals)
        self.result = vals
        messagebox.showinfo("Success", "Fee recorded!", parent=self)
        self.destroy()
