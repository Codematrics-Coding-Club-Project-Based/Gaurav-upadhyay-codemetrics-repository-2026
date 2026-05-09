"""
Student Detail Panel – shown in a separate Toplevel.
Tabs: Overview | Grades | Attendance | Fees
"""
import tkinter as tk
from tkinter import ttk, messagebox
import database as db
from theme import *
from widgets import (styled_treeview, ModernButton, danger_button,
                     success_button, info_button, badge, hsep,
                     refresh_row_tags, label, heading_label)
from dialogs import GradeDialog, AttendanceDialog, FeeDialog


class StudentDetailWindow(tk.Toplevel):

    def __init__(self, parent, student_id, on_close=None):
        super().__init__(parent)
        self._sid      = student_id
        self._on_close = on_close
        self._student  = db.get_student(student_id)
        if not self._student:
            self.destroy()
            return

        self.title(f"Student – {student_id}")
        self.configure(bg=BG_DARK)
        self.resizable(True, True)
        self._centre(900, 620)
        self.protocol("WM_DELETE_WINDOW", self._close)
        self._build()

    def _centre(self, w, h):
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        self.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")

    def _close(self):
        if self._on_close:
            self._on_close()
        self.destroy()

    # ── Layout ──────────────────────────────────────────────────────

    def _build(self):
        # Top banner
        banner = tk.Frame(self, bg=BG_SIDEBAR, pady=16)
        banner.pack(fill="x")

        # Avatar circle (canvas)
        av = tk.Canvas(banner, width=64, height=64, bg=BG_SIDEBAR,
                       highlightthickness=0)
        av.pack(side="left", padx=20)
        av.create_oval(2, 2, 62, 62, fill=ACCENT, outline="")
        initials = (self._student["first_name"][0]
                    + self._student["last_name"][0]).upper()
        av.create_text(32, 32, text=initials, fill="white",
                       font=(FONT_FAMILY, 20, "bold"))

        info = tk.Frame(banner, bg=BG_SIDEBAR)
        info.pack(side="left")
        name = f"{self._student['first_name']} {self._student['last_name']}"
        tk.Label(info, text=name, font=FONT_HEADING,
                 bg=BG_SIDEBAR, fg=TEXT_PRI).pack(anchor="w")
        tk.Label(info, text=f"ID: {self._sid}  |  {self._student.get('department','—')}",
                 font=FONT_SMALL, bg=BG_SIDEBAR, fg=TEXT_SEC).pack(anchor="w")

        status = self._student.get("status", "Active")
        color  = STATUS_COLORS.get(status, ACCENT)
        badge(banner, f"  {status}  ", color=color).pack(
            side="right", padx=20, pady=4)

        hsep(self).pack(fill="x")

        # Notebook tabs
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Dark.TNotebook",
                        background=BG_DARK, borderwidth=0)
        style.configure("Dark.TNotebook.Tab",
                        background=BG_CARD, foreground=TEXT_SEC,
                        padding=(16, 8), font=FONT_SUBHEAD)
        style.map("Dark.TNotebook.Tab",
                  background=[("selected", BG_HOVER)],
                  foreground=[("selected", ACCENT)])

        nb = ttk.Notebook(self, style="Dark.TNotebook")
        nb.pack(fill="both", expand=True, padx=0, pady=0)

        self._build_overview(nb)
        self._build_grades(nb)
        self._build_attendance(nb)
        self._build_fees(nb)

    # ── Tab: Overview ───────────────────────────────────────────────

    def _build_overview(self, nb):
        frame = tk.Frame(nb, bg=BG_DARK)
        nb.add(frame, text="  📋 Overview  ")

        canvas = tk.Canvas(frame, bg=BG_DARK, highlightthickness=0)
        vsb    = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        canvas.pack(fill="both", expand=True)

        inner = tk.Frame(canvas, bg=BG_DARK, padx=24, pady=16)
        win   = canvas.create_window((0, 0), window=inner, anchor="nw")
        inner.bind("<Configure>", lambda e: canvas.configure(
            scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure(
            win, width=e.width))

        s = self._student
        sections = [
            ("👤 Personal Information", [
                ("First Name",  s.get("first_name", "—")),
                ("Last Name",   s.get("last_name",  "—")),
                ("Gender",      s.get("gender",     "—")),
                ("Date of Birth", s.get("dob",      "—")),
                ("Phone",       s.get("phone",      "—")),
                ("Email",       s.get("email",      "—")),
                ("Address",     s.get("address",    "—")),
            ]),
            ("🎓 Academic Information", [
                ("Department",       s.get("department",      "—")),
                ("Course",           s.get("course",          "—")),
                ("Year",             str(s.get("year", "—"))),
                ("Enrollment Date",  s.get("enrollment_date", "—")),
                ("Status",           s.get("status",          "—")),
            ]),
        ]

        for sec_title, fields in sections:
            sec_hdr = tk.Frame(inner, bg=BG_DARK)
            sec_hdr.pack(fill="x", pady=(12, 4))
            tk.Label(sec_hdr, text=sec_title, font=FONT_SUBHEAD,
                     fg=ACCENT, bg=BG_DARK).pack(side="left")
            hsep(inner, bg=BORDER).pack(fill="x", pady=(0, 8))

            grid = tk.Frame(inner, bg=BG_CARD, padx=16, pady=12)
            grid.pack(fill="x", pady=(0, 8))
            grid.columnconfigure(1, weight=1)
            grid.columnconfigure(3, weight=1)

            for i, (key, val) in enumerate(fields):
                col = (i % 2) * 2
                row = i // 2
                tk.Label(grid, text=key + ":", font=FONT_BODY,
                         fg=TEXT_SEC, bg=BG_CARD, anchor="w",
                         width=18).grid(row=row, column=col, sticky="w",
                                        padx=(0, 6), pady=3)
                tk.Label(grid, text=val, font=FONT_BODY,
                         fg=TEXT_PRI, bg=BG_CARD, anchor="w",
                         wraplength=200).grid(row=row, column=col+1,
                                              sticky="w", padx=(0, 20), pady=3)

    # ── Tab: Grades ─────────────────────────────────────────────────

    def _build_grades(self, nb):
        frame = tk.Frame(nb, bg=BG_DARK)
        nb.add(frame, text="  📝 Grades  ")

        toolbar = tk.Frame(frame, bg=BG_DARK, pady=8)
        toolbar.pack(fill="x", padx=12)
        ModernButton(toolbar, "➕  Add Grade",
                     command=self._add_grade).pack(side="left")
        danger_button(toolbar, "🗑  Delete Selected",
                      command=self._del_grade).pack(side="left", padx=8)

        cols = ("id", "subject", "semester", "marks", "max_marks", "grade", "exam_date")
        hdrs = ("ID", "Subject", "Semester", "Marks", "Max Marks", "Grade", "Exam Date")
        widths = {"id": 40, "subject": 160, "semester": 80,
                  "marks": 70, "max_marks": 80, "grade": 60, "exam_date": 100}

        tv_frame, self._grade_tree = styled_treeview(frame, cols, hdrs, widths)
        tv_frame.pack(fill="both", expand=True, padx=12, pady=(0, 8))
        self._load_grades()

    def _load_grades(self):
        tree = self._grade_tree
        for item in tree.get_children():
            tree.delete(item)
        for i, g in enumerate(db.get_grades(self._sid)):
            tag = "even" if i % 2 == 0 else "odd"
            grade_color = GRADE_COLORS.get(g.get("grade", ""), TEXT_PRI)
            tree.insert("", "end", tags=(tag,),
                        values=(g["id"], g["subject"], g.get("semester", ""),
                                g["marks"], g["max_marks"], g.get("grade", ""),
                                g.get("exam_date", "")))
        refresh_row_tags(tree)

    def _add_grade(self):
        dlg = GradeDialog(self, self._sid)
        self.wait_window(dlg)
        if dlg.result:
            self._load_grades()

    def _del_grade(self):
        sel = self._grade_tree.selection()
        if not sel:
            messagebox.showwarning("No Selection", "Select a grade to delete.", parent=self)
            return
        gid = self._grade_tree.set(sel[0], "id")
        if messagebox.askyesno("Confirm", f"Delete grade ID {gid}?", parent=self):
            db.delete_grade(int(gid))
            self._load_grades()

    # ── Tab: Attendance ─────────────────────────────────────────────

    def _build_attendance(self, nb):
        frame = tk.Frame(nb, bg=BG_DARK)
        nb.add(frame, text="  📅 Attendance  ")

        toolbar = tk.Frame(frame, bg=BG_DARK, pady=8)
        toolbar.pack(fill="x", padx=12)
        ModernButton(toolbar, "➕  Mark Attendance",
                     command=self._add_att).pack(side="left")

        # Summary bar
        self._att_summary = tk.Label(frame, text="", font=FONT_BODY,
                                     bg=BG_DARK, fg=TEXT_SEC)
        self._att_summary.pack(padx=12, anchor="w")

        cols  = ("id", "date", "subject", "status")
        hdrs  = ("ID", "Date", "Subject", "Status")
        widths = {"id": 40, "date": 120, "subject": 160, "status": 100}

        tv_frame, self._att_tree = styled_treeview(frame, cols, hdrs, widths)
        tv_frame.pack(fill="both", expand=True, padx=12, pady=(0, 8))
        self._load_attendance()

    def _load_attendance(self):
        tree = self._att_tree
        for item in tree.get_children():
            tree.delete(item)
        records = db.get_attendance(self._sid)
        for i, a in enumerate(records):
            tag = "even" if i % 2 == 0 else "odd"
            tree.insert("", "end", tags=(tag,),
                        values=(a["id"], a["date"], a.get("subject",""),
                                a["status"]))
        refresh_row_tags(tree)
        total, present = db.get_attendance_summary(self._sid)
        pct = round(present / total * 100, 1) if total else 0
        self._att_summary.config(
            text=f"Total: {total}  |  Present: {present}  |  Attendance: {pct}%")

    def _add_att(self):
        dlg = AttendanceDialog(self, self._sid)
        self.wait_window(dlg)
        if dlg.result:
            self._load_attendance()

    # ── Tab: Fees ────────────────────────────────────────────────────

    def _build_fees(self, nb):
        frame = tk.Frame(nb, bg=BG_DARK)
        nb.add(frame, text="  💳 Fees  ")

        toolbar = tk.Frame(frame, bg=BG_DARK, pady=8)
        toolbar.pack(fill="x", padx=12)
        ModernButton(toolbar, "➕  Record Payment",
                     command=self._add_fee).pack(side="left")
        danger_button(toolbar, "🗑  Delete",
                      command=self._del_fee).pack(side="left", padx=8)

        cols  = ("id", "fee_type", "amount", "paid_date", "due_date", "status")
        hdrs  = ("ID", "Fee Type", "Amount (₹)", "Paid Date", "Due Date", "Status")
        widths = {"id": 40, "fee_type": 120, "amount": 100,
                  "paid_date": 110, "due_date": 110, "status": 80}

        tv_frame, self._fee_tree = styled_treeview(frame, cols, hdrs, widths)
        tv_frame.pack(fill="both", expand=True, padx=12, pady=(0, 8))
        self._load_fees()

    def _load_fees(self):
        tree = self._fee_tree
        for item in tree.get_children():
            tree.delete(item)
        for i, f in enumerate(db.get_fees(self._sid)):
            tag = "even" if i % 2 == 0 else "odd"
            tree.insert("", "end", tags=(tag,),
                        values=(f["id"], f.get("fee_type",""), f["amount"],
                                f["paid_date"], f.get("due_date",""),
                                f.get("status","")))
        refresh_row_tags(tree)

    def _add_fee(self):
        dlg = FeeDialog(self, self._sid)
        self.wait_window(dlg)
        if dlg.result:
            self._load_fees()

    def _del_fee(self):
        sel = self._fee_tree.selection()
        if not sel:
            messagebox.showwarning("No Selection", "Select a fee to delete.", parent=self)
            return
        fid = self._fee_tree.set(sel[0], "id")
        if messagebox.askyesno("Confirm", f"Delete fee record ID {fid}?", parent=self):
            db.delete_fee(int(fid))
            self._load_fees()
