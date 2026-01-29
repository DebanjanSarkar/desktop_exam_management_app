"""
Professional Exam System - Main Application
A comprehensive desktop application for managing exams, students, and results.

Author: Debanjan Sarkar
Created: January 2026
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from auth import AuthFrame
    from admin_dashboard import AdminDashboard
    from student_dashboard import StudentDashboard
    from config import APP_CONFIG
    import pymysql
except ImportError as e:
    print(f"Import Error: {e}")
    print("Please make sure all required modules are installed:")
    print("pip install pymysql openpyxl reportlab")
    exit(1)

class ExamSystemApp:
    def __init__(self):
        self.root = tk.Tk()
        self.current_frame = None
        self.setup_window()
        self.setup_styles()
        self.show_frame('auth', {})

    def setup_window(self):
        """Setup main window properties"""
        self.root.title(APP_CONFIG['title'])
        self.root.geometry(APP_CONFIG['geometry'])
        self.root.minsize(*APP_CONFIG['min_size'])
        self.root.configure(bg=APP_CONFIG['color_scheme']['background'])

        # Center window on screen
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')

        # Configure grid
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(0, weight=1)

    def setup_styles(self):
        """Setup ttk styles"""
        style = ttk.Style()
        style.theme_use('clam')

        # Configure Treeview style
        style.configure("Treeview", 
                       background="white",
                       foreground=APP_CONFIG['color_scheme']['text'],
                       rowheight=25,
                       fieldbackground="white")
        style.configure("Treeview.Heading",
                       background=APP_CONFIG['color_scheme']['primary'],
                       foreground="white",
                       font=APP_CONFIG['fonts']['default'])

        # Configure Notebook style
        style.configure("TNotebook", 
                       background=APP_CONFIG['color_scheme']['surface'])
        style.configure("TNotebook.Tab",
                       background=APP_CONFIG['color_scheme']['background'],
                       foreground=APP_CONFIG['color_scheme']['text'],
                       padding=[10, 5])

    def show_frame(self, frame_name, data):
        """Switch to specified frame"""
        # Destroy current frame if exists
        if self.current_frame:
            self.current_frame.destroy()

        # Create new frame based on name
        if frame_name == 'auth':
            self.current_frame = AuthFrame(self.root, self.show_frame)
        elif frame_name == 'admin_dashboard':
            self.current_frame = AdminDashboard(self.root, self.show_frame, data)
        elif frame_name == 'student_dashboard':
            self.current_frame = StudentDashboard(self.root, self.show_frame, data)
        else:
            messagebox.showerror("Error", f"Unknown frame: {frame_name}")
            return

        # Pack the new frame
        self.current_frame.grid(row=0, column=0, sticky='nsew')
        # Force redraw and focus on new frame

        self.current_frame.update_idletasks()
        self.current_frame.update()
        self.root.withdraw()
        self.root.deiconify()


    def run(self):
        """Start the application"""
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            self.root.quit()
        except Exception as e:
            messagebox.showerror("Fatal Error", f"Application error: {e}")

def main():
    """Main function to start the application"""
    try:
        app = ExamSystemApp()
        app.run()
    except Exception as e:
        print(f"Failed to start application: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure MySQL is running and accessible")
        print("2. Update database credentials in config.py")
        print("3. Install required packages: pip install pymysql openpyxl reportlab")

if __name__ == "__main__":
    main()
