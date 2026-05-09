"""
Students page – filterable table with CRUD actions.
"""
import tkinter as tk
from tkinter import messagebox
import database as db
from theme import *
from widgets import (styled_treeview, ModernButton, danger_button,
                     success_button, info_button, SearchBar,
                     styled_combobox, hsep, refresh_row_tags, badge)
from dialogs import StudentDialog
from detail_view import StudentDetailWindow


class StudentsPage(tk.Frame):

    def __init__(self, parent, **kw):
        super().__init__(parent, bg=BG_DARK, **kw)
        self._detail_win = None
        self._build()
        self._load()

    def refresh(self):
        self._load()

    # ── Build ────────────────────────────────────────────────────────

    def _build(self):
        # ── Page header
        hdr = tk.Frame(self, bg=BG_DARK, pady=16)
        hdr.pack(fill="x", padx=PAD_LARGE)
        tk.Label(hdr, text="👥 Students", font=FONT_TITLE,
                 bg=BG_DARK, fg=TEXT_PRI).pack(side="left")

        btn_frame = tk.Frame(hdr, bg=BG_DARK)
        btn_frame.pack(side="right")
        ModernButton(btn_frame, "➕  Add Student",
                     command=self._add_student, bg=ACCENT).pack(side="left", padx=4)
        success_button(btn_frame, "✏️  Edit",
                       command=self._edit_student).pack(side="left", padx=4)
        danger_button(btn_frame, "🗑  Delete",
                      command=self._delete_student).pack(side="left", padx=4)
        info_button(btn_frame, "👁  View Details",
                    command=self._view_details).pack(side="left", padx=4)

        hsep(self).pack(fill="x", padx=PAD_LARGE)

        # ── Filter bar
        filter_frame = tk.Frame(self, bg=BG_DARK, pady=8)
        filter_frame.pack(fill="x", padx=PAD_LARGE)

        self._search_bar = SearchBar(filter_frame, on_search=self._on_search)
        self._search_bar.pack(side="left", fill="x", expand=True,
                              ipady=4, padx=(0, 12))

        # Department filter
        self._dept_var = tk.StringVar(value="All")
        dept_cb = styled_combobox(filter_frame,
                                  values=["All"] + db.get_departments(),
                                  textvariable=self._dept_var, width=18)
        dept_cb.pack(side="left", padx=(0, 8))
        self._dept_var.trace_add("write", lambda *_: self._load())

        # Status filter
        self._status_var = tk.StringVar(value="All")
        status_cb = styled_combobox(filter_frame,
                                    values=["All", "Active", "Inactive",
                                            "Suspended", "Graduated"],
                                    textvariable=self._status_var, width=12)
        status_cb.pack(side="left")
        self._status_var.trace_add("write", lambda *_: self._load())

        # ── Treeview
        cols   = ("student_id", "name", "department", "course",
                  "year", "email", "phone", "status")
        hdrs   = ("ID", "Full Name", "Department", "Course",
                  "Year", "Email", "Phone", "Status")
        widths = {"student_id": 90, "name": 160, "department": 140,
                  "course": 100, "year": 50, "email": 180,
                  "phone": 110, "status": 90}

        tv_frame, self._tree = styled_treeview(self, cols, hdrs, widths)
        tv_frame.pack(fill="both", expand=True, padx=PAD_LARGE, pady=8)

        self._tree.bind("<Double-1>", lambda e: self._view_details())

        # ── Status bar
        self._status_bar = tk.Label(self, text="", font=FONT_SMALL,
                                    bg=BG_DARK, fg=TEXT_MUTED, anchor="w")
        self._status_bar.pack(fill="x", padx=PAD_LARGE, pady=(0, 8))

    # ── Data Loading ─────────────────────────────────────────────────

    def _load(self):
        search = self._search_bar.get() if hasattr(self, "_search_bar") else ""
        dept   = self._dept_var.get() if hasattr(self, "_dept_var") else "All"
        status = self._status_var.get() if hasattr(self, "_status_var") else "All"

        students = db.get_all_students(search=search, department=dept, status=status)

        tree = self._tree
        for item in tree.get_children():
            tree.delete(item)

        for i, s in enumerate(students):
            tag = "even" if i % 2 == 0 else "odd"
            name = f"{s['first_name']} {s['last_name']}"
            tree.insert("", "end", tags=(tag,),
                        values=(s["student_id"], name, s.get("department",""),
                                s.get("course",""), s.get("year",""),
                                s.get("email",""), s.get("phone",""),
                                s.get("status","")))

        refresh_row_tags(tree)
        self._status_bar.config(text=f"{len(students)} student(s) found")

        # Refresh dept filter options
        if hasattr(self, "_dept_var"):
            pass  # keep current selection

    def _on_search(self, _):
        self._load()

    # ── CRUD Actions ─────────────────────────────────────────────────

    def _selected_id(self):
        sel = self._tree.selection()
        if not sel:
            return None
        return self._tree.set(sel[0], "student_id")

    def _add_student(self):
        dlg = StudentDialog(self)
        self.wait_window(dlg)
        if dlg.result:
            self._load()
            # Refresh dept filter
            self._refresh_dept_filter()

    def _edit_student(self):
        sid = self._selected_id()
        if not sid:
            messagebox.showwarning("No Selection", "Please select a student to edit.")
            return
        student = db.get_student(sid)
        if not student:
            messagebox.showerror("Error", "Student not found.")
            return
        dlg = StudentDialog(self, existing=student)
        self.wait_window(dlg)
        if dlg.result:
            self._load()

    def _delete_student(self):
        sid = self._selected_id()
        if not sid:
            messagebox.showwarning("No Selection", "Please select a student to delete.")
            return
        if messagebox.askyesno(
                "Confirm Delete",
                f"Delete student '{sid}' and ALL their records?\nThis cannot be undone."):
            db.delete_student(sid)
            self._load()
            self._refresh_dept_filter()

    def _view_details(self):
        sid = self._selected_id()
        if not sid:
            messagebox.showwarning("No Selection", "Please select a student.")
            return
        if self._detail_win and self._detail_win.winfo_exists():
            self._detail_win.focus_set()
            return
        self._detail_win = StudentDetailWindow(
            self, sid, on_close=lambda: None)

    def _refresh_dept_filter(self):
        depts = ["All"] + db.get_departments()
        # Widget is already packed; we'd need a reference to update it.
        # Simple approach: just reload data; filter stays valid.
        self._load()
