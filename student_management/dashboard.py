"""
Dashboard page – shows statistics, quick search and department chart.
"""
import tkinter as tk
from tkinter import ttk
import database as db
from theme import *
from widgets import StatCard, SearchBar, ModernButton, hsep, label


class DashboardPage(tk.Frame):

    def __init__(self, parent, on_go_students=None, **kw):
        super().__init__(parent, bg=BG_DARK, **kw)
        self._on_go_students = on_go_students
        self._build()

    def refresh(self):
        self._load_stats()

    # ── Build ────────────────────────────────────────────────────────

    def _build(self):
        # Header
        hdr = tk.Frame(self, bg=BG_DARK, pady=20)
        hdr.pack(fill="x", padx=PAD_LARGE)
        tk.Label(hdr, text="📊 Dashboard", font=FONT_TITLE,
                 bg=BG_DARK, fg=TEXT_PRI).pack(side="left")
        ModernButton(hdr, "👥  View All Students",
                     command=self._on_go_students,
                     bg=ACCENT).pack(side="right")

        hsep(self).pack(fill="x", padx=PAD_LARGE)

        # Stat cards row
        self._stat_frame = tk.Frame(self, bg=BG_DARK)
        self._stat_frame.pack(fill="x", padx=PAD_LARGE, pady=16)

        # Department chart
        chart_lbl = tk.Label(self, text="Department Distribution",
                             font=FONT_SUBHEAD, bg=BG_DARK, fg=TEXT_SEC)
        chart_lbl.pack(padx=PAD_LARGE, anchor="w")

        chart_outer = tk.Frame(self, bg=BG_CARD, padx=16, pady=12)
        chart_outer.pack(fill="x", padx=PAD_LARGE, pady=(4, 12))

        self._chart_canvas = tk.Canvas(chart_outer, bg=BG_CARD,
                                       height=180, highlightthickness=0)
        self._chart_canvas.pack(fill="x")

        # Recent students list
        recent_lbl = tk.Label(self, text="Recent Students",
                              font=FONT_SUBHEAD, bg=BG_DARK, fg=TEXT_SEC)
        recent_lbl.pack(padx=PAD_LARGE, anchor="w")

        self._recent_frame = tk.Frame(self, bg=BG_DARK)
        self._recent_frame.pack(fill="x", padx=PAD_LARGE, pady=(4, 0))

        self._load_stats()

    def _load_stats(self):
        stats = db.get_dashboard_stats()

        # Clear & rebuild stat cards
        for w in self._stat_frame.winfo_children():
            w.destroy()

        cards = [
            ("Total Students",  stats["total"],          "👥", ACCENT),
            ("Active",          stats["active"],          "✅", SUCCESS),
            ("Inactive",        stats["inactive"],        "⏸", DANGER),
            ("Departments",     stats["departments"],     "🏫", ACCENT2),
            ("Avg Attendance",  f"{stats['avg_attendance']}%", "📅", ACCENT4),
        ]
        for i, (title, val, icon, color) in enumerate(cards):
            card = StatCard(self._stat_frame, title, val, icon, color)
            card.grid(row=0, column=i, padx=6, sticky="nsew")
            self._stat_frame.columnconfigure(i, weight=1)

        # Department bar chart
        self._draw_chart(stats["dept_distribution"])

        # Recent students
        for w in self._recent_frame.winfo_children():
            w.destroy()

        students = db.get_all_students()[:8]
        for s in students:
            row = tk.Frame(self._recent_frame, bg=BG_CARD, padx=12, pady=8)
            row.pack(fill="x", pady=2)

            # Avatar
            av = tk.Canvas(row, width=36, height=36, bg=BG_CARD,
                           highlightthickness=0)
            av.pack(side="left", padx=(0, 10))
            av.create_oval(2, 2, 34, 34, fill=ACCENT, outline="")
            initials = (s["first_name"][0] + s["last_name"][0]).upper()
            av.create_text(18, 18, text=initials, fill="white",
                           font=(FONT_FAMILY, 10, "bold"))

            info = tk.Frame(row, bg=BG_CARD)
            info.pack(side="left", fill="x", expand=True)
            tk.Label(info, text=f"{s['first_name']} {s['last_name']}",
                     font=FONT_SUBHEAD, bg=BG_CARD, fg=TEXT_PRI).pack(anchor="w")
            tk.Label(info, text=f"{s['student_id']}  |  {s.get('department','—')}",
                     font=FONT_SMALL, bg=BG_CARD, fg=TEXT_SEC).pack(anchor="w")

            status = s.get("status", "Active")
            color  = STATUS_COLORS.get(status, ACCENT)
            tk.Label(row, text=status, font=FONT_SMALL,
                     bg=color, fg="white", padx=8, pady=2).pack(side="right")

    # ── Chart ────────────────────────────────────────────────────────

    def _draw_chart(self, dist):
        canvas = self._chart_canvas
        canvas.delete("all")
        self.update_idletasks()
        W = canvas.winfo_width() or 600
        H = 160

        if not dist:
            canvas.create_text(W // 2, H // 2, text="No data yet",
                               fill=TEXT_MUTED, font=FONT_BODY)
            return

        max_val = max(v for _, v in dist) or 1
        bar_count = len(dist)
        gap = 16
        bar_w = max(20, (W - gap * (bar_count + 1)) // bar_count)
        colors = [ACCENT, ACCENT2, ACCENT3, ACCENT4, INFO,
                  SUCCESS, WARNING, DANGER]

        for i, (dept, cnt) in enumerate(dist):
            x0 = gap + i * (bar_w + gap)
            x1 = x0 + bar_w
            bar_h = int((cnt / max_val) * (H - 40))
            y0 = H - 20 - bar_h
            y1 = H - 20
            color = colors[i % len(colors)]

            canvas.create_rectangle(x0, y0, x1, y1, fill=color, outline="")
            canvas.create_text((x0 + x1) // 2, y0 - 8,
                               text=str(cnt), fill=color, font=FONT_SMALL)
            canvas.create_text((x0 + x1) // 2, H - 8,
                               text=(dept[:10] + "…" if len(dept) > 10 else dept),
                               fill=TEXT_MUTED, font=FONT_SMALL)

        canvas.bind("<Configure>", lambda e: self._draw_chart(dist))
