"""
Student Management System - Main Entry Point
"""
from app import StudentManagementApp
import tkinter as tk

if __name__ == "__main__":
    root = tk.Tk()
    app = StudentManagementApp(root)
    root.mainloop()
