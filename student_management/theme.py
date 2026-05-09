"""
Theme & Style constants for the Student Management System
Modern dark theme with accent colors.
"""

# ── Palette ────────────────────────────────────────────────────────
BG_DARK     = "#0F1117"
BG_CARD     = "#1A1D27"
BG_SIDEBAR  = "#13151F"
BG_INPUT    = "#20232E"
BG_HOVER    = "#252837"
BG_SELECTED = "#2A2D40"

ACCENT      = "#6C63FF"        # purple-violet
ACCENT2     = "#00D4AA"        # teal-green
ACCENT3     = "#FF6584"        # pink-red
ACCENT4     = "#FFB347"        # amber

TEXT_PRI    = "#E8E9F0"
TEXT_SEC    = "#9B9CB5"
TEXT_MUTED  = "#5C5E72"

BORDER      = "#2D2F3E"
SUCCESS     = "#2ECC71"
WARNING     = "#F39C12"
DANGER      = "#E74C3C"
INFO        = "#3498DB"

# ── Fonts ──────────────────────────────────────────────────────────
FONT_FAMILY    = "Segoe UI"
FONT_TITLE     = (FONT_FAMILY, 22, "bold")
FONT_HEADING   = (FONT_FAMILY, 14, "bold")
FONT_SUBHEAD   = (FONT_FAMILY, 11, "bold")
FONT_BODY      = (FONT_FAMILY, 10)
FONT_SMALL     = (FONT_FAMILY, 9)
FONT_MONO      = ("Consolas", 10)

# ── Sizing ─────────────────────────────────────────────────────────
SIDEBAR_W   = 220
CORNER_R    = 8
PAD         = 12
PAD_LARGE   = 20

# ── Status colours ─────────────────────────────────────────────────
STATUS_COLORS = {
    "Active":   SUCCESS,
    "Inactive": DANGER,
    "Suspended": WARNING,
    "Graduated": INFO,
}

GRADE_COLORS = {
    "A+": "#6C63FF",
    "A":  "#00D4AA",
    "B+": "#3498DB",
    "B":  "#2ECC71",
    "C":  "#F39C12",
    "D":  "#E67E22",
    "F":  "#E74C3C",
}
