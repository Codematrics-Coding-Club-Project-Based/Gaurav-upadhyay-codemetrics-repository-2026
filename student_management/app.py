"""
Main Application Shell – sidebar navigation + page switching.
"""
import tkinter as tk
from tkinter import messagebox
import database as db
from theme import *
from widgets import ModernButton, hsep


class StudentManagementApp:

    def __init__(self, root: tk.Tk):
        self.root = root
        db.initialize_db()
        self._seed_demo_data()
        self._setup_window()
        self._build_layout()
        self._show_page("dashboard")

    # ── Window setup ─────────────────────────────────────────────────

    def _setup_window(self):
        self.root.title("Student Management System")
        self.root.configure(bg=BG_DARK)
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        w, h = min(1280, sw - 40), min(780, sh - 60)
        x, y = (sw - w) // 2, (sh - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")
        self.root.minsize(900, 580)

        # App icon (canvas-based)
        try:
            ico = tk.PhotoImage(width=1, height=1)
            self.root.iconphoto(True, ico)
        except Exception:
            pass

    # ── Layout ───────────────────────────────────────────────────────

    def _build_layout(self):
        # Main container
        container = tk.Frame(self.root, bg=BG_DARK)
        container.pack(fill="both", expand=True)

        # Sidebar
        self._sidebar = tk.Frame(container, bg=BG_SIDEBAR,
                                 width=SIDEBAR_W)
        self._sidebar.pack(side="left", fill="y")
        self._sidebar.pack_propagate(False)
        self._build_sidebar()

        # Content area
        self._content = tk.Frame(container, bg=BG_DARK)
        self._content.pack(side="left", fill="both", expand=True)

        self._pages = {}

    def _build_sidebar(self):
        sb = self._sidebar

        # Logo / brand
        brand = tk.Frame(sb, bg=BG_SIDEBAR, pady=20)
        brand.pack(fill="x")
        tk.Label(brand, text="🎓", font=("Segoe UI Emoji", 28),
                 bg=BG_SIDEBAR).pack()
        tk.Label(brand, text="EduTrack", font=(FONT_FAMILY, 16, "bold"),
                 bg=BG_SIDEBAR, fg=TEXT_PRI).pack()
        tk.Label(brand, text="Student Management", font=FONT_SMALL,
                 bg=BG_SIDEBAR, fg=TEXT_MUTED).pack()

        hsep(sb, bg=BORDER).pack(fill="x", padx=16, pady=4)

        # Nav items
        self._nav_buttons = {}
        nav_items = [
            ("dashboard",  "📊", "Dashboard"),
            ("students",   "👥", "Students"),
        ]
        for page_id, icon, label_text in nav_items:
            btn = self._nav_btn(sb, icon, label_text,
                                command=lambda p=page_id: self._show_page(p))
            btn.pack(fill="x", padx=8, pady=2)
            self._nav_buttons[page_id] = btn

        # Spacer
        tk.Frame(sb, bg=BG_SIDEBAR).pack(fill="both", expand=True)

        hsep(sb, bg=BORDER).pack(fill="x", padx=16, pady=4)

        # Footer
        footer = tk.Frame(sb, bg=BG_SIDEBAR, pady=12)
        footer.pack(fill="x")
        tk.Label(footer, text="v1.0.0", font=FONT_SMALL,
                 bg=BG_SIDEBAR, fg=TEXT_MUTED).pack()
        tk.Label(footer, text="EduTrack © 2025", font=FONT_SMALL,
                 bg=BG_SIDEBAR, fg=TEXT_MUTED).pack()

    def _nav_btn(self, parent, icon, text, command):
        frame = tk.Frame(parent, bg=BG_SIDEBAR, cursor="hand2")

        icon_lbl = tk.Label(frame, text=icon, font=("Segoe UI Emoji", 14),
                            bg=BG_SIDEBAR, fg=TEXT_SEC, padx=8)
        icon_lbl.pack(side="left")
        text_lbl = tk.Label(frame, text=text, font=FONT_SUBHEAD,
                            bg=BG_SIDEBAR, fg=TEXT_SEC, anchor="w")
        text_lbl.pack(side="left", fill="x", expand=True, pady=10)

        def on_enter(_):
            if frame not in self._active_nav_frames():
                frame.config(bg=BG_HOVER)
                icon_lbl.config(bg=BG_HOVER)
                text_lbl.config(bg=BG_HOVER)

        def on_leave(_):
            if frame not in self._active_nav_frames():
                frame.config(bg=BG_SIDEBAR)
                icon_lbl.config(bg=BG_SIDEBAR)
                text_lbl.config(bg=BG_SIDEBAR)

        frame.bind("<Enter>",   on_enter)
        frame.bind("<Leave>",   on_leave)
        frame.bind("<Button-1>", lambda e: command())
        icon_lbl.bind("<Button-1>", lambda e: command())
        text_lbl.bind("<Button-1>", lambda e: command())

        return frame

    def _active_nav_frames(self):
        return getattr(self, "_active_frames", [])

    # ── Page navigation ──────────────────────────────────────────────

    def _show_page(self, page_id: str):
        # Lazy-load pages
        if page_id not in self._pages:
            if page_id == "dashboard":
                from dashboard import DashboardPage
                page = DashboardPage(self._content,
                                     on_go_students=lambda: self._show_page("students"))
            elif page_id == "students":
                from students_page import StudentsPage
                page = StudentsPage(self._content)
            else:
                return

            self._pages[page_id] = page

        # Hide all pages
        for p in self._pages.values():
            p.pack_forget()

        # Show requested page
        page = self._pages[page_id]
        page.pack(fill="both", expand=True)

        # Refresh page data
        if hasattr(page, "refresh"):
            page.refresh()

        # Update sidebar nav highlight
        self._active_frames = []
        for pid, btn in self._nav_buttons.items():
            is_active = pid == page_id
            bg = BG_SELECTED if is_active else BG_SIDEBAR
            fg = ACCENT       if is_active else TEXT_SEC
            btn.config(bg=bg)
            for child in btn.winfo_children():
                child.config(bg=bg, fg=fg)
            if is_active:
                self._active_frames.append(btn)

    # ── Seed demo data ───────────────────────────────────────────────

    def _seed_demo_data(self):
        """Insert sample records on first run so the UI isn't empty."""
        import database as db
        students = db.get_all_students()
        if students:
            return  # Already has data

        demo = [
            {"student_id": "STU001", "first_name": "Aarav",   "last_name": "Sharma",
             "email": "aarav@example.com",   "phone": "9876543210",
             "gender": "Male",   "dob": "2002-05-14", "address": "Mumbai, MH",
             "department": "Computer Science", "course": "B.Tech",
             "year": 3, "enrollment_date": "2022-08-01", "status": "Active"},
            {"student_id": "STU002", "first_name": "Priya",   "last_name": "Patel",
             "email": "priya@example.com",    "phone": "9123456780",
             "gender": "Female", "dob": "2003-01-22", "address": "Ahmedabad, GJ",
             "department": "Information Technology", "course": "B.Tech",
             "year": 2, "enrollment_date": "2023-08-01", "status": "Active"},
            {"student_id": "STU003", "first_name": "Rohan",   "last_name": "Verma",
             "email": "rohan@example.com",    "phone": "9001234567",
             "gender": "Male",   "dob": "2001-09-30", "address": "Delhi",
             "department": "Electronics", "course": "B.Tech",
             "year": 4, "enrollment_date": "2021-08-01", "status": "Active"},
            {"student_id": "STU004", "first_name": "Neha",    "last_name": "Gupta",
             "email": "neha@example.com",     "phone": "9988776655",
             "gender": "Female", "dob": "2002-11-11", "address": "Jaipur, RJ",
             "department": "Business", "course": "MBA",
             "year": 1, "enrollment_date": "2024-08-01", "status": "Active"},
            {"student_id": "STU005", "first_name": "Arjun",   "last_name": "Singh",
             "email": "arjun@example.com",    "phone": "9871234560",
             "gender": "Male",   "dob": "2000-03-17", "address": "Chandigarh",
             "department": "Mechanical", "course": "B.Tech",
             "year": 4, "enrollment_date": "2021-08-01", "status": "Inactive"},
            {"student_id": "STU006", "first_name": "Divya",   "last_name": "Nair",
             "email": "divya@example.com",    "phone": "9445566778",
             "gender": "Female", "dob": "2003-07-04", "address": "Kochi, KL",
             "department": "Computer Science", "course": "BCA",
             "year": 2, "enrollment_date": "2023-08-01", "status": "Active"},
        ]

        for s in demo:
            db.add_student(s)

        # Sample grades
        grades = [
            {"student_id": "STU001", "subject": "Data Structures", "marks": 88,
             "max_marks": 100, "semester": "Sem 5", "exam_date": "2024-11-20"},
            {"student_id": "STU001", "subject": "Algorithms", "marks": 92,
             "max_marks": 100, "semester": "Sem 5", "exam_date": "2024-11-22"},
            {"student_id": "STU002", "subject": "Database Systems", "marks": 76,
             "max_marks": 100, "semester": "Sem 3", "exam_date": "2024-11-18"},
            {"student_id": "STU003", "subject": "Digital Circuits", "marks": 65,
             "max_marks": 100, "semester": "Sem 7", "exam_date": "2024-11-15"},
        ]
        for g in grades:
            db.add_grade(g)

        # Sample attendance
        from datetime import date, timedelta
        base = date(2024, 11, 1)
        for sid in ["STU001", "STU002", "STU003"]:
            for i in range(10):
                db.add_attendance({
                    "student_id": sid,
                    "date": str(base + timedelta(days=i)),
                    "status": "Present" if i % 5 != 4 else "Absent",
                    "subject": "Core Module",
                })

        # Sample fees
        db.add_fee({"student_id": "STU001", "amount": 45000,
                    "paid_date": "2024-08-05", "due_date": "2024-08-15",
                    "fee_type": "Tuition", "status": "Paid"})
        db.add_fee({"student_id": "STU002", "amount": 38000,
                    "paid_date": "2024-08-10", "due_date": "2024-08-15",
                    "fee_type": "Tuition", "status": "Paid"})
