"""
Student Dashboard module for Exam System
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os
import time
import threading
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import Database
from config import APP_CONFIG

class StudentDashboard(tk.Frame):
    def __init__(self, parent, switch_callback, student_data):
        super().__init__(parent, bg=APP_CONFIG['color_scheme']['background'])
        self.switch_callback = switch_callback
        self.student_data = student_data
        self.db = Database()
        self.current_exam = None
        self.questions = []
        self.current_question = 0
        self.answers = {}
        self.timer_running = False
        self.time_left = 0
        self.setup_ui()

    def setup_ui(self):
        """Setup student dashboard UI"""
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Header
        self.setup_header()

        # Main content
        self.content_frame = tk.Frame(self, bg=APP_CONFIG['color_scheme']['surface'])
        self.content_frame.grid(row=1, column=0, sticky='nsew', padx=10, pady=(0, 10))

        # Show available exams
        self.show_exams()

    def setup_header(self):
        """Setup header with welcome message and logout"""
        header = tk.Frame(self, bg=APP_CONFIG['color_scheme']['primary'], height=80)
        header.grid(row=0, column=0, sticky='ew', padx=10, pady=(10, 0))
        header.grid_propagate(False)

        # Welcome message
        welcome_label = tk.Label(header, text=f"Welcome, {self.student_data['name']}", 
                                font=APP_CONFIG['fonts']['heading'],
                                bg=APP_CONFIG['color_scheme']['primary'], fg='white')
        welcome_label.pack(side='left', padx=20, pady=20)

        # Logout button
        logout_btn = tk.Button(header, text="Logout", font=APP_CONFIG['fonts']['default'],
                              bg=APP_CONFIG['color_scheme']['danger'], fg='white',
                              relief='flat', bd=0, command=self.logout, cursor='hand2')
        logout_btn.pack(side='right', padx=20, pady=20)

    def clear_content(self):
        """Clear main content area"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def show_exams(self):
        """Show available exams"""
        self.clear_content()

        # Title
        title = tk.Label(self.content_frame, text="Available Exams", 
                        font=APP_CONFIG['fonts']['heading'],
                        bg=APP_CONFIG['color_scheme']['surface'])
        title.pack(pady=20)

        # Exams container
        exams_frame = tk.Frame(self.content_frame, bg=APP_CONFIG['color_scheme']['surface'])
        exams_frame.pack(fill='both', expand=True, padx=20)

        # Get exams
        exams = self.db.get_exams()

        if not exams:
            tk.Label(exams_frame, text="No exams available", 
                    font=APP_CONFIG['fonts']['large'],
                    bg=APP_CONFIG['color_scheme']['surface']).pack(pady=50)
            return

        # Create exam cards
        for exam in exams:
            self.create_exam_card(exams_frame, exam)

    def create_exam_card(self, parent, exam):
        """Create exam card widget"""
        exam_id, title, description, time_limit = exam

        # Card frame
        card = tk.Frame(parent, bg='white', relief='solid', bd=1)
        card.pack(fill='x', pady=10, padx=10)

        # Card content
        content_frame = tk.Frame(card, bg='white')
        content_frame.pack(fill='both', expand=True, padx=20, pady=15)

        # Title
        title_label = tk.Label(content_frame, text=title, 
                              font=APP_CONFIG['fonts']['heading'],
                              bg='white', fg=APP_CONFIG['color_scheme']['text'])
        title_label.pack(anchor='w')

        # Description
        if description:
            desc_label = tk.Label(content_frame, text=description, 
                                 font=APP_CONFIG['fonts']['default'],
                                 bg='white', fg=APP_CONFIG['color_scheme']['text_light'],
                                 wraplength=600, justify='left')
            desc_label.pack(anchor='w', pady=(5, 0))

        # Time limit
        time_label = tk.Label(content_frame, text=f"Time Limit: {time_limit} minutes", 
                             font=APP_CONFIG['fonts']['small'],
                             bg='white', fg=APP_CONFIG['color_scheme']['warning'])
        time_label.pack(anchor='w', pady=(5, 0))

        # Start button
        start_btn = tk.Button(content_frame, text="Start Exam",
                             font=APP_CONFIG['fonts']['default'],
                             bg=APP_CONFIG['color_scheme']['primary'], fg='white',
                             relief='flat', bd=0, cursor='hand2',
                             command=lambda: self.start_exam(exam))
        start_btn.pack(anchor='w', pady=(10, 0))

    def start_exam(self, exam):
        """Start selected exam"""
        self.current_exam = exam
        self.questions = self.db.get_exam_questions(exam[0])

        if not self.questions:
            messagebox.showwarning("Warning", "This exam has no questions")
            return

        self.current_question = 0
        self.answers = {}
        self.time_left = exam[3] * 60  # Convert minutes to seconds

        # Confirmation dialog
        if messagebox.askyesno("Confirm", f"Start '{exam[1]}'?\nTime limit: {exam[3]} minutes"):
            self.show_exam_interface()
            self.start_timer()

    def show_exam_interface(self):
        """Show exam taking interface"""
        self.clear_content()

        # Timer and progress frame
        timer_frame = tk.Frame(self.content_frame, bg=APP_CONFIG['color_scheme']['primary'], height=60)
        timer_frame.pack(fill='x', pady=(0, 10))
        timer_frame.grid_propagate(False)

        # Timer label
        self.timer_label = tk.Label(timer_frame, text="", font=APP_CONFIG['fonts']['heading'],
                                   bg=APP_CONFIG['color_scheme']['primary'], fg='white')
        self.timer_label.pack(side='left', padx=20, pady=15)

        # Progress label
        self.progress_label = tk.Label(timer_frame, text="", font=APP_CONFIG['fonts']['default'],
                                      bg=APP_CONFIG['color_scheme']['primary'], fg='white')
        self.progress_label.pack(side='right', padx=20, pady=15)

        # Question frame
        self.question_frame = tk.Frame(self.content_frame, bg=APP_CONFIG['color_scheme']['surface'])
        self.question_frame.pack(fill='both', expand=True, padx=20)

        # Navigation frame
        nav_frame = tk.Frame(self.content_frame, bg=APP_CONFIG['color_scheme']['surface'])
        nav_frame.pack(fill='x', pady=10)

        # Navigation buttons
        self.prev_btn = tk.Button(nav_frame, text="Previous", font=APP_CONFIG['fonts']['default'],
                                 bg=APP_CONFIG['color_scheme']['text_light'], fg='white',
                                 relief='flat', bd=0, command=self.prev_question, cursor='hand2')
        self.prev_btn.pack(side='left', padx=20)

        self.submit_btn = tk.Button(nav_frame, text="Submit Exam", font=APP_CONFIG['fonts']['default'],
                                   bg=APP_CONFIG['color_scheme']['danger'], fg='white',
                                   relief='flat', bd=0, command=self.submit_exam, cursor='hand2')
        self.submit_btn.pack(side='right', padx=20)

        self.next_btn = tk.Button(nav_frame, text="Next", font=APP_CONFIG['fonts']['default'],
                                 bg=APP_CONFIG['color_scheme']['primary'], fg='white',
                                 relief='flat', bd=0, command=self.next_question, cursor='hand2')
        self.next_btn.pack(side='right', padx=(0, 10))

        # Show first question
        self.show_question()

    def show_question(self):
        """Show current question"""
        # Clear question frame
        for widget in self.question_frame.winfo_children():
            widget.destroy()

        if self.current_question >= len(self.questions):
            return

        question_data = self.questions[self.current_question]
        question_id, question_text, opt_a, opt_b, opt_c, opt_d, correct = question_data

        # Update progress
        self.progress_label.config(text=f"Question {self.current_question + 1} of {len(self.questions)}")

        # Question text
        q_label = tk.Label(self.question_frame, text=f"Q{self.current_question + 1}: {question_text}",
                          font=APP_CONFIG['fonts']['large'], bg=APP_CONFIG['color_scheme']['surface'],
                          wraplength=800, justify='left')
        q_label.pack(anchor='w', pady=20)

        # Options
        self.answer_var = tk.StringVar()

        # Set current answer if exists
        if self.current_question in self.answers:
            self.answer_var.set(self.answers[self.current_question])

        options = [('A', opt_a), ('B', opt_b), ('C', opt_c), ('D', opt_d)]

        for option, text in options:
            option_frame = tk.Frame(self.question_frame, bg='white', relief='solid', bd=1)
            option_frame.pack(fill='x', pady=5, padx=20)

            rb = tk.Radiobutton(option_frame, text=f"{option}) {text}",
                               font=APP_CONFIG['fonts']['default'], bg='white',
                               variable=self.answer_var, value=option,
                               command=self.save_answer, cursor='hand2')
            rb.pack(anchor='w', padx=10, pady=10)

        # Update navigation buttons
        self.prev_btn.config(state='normal' if self.current_question > 0 else 'disabled')
        self.next_btn.config(state='normal' if self.current_question < len(self.questions) - 1 else 'disabled')

    def save_answer(self):
        """Save current answer"""
        self.answers[self.current_question] = self.answer_var.get()

    def prev_question(self):
        """Go to previous question"""
        if self.current_question > 0:
            self.save_answer()
            self.current_question -= 1
            self.show_question()

    def next_question(self):
        """Go to next question"""
        if self.current_question < len(self.questions) - 1:
            self.save_answer()
            self.current_question += 1
            self.show_question()

    def start_timer(self):
        """Start exam timer"""
        self.timer_running = True
        self.update_timer()

    def update_timer(self):
        """Update timer display"""
        if not self.timer_running:
            return

        if self.time_left <= 0:
            self.timer_running = False
            messagebox.showinfo("Time's Up!", "Exam time has ended. Submitting automatically.")
            self.submit_exam()
            return

        # Format time
        minutes = self.time_left // 60
        seconds = self.time_left % 60
        time_str = f"Time Left: {minutes:02d}:{seconds:02d}"

        if hasattr(self, 'timer_label'):
            self.timer_label.config(text=time_str)

        # Schedule next update
        self.time_left -= 1
        self.after(1000, self.update_timer)

    def submit_exam(self):
        """Submit exam and show results"""
        if not messagebox.askyesno("Confirm", "Submit exam? You cannot change answers after submission."):
            return

        self.timer_running = False

        # Calculate score
        score = 0
        total_questions = len(self.questions)

        for i, question in enumerate(self.questions):
            correct_answer = question[6]
            if i in self.answers and self.answers[i] == correct_answer:
                score += 1

        # Save result to database
        time_taken = (self.current_exam[3] * 60) - self.time_left
        self.db.save_result(self.student_data['student_id'], self.current_exam[0], 
                           score, total_questions, time_taken)

        # Show results
        self.show_results(score, total_questions, time_taken)

    def show_results(self, score, total_questions, time_taken):
        """Show exam results"""
        self.clear_content()

        # Results card
        results_frame = tk.Frame(self.content_frame, bg='white', relief='solid', bd=2)
        results_frame.place(relx=0.5, rely=0.5, anchor='center', width=500, height=400)

        # Title
        tk.Label(results_frame, text="Exam Results", font=('Segoe UI', 20, 'bold'),
                bg='white', fg=APP_CONFIG['color_scheme']['primary']).pack(pady=30)

        # Exam title
        tk.Label(results_frame, text=self.current_exam[1], font=APP_CONFIG['fonts']['heading'],
                bg='white', fg=APP_CONFIG['color_scheme']['text']).pack(pady=5)

        # Score
        percentage = (score / total_questions) * 100
        score_color = APP_CONFIG['color_scheme']['success'] if percentage >= 60 else APP_CONFIG['color_scheme']['danger']

        tk.Label(results_frame, text=f"Score: {score}/{total_questions}", 
                font=APP_CONFIG['fonts']['large'], bg='white', fg=score_color).pack(pady=10)

        tk.Label(results_frame, text=f"Percentage: {percentage:.1f}%", 
                font=APP_CONFIG['fonts']['large'], bg='white', fg=score_color).pack(pady=5)

        # Time taken
        time_minutes = time_taken // 60
        time_seconds = time_taken % 60
        tk.Label(results_frame, text=f"Time Taken: {time_minutes}m {time_seconds}s", 
                font=APP_CONFIG['fonts']['default'], bg='white').pack(pady=10)

        # Performance message
        if percentage >= 80:
            message = "Excellent work! 🎉"
            msg_color = APP_CONFIG['color_scheme']['success']
        elif percentage >= 60:
            message = "Good job! 👍"
            msg_color = APP_CONFIG['color_scheme']['warning']
        else:
            message = "Keep practicing! 📚"
            msg_color = APP_CONFIG['color_scheme']['danger']

        tk.Label(results_frame, text=message, font=APP_CONFIG['fonts']['large'],
                bg='white', fg=msg_color).pack(pady=15)

        # Back to exams button
        tk.Button(results_frame, text="Back to Exams", font=APP_CONFIG['fonts']['default'],
                 bg=APP_CONFIG['color_scheme']['primary'], fg='white',
                 relief='flat', bd=0, command=self.show_exams, cursor='hand2').pack(pady=20)

    def logout(self):
        """Logout and return to auth"""
        self.timer_running = False
        self.switch_callback('auth', {})
