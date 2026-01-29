"""
Authentication module for Exam System
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import Database
from config import APP_CONFIG

class AuthFrame(tk.Frame):
    def __init__(self, parent, switch_callback):
        super().__init__(parent, bg=APP_CONFIG['color_scheme']['background'])
        self.switch_callback = switch_callback
        self.db = Database()
        self.setup_ui()

    def setup_ui(self):
        """Setup authentication UI"""
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Main container
        main_frame = tk.Frame(self, bg=APP_CONFIG['color_scheme']['surface'], 
                             relief='raised', bd=2)
        main_frame.place(relx=0.5, rely=0.5, anchor='center', width=400, height=500)

        # Title
        title_label = tk.Label(main_frame, text="Exam System", 
                              font=('Segoe UI', 24, 'bold'),
                              bg=APP_CONFIG['color_scheme']['surface'],
                              fg=APP_CONFIG['color_scheme']['primary'])
        title_label.pack(pady=30)

        # Notebook for tabs
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill='both', expand=True, padx=30, pady=(0, 30))

        # Admin Login Tab
        self.admin_frame = tk.Frame(self.notebook, bg=APP_CONFIG['color_scheme']['surface'])
        self.notebook.add(self.admin_frame, text='Admin Login')
        self.setup_admin_login()

        # Student Login Tab
        self.student_frame = tk.Frame(self.notebook, bg=APP_CONFIG['color_scheme']['surface'])
        self.notebook.add(self.student_frame, text='Student Login')
        self.setup_student_login()

        # Check if admin exists, if not show registration
        self.check_admin_exists()

    def setup_admin_login(self):
        """Setup admin login form"""
        # Username
        tk.Label(self.admin_frame, text="Username:", 
                font=APP_CONFIG['fonts']['default'],
                bg=APP_CONFIG['color_scheme']['surface']).pack(pady=(20, 5))
        self.admin_username = tk.Entry(self.admin_frame, font=APP_CONFIG['fonts']['default'],
                                      width=25, relief='solid', bd=1)
        self.admin_username.pack(pady=5)

        # Password
        tk.Label(self.admin_frame, text="Password:", 
                font=APP_CONFIG['fonts']['default'],
                bg=APP_CONFIG['color_scheme']['surface']).pack(pady=(10, 5))
        self.admin_password = tk.Entry(self.admin_frame, font=APP_CONFIG['fonts']['default'],
                                      width=25, show="*", relief='solid', bd=1)
        self.admin_password.pack(pady=5)

        # Login Button
        self.admin_login_btn = tk.Button(self.admin_frame, text="Login as Admin",
                                        font=APP_CONFIG['fonts']['default'],
                                        bg=APP_CONFIG['color_scheme']['primary'],
                                        fg='white', relief='flat', bd=0,
                                        command=self.admin_login, cursor='hand2')
        self.admin_login_btn.pack(pady=20, ipadx=20, ipady=5)

        # Register Button (initially hidden)
        self.admin_register_btn = tk.Button(self.admin_frame, text="Register Admin",
                                           font=APP_CONFIG['fonts']['default'],
                                           bg=APP_CONFIG['color_scheme']['success'],
                                           fg='white', relief='flat', bd=0,
                                           command=self.admin_register, cursor='hand2')

    def setup_student_login(self):
        """Setup student login form"""
        # Username
        tk.Label(self.student_frame, text="Username:", 
                font=APP_CONFIG['fonts']['default'],
                bg=APP_CONFIG['color_scheme']['surface']).pack(pady=(20, 5))
        self.student_username = tk.Entry(self.student_frame, font=APP_CONFIG['fonts']['default'],
                                        width=25, relief='solid', bd=1)
        self.student_username.pack(pady=5)

        # Password
        tk.Label(self.student_frame, text="Password:", 
                font=APP_CONFIG['fonts']['default'],
                bg=APP_CONFIG['color_scheme']['surface']).pack(pady=(10, 5))
        self.student_password = tk.Entry(self.student_frame, font=APP_CONFIG['fonts']['default'],
                                        width=25, show="*", relief='solid', bd=1)
        self.student_password.pack(pady=5)

        # Login Button
        self.student_login_btn = tk.Button(self.student_frame, text="Login as Student",
                                          font=APP_CONFIG['fonts']['default'],
                                          bg=APP_CONFIG['color_scheme']['secondary'],
                                          fg='white', relief='flat', bd=0,
                                          command=self.student_login, cursor='hand2')
        self.student_login_btn.pack(pady=20, ipadx=20, ipady=5)

    def check_admin_exists(self):
        """Check if admin account exists"""
        try:
            cursor = self.db.connection.cursor()
            cursor.execute("SELECT COUNT(*) FROM admins")
            count = cursor.fetchone()[0]
            cursor.close()

            if count == 0:
                # Show register button if no admin exists
                self.admin_register_btn.pack(pady=10, ipadx=20, ipady=5)
                self.admin_login_btn.config(text="Login")
            else:
                # Hide register button if admin exists
                self.admin_register_btn.pack_forget()

        except Exception as e:
            print(f"Error checking admin: {e}")

    def admin_login(self):
        """Handle admin login"""
        username = self.admin_username.get().strip()
        password = self.admin_password.get().strip()

        if not username or not password:
            messagebox.showerror("Error", "Please fill all fields")
            return

        admin_id = self.db.authenticate_admin(username, password)
        if admin_id:
            self.switch_callback('admin_dashboard', {'admin_id': admin_id, 'username': username})
        else:
            messagebox.showerror("Error", "Invalid credentials")

    def admin_register(self):
        """Handle admin registration"""
        username = self.admin_username.get().strip()
        password = self.admin_password.get().strip()

        if not username or not password:
            messagebox.showerror("Error", "Please fill all fields")
            return

        if len(password) < 6:
            messagebox.showerror("Error", "Password must be at least 6 characters")
            return

        if self.db.register_admin(username, password):
            messagebox.showinfo("Success", "Admin registered successfully!")
            self.check_admin_exists()
            self.admin_username.delete(0, tk.END)
            self.admin_password.delete(0, tk.END)
        else:
            messagebox.showerror("Error", "Username already exists")

    def student_login(self):
        """Handle student login"""
        username = self.student_username.get().strip()
        password = self.student_password.get().strip()

        if not username or not password:
            messagebox.showerror("Error", "Please fill all fields")
            return

        student_data = self.db.authenticate_student(username, password)
        if student_data:
            student_id, student_name = student_data
            self.switch_callback('student_dashboard', {
                'student_id': student_id, 
                'username': username, 
                'name': student_name
            })
        else:
            messagebox.showerror("Error", "Invalid credentials")
