"""
Admin Dashboard module for Exam System
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import Database
from config import APP_CONFIG
import openpyxl
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

class AdminDashboard(tk.Frame):
    def __init__(self, parent, switch_callback, admin_data):
        super().__init__(parent, bg=APP_CONFIG['color_scheme']['background'])
        self.switch_callback = switch_callback
        self.admin_data = admin_data
        self.db = Database()
        self.current_exam_id = None
        self.setup_ui()

    def setup_ui(self):
        """Setup admin dashboard UI"""
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Sidebar
        self.setup_sidebar()

        # Main content area
        self.content_frame = tk.Frame(self, bg=APP_CONFIG['color_scheme']['surface'])
        self.content_frame.grid(row=0, column=1, sticky='nsew', padx=(0, 10), pady=10)

        # Show dashboard by default
        self.show_dashboard()

    def setup_sidebar(self):
        """Setup sidebar navigation"""
        sidebar = tk.Frame(self, bg=APP_CONFIG['color_scheme']['primary'], width=200)
        sidebar.grid(row=0, column=0, sticky='ns', padx=(10, 0), pady=10)
        sidebar.grid_propagate(False)

        # Title
        title_label = tk.Label(sidebar, text="Admin Panel", 
                              font=APP_CONFIG['fonts']['heading'],
                              bg=APP_CONFIG['color_scheme']['primary'], fg='white')
        title_label.pack(pady=20)

        # Welcome message
        welcome_label = tk.Label(sidebar, text=f"Welcome, {self.admin_data['username']}", 
                                font=APP_CONFIG['fonts']['small'],
                                bg=APP_CONFIG['color_scheme']['primary'], fg='white')
        welcome_label.pack(pady=(0, 20))

        # Navigation buttons
        nav_buttons = [
            ("Dashboard", self.show_dashboard),
            ("Manage Exams", self.show_exams),
            ("Manage Questions", self.show_questions),
            ("Student Accounts", self.show_students),
            ("View Results", self.show_results),
            ("Logout", self.logout)
        ]

        for text, command in nav_buttons:
            btn = tk.Button(sidebar, text=text, font=APP_CONFIG['fonts']['default'],
                           bg=APP_CONFIG['color_scheme']['surface'], fg=APP_CONFIG['color_scheme']['text'],
                           relief='flat', bd=0, command=command, cursor='hand2')
            btn.pack(fill='x', padx=10, pady=5)

    def clear_content(self):
        """Clear main content area"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def show_dashboard(self):
        """Show main dashboard"""
        self.clear_content()

        # Title
        title = tk.Label(self.content_frame, text="Dashboard", 
                        font=APP_CONFIG['fonts']['heading'],
                        bg=APP_CONFIG['color_scheme']['surface'])
        title.pack(pady=20)

        # Stats frame
        stats_frame = tk.Frame(self.content_frame, bg=APP_CONFIG['color_scheme']['surface'])
        stats_frame.pack(pady=20)

        # Get statistics
        exams = self.db.get_exams()
        students = self.db.get_students()
        results = self.db.get_results()

        # Stats cards
        stats = [
            ("Total Exams", len(exams), APP_CONFIG['color_scheme']['primary']),
            ("Total Students", len(students), APP_CONFIG['color_scheme']['success']),
            ("Total Results", len(results), APP_CONFIG['color_scheme']['warning'])
        ]

        for i, (label, value, color) in enumerate(stats):
            card = tk.Frame(stats_frame, bg=color, relief='raised', bd=2)
            card.grid(row=0, column=i, padx=20, pady=10, ipadx=20, ipady=10)

            tk.Label(card, text=str(value), font=('Segoe UI', 20, 'bold'),
                    bg=color, fg='white').pack()
            tk.Label(card, text=label, font=APP_CONFIG['fonts']['default'],
                    bg=color, fg='white').pack()

    def open_edit_exam_dialog(self, exam_id):
        exam = None
        # Get exam data from DB
        exams = self.db.get_exams()
        for e in exams:
            if e[0] == exam_id:
                exam = e
                break
        if not exam:
            messagebox.showerror("Error", "Exam not found")
            return

        dialog = tk.Toplevel(self)
        dialog.title("Edit Exam")
        dialog.geometry("400x350")

        tk.Label(dialog, text="Exam Title:", font=APP_CONFIG['fonts']['default']).pack(pady=5)
        title_entry = tk.Entry(dialog, font=APP_CONFIG['fonts']['default'], width=40)
        title_entry.pack(pady=5)
        title_entry.insert(0, exam[1])  # Pre-fill with existing title

        tk.Label(dialog, text="Description:", font=APP_CONFIG['fonts']['default']).pack(pady=5)
        desc_text = tk.Text(dialog, height=5, width=40, font=APP_CONFIG['fonts']['default'])
        desc_text.pack(pady=5)
        desc_text.insert("1.0", exam[2])  # Pre-fill description

        tk.Label(dialog, text="Time Limit (minutes):", font=APP_CONFIG['fonts']['default']).pack(pady=5)
        time_entry = tk.Entry(dialog, font=APP_CONFIG['fonts']['default'], width=40)
        time_entry.pack(pady=5)
        time_entry.insert(0, exam[3])  # Pre-fill time limit

        def save_changes():
            title = title_entry.get().strip()
            description = desc_text.get("1.0", tk.END).strip()
            try:
                time_limit = int(time_entry.get().strip())
            except ValueError:
                messagebox.showerror("Error", "Invalid time limit")
                return
            if not title:
                messagebox.showerror("Error", "Title is required")
                return
            # Update exam in DB
            self.db.update_exam(exam_id, title, description, time_limit)
            messagebox.showinfo("Success", "Exam updated successfully!")
            dialog.destroy()
            self.load_exams()

        tk.Button(dialog, text="Save Changes", bg=APP_CONFIG['color_scheme']['primary'],
                  fg='white', relief='flat', bd=0, command=save_changes, cursor='hand2').pack(pady=20)

    def on_exam_double_click(self, event):
        selection = self.exam_tree.selection()
        if not selection:
            return
        exam_data = self.exam_tree.item(selection[0])['values']
        exam_id = exam_data[0]
        self.open_edit_exam_dialog(exam_id)

    def show_exams(self):
        """Show exam management"""
        self.clear_content()

        # Title
        title = tk.Label(self.content_frame, text="Manage Exams", 
                        font=APP_CONFIG['fonts']['heading'],
                        bg=APP_CONFIG['color_scheme']['surface'])
        title.pack(pady=20)

        # Create exam button
        create_btn = tk.Button(self.content_frame, text="Create New Exam",
                              font=APP_CONFIG['fonts']['default'],
                              bg=APP_CONFIG['color_scheme']['success'], fg='white',
                              relief='flat', bd=0, command=self.create_exam_dialog,
                              cursor='hand2')
        create_btn.pack(pady=10)

        # Exams list frame
        list_frame = tk.Frame(self.content_frame, bg=APP_CONFIG['color_scheme']['surface'])
        list_frame.pack(fill='both', expand=True, pady=20)

        # Treeview for exams
        columns = ('ID', 'Title', 'Description', 'Time Limit')
        self.exam_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)

        # Configure different widths per column
        self.exam_tree.column('ID', width=50, anchor='center')  # Small width for ID
        self.exam_tree.column('Title', width=200, anchor='w')  # Medium width for Title
        self.exam_tree.column('Description', width=400, anchor='w')  # Larger width for Description
        self.exam_tree.column('Time Limit', width=100, anchor='center')  # Medium width for Time Limit
        for col in columns:
            self.exam_tree.heading(col, text=col)


        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.exam_tree.yview)
        self.exam_tree.configure(yscrollcommand=scrollbar.set)

        self.exam_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        self.exam_tree.bind("<Double-1>", self.on_exam_double_click)

        # Buttons frame
        btn_frame = tk.Frame(self.content_frame, bg=APP_CONFIG['color_scheme']['surface'])
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="Delete Exam", bg=APP_CONFIG['color_scheme']['danger'],
                 fg='white', relief='flat', bd=0, command=self.delete_exam,
                 cursor='hand2').pack(side='left', padx=5)

        # Load exams
        self.load_exams()

    def load_exams(self):
        """Load exams into treeview"""
        for item in self.exam_tree.get_children():
            self.exam_tree.delete(item)

        exams = self.db.get_exams()
        for exam in exams:
            self.exam_tree.insert('', 'end', values=exam)

    def create_exam_dialog(self):
        """Create exam dialog"""
        dialog = tk.Toplevel(self)
        dialog.title("Create New Exam")
        dialog.geometry("400x350")
        dialog.bg = APP_CONFIG['color_scheme']['surface']

        # Form fields
        tk.Label(dialog, text="Exam Title:", font=APP_CONFIG['fonts']['default']).pack(pady=5)
        title_entry = tk.Entry(dialog, font=APP_CONFIG['fonts']['default'], width=40)
        title_entry.pack(pady=5)

        tk.Label(dialog, text="Description:", font=APP_CONFIG['fonts']['default']).pack(pady=5)
        desc_text = tk.Text(dialog, height=5, width=40, font=APP_CONFIG['fonts']['default'])
        desc_text.pack(pady=5)

        tk.Label(dialog, text="Time Limit (minutes):", font=APP_CONFIG['fonts']['default']).pack(pady=5)
        time_entry = tk.Entry(dialog, font=APP_CONFIG['fonts']['default'], width=40)
        time_entry.pack(pady=5)

        def save_exam():
            title = title_entry.get().strip()
            description = desc_text.get("1.0", tk.END).strip()
            try:
                time_limit = int(time_entry.get().strip())
            except ValueError:
                messagebox.showerror("Error", "Invalid time limit")
                return

            if not title:
                messagebox.showerror("Error", "Title is required")
                return

            exam_id = self.db.create_exam(title, description, time_limit, self.admin_data['admin_id'])
            messagebox.showinfo("Success", f"Exam created successfully! ID: {exam_id}")
            dialog.destroy()
            self.load_exams()

        tk.Button(dialog, text="Create Exam", bg=APP_CONFIG['color_scheme']['primary'],
                 fg='white', relief='flat', bd=0, command=save_exam,
                 cursor='hand2').pack(pady=20)

    def delete_exam(self):
        """Delete selected exam"""
        selection = self.exam_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select an exam to delete")
            return

        exam_data = self.exam_tree.item(selection[0])['values']
        exam_id = exam_data[0]

        if messagebox.askyesno("Confirm", f"Delete exam '{exam_data[1]}'?"):
            self.db.delete_exam(exam_id)
            messagebox.showinfo("Success", "Exam deleted successfully!")
            self.load_exams()

    def show_questions(self):
        self.clear_content()

        # Title
        title = tk.Label(self.content_frame, text="Manage Questions",
                         font=APP_CONFIG['fonts']['heading'],
                         bg=APP_CONFIG['color_scheme']['surface'])
        title.pack(pady=20)

        # Exam selection
        exam_frame = tk.Frame(self.content_frame, bg=APP_CONFIG['color_scheme']['surface'])
        exam_frame.pack(pady=10)

        tk.Label(exam_frame, text="Select Exam:", font=APP_CONFIG['fonts']['default'],
                 bg=APP_CONFIG['color_scheme']['surface']).pack(side='left', padx=5)

        self.exam_var = tk.StringVar()
        self.exam_combo = ttk.Combobox(exam_frame, textvariable=self.exam_var, width=30)
        self.exam_combo.pack(side='left', padx=5)
        self.exam_combo.bind('<<ComboboxSelected>>', self.on_exam_selected)

        self.load_exam_options()

        add_btn = tk.Button(self.content_frame, text="Add Question",
                            font=APP_CONFIG['fonts']['default'],
                            bg=APP_CONFIG['color_scheme']['success'], fg='white',
                            relief='flat', bd=0, command=self.open_question_dialog,
                            cursor='hand2')
        add_btn.pack(pady=10)

        # Scrollable questions container
        container = tk.Frame(self.content_frame, bg=APP_CONFIG['color_scheme']['surface'])
        container.pack(fill='both', expand=True, pady=20)

        canvas = tk.Canvas(container, bg=APP_CONFIG['color_scheme']['surface'], highlightthickness=0)
        canvas.pack(side='left', fill='both', expand=True)

        scrollbar = tk.Scrollbar(container, orient='vertical', command=canvas.yview)
        scrollbar.pack(side='right', fill='y')

        canvas.configure(yscrollcommand=scrollbar.set)

        self.questions_frame = tk.Frame(canvas, bg=APP_CONFIG['color_scheme']['surface'])
        window = canvas.create_window((0, 0), window=self.questions_frame, anchor='nw')

        def on_frame_configure(event):
            canvas.configure(scrollregion=canvas.bbox("all"))
            # Ensure frame width matches canvas width
            canvas.itemconfig(window, width=canvas.winfo_width())

        self.questions_frame.bind("<Configure>", on_frame_configure)

    def load_exam_options(self):
        """Load exam options into combobox"""
        exams = self.db.get_exams()
        exam_options = [f"{exam[0]} - {exam[1]}" for exam in exams]
        self.exam_combo['values'] = exam_options

    def on_exam_selected(self, event):
        """Handle exam selection"""
        selection = self.exam_var.get()
        if selection:
            self.current_exam_id = int(selection.split(' - ')[0])
            self.load_questions()

    def load_questions(self):
        """Load questions for selected exam"""
        for widget in self.questions_frame.winfo_children():
            widget.destroy()

        if not self.current_exam_id:
            return

        questions = self.db.get_exam_questions(self.current_exam_id)

        for i, question in enumerate(questions, 1):
            q_frame = tk.Frame(self.questions_frame, bg='white', relief='solid', bd=1)
            q_frame.pack(fill='x', pady=5, padx=10)

            tk.Label(q_frame, text=f"Q{i}: {question[1]}", font=APP_CONFIG['fonts']['default'],
                    bg='white', wraplength=800, justify='left').pack(anchor='w', padx=10, pady=5)

            options_text = f"A) {question[2]}  B) {question[3]}  C) {question[4]}  D) {question[5]}"
            tk.Label(q_frame, text=options_text, font=APP_CONFIG['fonts']['small'],
                    bg='white', wraplength=800, justify='left').pack(anchor='w', padx=10)

            tk.Label(q_frame, text=f"Correct: {question[6]}", font=APP_CONFIG['fonts']['small'],
                    bg='white', fg=APP_CONFIG['color_scheme']['success']).pack(anchor='w', padx=10, pady=(0, 5))

            # Edit button
            edit_btn = tk.Button(q_frame, text="Edit", bg=APP_CONFIG['color_scheme']['primary'], fg='white',
                                 relief='flat', bd=0, cursor='hand2',
                                 command=lambda q=question: self.open_question_dialog(q))
            edit_btn.pack(side='right', padx=5, pady=5)

            # Remove button
            remove_btn = tk.Button(q_frame, text="Remove", bg=APP_CONFIG['color_scheme']['danger'], fg='white',
                                   relief='flat', bd=0, cursor='hand2',
                                   command=lambda q=question: self.remove_question(q[0]))
            remove_btn.pack(side='right', padx=5, pady=5)

    def remove_question(self, question_id):
        if messagebox.askyesno("Confirm", "Delete this question?"):
            self.db.delete_question(question_id)  # Implement this method in your database.py
            messagebox.showinfo("Success", "Question removed.")
            self.load_questions()

    def open_question_dialog(self, question=None):
        dialog = tk.Toplevel(self)
        dialog.title("Edit Question" if question else "Add Question")
        dialog.geometry("600x500")

        # Question text
        tk.Label(dialog, text="Question:", font=APP_CONFIG['fonts']['default']).pack(pady=5)
        question_text = tk.Text(dialog, height=3, width=60, font=APP_CONFIG['fonts']['default'])
        question_text.pack(pady=5)
        if question:
            question_text.insert("1.0", question[1])

        # Options entries
        options = []
        option_labels = ['A', 'B', 'C', 'D']
        default_values = question[2:6] if question else ["", "", "", ""]
        for idx, opt in enumerate(option_labels):
            tk.Label(dialog, text=f"Option {opt}:", font=APP_CONFIG['fonts']['default']).pack(pady=2)
            entry = tk.Entry(dialog, font=APP_CONFIG['fonts']['default'], width=60)
            entry.pack(pady=2)
            if question:
                entry.insert(0, default_values[idx])
            options.append(entry)

        # Correct answer
        tk.Label(dialog, text="Correct Answer:", font=APP_CONFIG['fonts']['default']).pack(pady=5)
        correct_var = tk.StringVar(value=question[6] if question else 'A')
        correct_combo = ttk.Combobox(dialog, textvariable=correct_var, values=option_labels)
        correct_combo.pack(pady=5)

        def save_question():
            q_text = question_text.get("1.0", tk.END).strip()
            opt_values = [opt.get().strip() for opt in options]
            corr_answer = correct_var.get()

            if not q_text or not all(opt_values):
                messagebox.showerror("Error", "Please fill all fields")
                return

            if question:
                # Update existing question
                self.db.update_question(question[0], q_text, *opt_values, corr_answer)
                messagebox.showinfo("Success", "Question updated successfully!")
            else:
                # Add new question for current selected exam
                if self.current_exam_id is None:
                    messagebox.showerror("Error", "No exam selected")
                    return
                self.db.add_question(self.current_exam_id, q_text, *opt_values, corr_answer)
                messagebox.showinfo("Success", "Question added successfully!")

            dialog.destroy()
            self.load_questions()

        tk.Button(dialog, text="Save Question", bg=APP_CONFIG['color_scheme']['primary'],
                  fg='white', relief='flat', bd=0, command=save_question, cursor='hand2').pack(pady=20)

    def on_student_double_click(self, event):
        selection = self.student_tree.selection()
        if not selection:
            return
        student_data = self.student_tree.item(selection[0])['values']
        student = {
            'id': student_data[0],
            'name': student_data[1],
            'username': student_data[2]
        }
        self.open_student_dialog(student)

    def show_students(self):
        """Show student management"""
        self.clear_content()

        # Title
        title = tk.Label(self.content_frame, text="Student Accounts", 
                        font=APP_CONFIG['fonts']['heading'],
                        bg=APP_CONFIG['color_scheme']['surface'])
        title.pack(pady=20)

        # Create student button
        create_btn = tk.Button(self.content_frame, text="Create Student Account",
                              font=APP_CONFIG['fonts']['default'],
                              bg=APP_CONFIG['color_scheme']['success'], fg='white',
                              relief='flat', bd=0, command=self.open_student_dialog,
                              cursor='hand2')
        create_btn.pack(pady=10)

        # Students list
        list_frame = tk.Frame(self.content_frame, bg=APP_CONFIG['color_scheme']['surface'])
        list_frame.pack(fill='both', expand=True, pady=20)

        columns = ('ID', 'Name', 'Username', 'Created')
        self.student_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)

        for col in columns:
            self.student_tree.heading(col, text=col)
            self.student_tree.column(col, width=150)

        scrollbar2 = ttk.Scrollbar(list_frame, orient='vertical', command=self.student_tree.yview)
        self.student_tree.configure(yscrollcommand=scrollbar2.set)

        self.student_tree.pack(side='left', fill='both', expand=True)
        scrollbar2.pack(side='right', fill='y')

        self.student_tree.bind("<Double-1>", self.on_student_double_click)

        # Delete button
        tk.Button(self.content_frame, text="Delete Student", bg=APP_CONFIG['color_scheme']['danger'],
                 fg='white', relief='flat', bd=0, command=self.delete_student,
                 cursor='hand2').pack(pady=10)

        self.load_students()

    def load_students(self):
        """Load students into treeview"""
        for item in self.student_tree.get_children():
            self.student_tree.delete(item)

        students = self.db.get_students()
        for student in students:
            self.student_tree.insert('', 'end', values=student)

    def open_student_dialog(self, student=None):
        dialog = tk.Toplevel(self)
        dialog.title("Edit Student" if student else "Create Student")
        dialog.geometry("350x250")

        # Fields with pre-fill if student is given
        tk.Label(dialog, text="Student Name:", font=APP_CONFIG['fonts']['default']).pack(pady=5)
        name_entry = tk.Entry(dialog, font=APP_CONFIG['fonts']['default'], width=30)
        name_entry.pack(pady=5)
        if student:
            name_entry.insert(0, student['name'])

        tk.Label(dialog, text="Username:", font=APP_CONFIG['fonts']['default']).pack(pady=5)
        username_entry = tk.Entry(dialog, font=APP_CONFIG['fonts']['default'], width=30)
        username_entry.pack(pady=5)
        if student:
            username_entry.insert(0, student['username'])

        tk.Label(dialog, text="Password:", font=APP_CONFIG['fonts']['default']).pack(pady=5)
        password_entry = tk.Entry(dialog, font=APP_CONFIG['fonts']['default'], width=30, show="*")
        password_entry.pack(pady=5)

        def save_student():
            name = name_entry.get().strip()
            username = username_entry.get().strip()
            password = password_entry.get().strip()
            if not name or not username or (not password and not student):
                messagebox.showerror("Error", "Please fill all required fields")
                return

            if student:
                # Update existing student (consider password optional for update)
                self.db.update_student(student['id'], name, username, password)
                messagebox.showinfo("Success", "Student updated successfully!")
            else:
                # Create new student
                if not password:
                    messagebox.showerror("Error", "Password is required for new student")
                    return
                if self.db.register_student(name, username, password):
                    messagebox.showinfo("Success", "Student created successfully!")
                else:
                    messagebox.showerror("Error", "Username already exists")
                    return

            dialog.destroy()
            self.load_students()

        tk.Button(dialog, text="Save", bg=APP_CONFIG['color_scheme']['primary'],
                  fg='white', relief='flat', bd=0, command=save_student,
                  cursor='hand2').pack(pady=20)

    def delete_student(self):
        """Delete selected student"""
        selection = self.student_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a student to delete")
            return

        student_data = self.student_tree.item(selection[0])['values']
        student_id = student_data[0]

        if messagebox.askyesno("Confirm", f"Delete student '{student_data[1]}'?"):
            self.db.delete_student(student_id)
            messagebox.showinfo("Success", "Student deleted successfully!")
            self.load_students()

    def show_results(self):
        """Show results management"""
        self.clear_content()

        # Title
        title = tk.Label(self.content_frame, text="Exam Results", 
                        font=APP_CONFIG['fonts']['heading'],
                        bg=APP_CONFIG['color_scheme']['surface'])
        title.pack(pady=20)

        # Export buttons
        export_frame = tk.Frame(self.content_frame, bg=APP_CONFIG['color_scheme']['surface'])
        export_frame.pack(pady=10)

        tk.Button(export_frame, text="Export to Excel", bg=APP_CONFIG['color_scheme']['success'],
                 fg='white', relief='flat', bd=0, command=self.export_excel,
                 cursor='hand2').pack(side='left', padx=5)

        tk.Button(export_frame, text="Export to PDF", bg=APP_CONFIG['color_scheme']['danger'],
                 fg='white', relief='flat', bd=0, command=self.export_pdf,
                 cursor='hand2').pack(side='left', padx=5)

        # Results list
        list_frame = tk.Frame(self.content_frame, bg=APP_CONFIG['color_scheme']['surface'])
        list_frame.pack(fill='both', expand=True, pady=20)

        columns = ('ID', 'Student', 'Exam', 'Score', 'Total', 'Percentage', 'Date')
        self.results_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)

        for col in columns:
            self.results_tree.heading(col, text=col)
            self.results_tree.column(col, width=120)

        scrollbar3 = ttk.Scrollbar(list_frame, orient='vertical', command=self.results_tree.yview)
        self.results_tree.configure(yscrollcommand=scrollbar3.set)

        self.results_tree.pack(side='left', fill='both', expand=True)
        scrollbar3.pack(side='right', fill='y')

        self.load_results()

    def load_results(self):
        """Load results into treeview"""
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)

        results = self.db.get_results()
        for result in results:
            formatted_result = list(result)
            formatted_result[5] = f"{result[5]:.1f}%"  # Format percentage
            self.results_tree.insert('', 'end', values=formatted_result)

    def export_excel(self):
        """Export results to Excel"""
        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx")]
            )
            if not filename:
                return

            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Exam Results"

            # Headers
            headers = ['ID', 'Student', 'Exam', 'Score', 'Total', 'Percentage', 'Date']
            ws.append(headers)

            # Data
            results = self.db.get_results()
            for result in results:
                ws.append(result)

            wb.save(filename)
            messagebox.showinfo("Success", f"Results exported to {filename}")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to export: {e}")

    def export_pdf(self):
        """Export results to PDF"""
        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("PDF files", "*.pdf")]
            )
            if not filename:
                return

            c = canvas.Canvas(filename, pagesize=letter)
            width, height = letter

            # Title
            c.setFont("Helvetica-Bold", 16)
            c.drawString(50, height - 50, "Exam Results Report")

            # Headers
            c.setFont("Helvetica-Bold", 10)
            headers = ['Student', 'Exam', 'Score', 'Total', 'Percentage', 'Date']
            x_positions = [50, 150, 300, 350, 400, 470]

            y = height - 100
            for i, header in enumerate(headers):
                c.drawString(x_positions[i], y, header)

            # Data
            c.setFont("Helvetica", 9)
            results = self.db.get_results()

            for result in results:
                y -= 20
                if y < 50:  # New page if needed
                    c.showPage()
                    y = height - 50

                data = [result[1], result[2], str(result[3]), str(result[4]), 
                       f"{result[5]:.1f}%", str(result[6])]

                for i, item in enumerate(data):
                    c.drawString(x_positions[i], y, item[:20])  # Truncate long text

            c.save()
            messagebox.showinfo("Success", f"Results exported to {filename}")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to export: {e}")

    def logout(self):
        """Logout and return to auth"""
        self.switch_callback('auth', {})
