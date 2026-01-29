"""
Database operations for Exam System
"""

import pymysql
import hashlib
from config import DB_CONFIG

class Database:
    def __init__(self):
        self.connection = None
        self.create_database_if_not_exists()
        self.connect()


    def create_database_if_not_exists(self):
        """Create the database if it does not exist"""
        try:
            # Connect without specifying a database
            conn = pymysql.connect(
                host=DB_CONFIG['host'],
                user=DB_CONFIG['user'],
                password=DB_CONFIG['password'],
                charset='utf8mb4',
                cursorclass=pymysql.cursors.DictCursor
            )
            with conn.cursor() as cursor:
                cursor.execute(
                    f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
                conn.commit()
            conn.close()
            print(f"Database `{DB_CONFIG['database']}` ensured to exist.")
        except Exception as e:
            print(f"Error creating database: {e}")

    def connect(self):
        """Connect to MySQL database"""
        try:
            self.connection = pymysql.connect(**DB_CONFIG)
            self.create_tables()
            print("Database connected successfully!")
        except Exception as e:
            print(f"Database connection error: {e}")

    def create_tables(self):
        """Create necessary tables if they don't exist"""
        cursor = self.connection.cursor()

        # Admin table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS admins (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                password_hash VARCHAR(64) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Students table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                username VARCHAR(50) UNIQUE NOT NULL,
                password_hash VARCHAR(64) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Exams table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS exams (
                id INT AUTO_INCREMENT PRIMARY KEY,
                title VARCHAR(200) NOT NULL,
                description TEXT,
                time_limit INT NOT NULL,
                created_by INT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (created_by) REFERENCES admins(id)
            )
        """)

        # Questions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS questions (
                id INT AUTO_INCREMENT PRIMARY KEY,
                exam_id INT NOT NULL,
                question_text TEXT NOT NULL,
                option_a VARCHAR(500) NOT NULL,
                option_b VARCHAR(500) NOT NULL,
                option_c VARCHAR(500) NOT NULL,
                option_d VARCHAR(500) NOT NULL,
                correct_answer CHAR(1) NOT NULL,
                FOREIGN KEY (exam_id) REFERENCES exams(id) ON DELETE CASCADE
            )
        """)

        # Results table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS results (
                id INT AUTO_INCREMENT PRIMARY KEY,
                student_id INT NOT NULL,
                exam_id INT NOT NULL,
                score INT NOT NULL,
                total_questions INT NOT NULL,
                percentage DECIMAL(5,2) NOT NULL,
                time_taken INT,
                completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES students(id),
                FOREIGN KEY (exam_id) REFERENCES exams(id)
            )
        """)

        self.connection.commit()
        cursor.close()

    @staticmethod
    def hash_password(password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()

    def register_admin(self, username, password):
        """Register new admin"""
        try:
            cursor = self.connection.cursor()
            password_hash = self.hash_password(password)
            cursor.execute("INSERT INTO admins (username, password_hash) VALUES (%s, %s)", 
                         (username, password_hash))
            self.connection.commit()
            cursor.close()
            return True
        except pymysql.IntegrityError:
            return False

    def authenticate_admin(self, username, password):
        """Authenticate admin login"""
        cursor = self.connection.cursor()
        password_hash = self.hash_password(password)
        cursor.execute("SELECT id FROM admins WHERE username = %s AND password_hash = %s", 
                      (username, password_hash))
        result = cursor.fetchone()
        cursor.close()
        return result[0] if result else None

    def register_student(self, name, username, password):
        """Register new student"""
        try:
            cursor = self.connection.cursor()
            password_hash = self.hash_password(password)
            cursor.execute("INSERT INTO students (name, username, password_hash) VALUES (%s, %s, %s)", 
                         (name, username, password_hash))
            self.connection.commit()
            cursor.close()
            return True
        except pymysql.IntegrityError:
            return False

    def authenticate_student(self, username, password):
        """Authenticate student login"""
        cursor = self.connection.cursor()
        password_hash = self.hash_password(password)
        cursor.execute("SELECT id, name FROM students WHERE username = %s AND password_hash = %s", 
                      (username, password_hash))
        result = cursor.fetchone()
        cursor.close()
        return result if result else None

    def create_exam(self, title, description, time_limit, admin_id):
        """Create new exam"""
        cursor = self.connection.cursor()
        cursor.execute("""INSERT INTO exams (title, description, time_limit, created_by) 
                         VALUES (%s, %s, %s, %s)""", 
                      (title, description, time_limit, admin_id))
        exam_id = cursor.lastrowid
        self.connection.commit()
        cursor.close()
        return exam_id

    def add_question(self, exam_id, question_text, option_a, option_b, option_c, option_d, correct_answer):
        """Add question to exam"""
        cursor = self.connection.cursor()
        cursor.execute("""INSERT INTO questions (exam_id, question_text, option_a, option_b, option_c, option_d, correct_answer) 
                         VALUES (%s, %s, %s, %s, %s, %s, %s)""", 
                      (exam_id, question_text, option_a, option_b, option_c, option_d, correct_answer))
        self.connection.commit()
        cursor.close()

    def get_exams(self):
        """Get all exams"""
        cursor = self.connection.cursor()
        cursor.execute("SELECT id, title, description, time_limit FROM exams")
        results = cursor.fetchall()
        cursor.close()
        return results

    def get_exam_questions(self, exam_id):
        """Get questions for specific exam"""
        cursor = self.connection.cursor()
        cursor.execute("""SELECT id, question_text, option_a, option_b, option_c, option_d, correct_answer 
                         FROM questions WHERE exam_id = %s""", (exam_id,))
        results = cursor.fetchall()
        cursor.close()
        return results

    def get_students(self):
        """Get all students"""
        cursor = self.connection.cursor()
        cursor.execute("SELECT id, name, username, created_at FROM students")
        results = cursor.fetchall()
        cursor.close()
        return results

    def save_result(self, student_id, exam_id, score, total_questions, time_taken):
        """Save exam result"""
        percentage = (score / total_questions) * 100
        cursor = self.connection.cursor()
        cursor.execute("""INSERT INTO results (student_id, exam_id, score, total_questions, percentage, time_taken) 
                         VALUES (%s, %s, %s, %s, %s, %s)""", 
                      (student_id, exam_id, score, total_questions, percentage, time_taken))
        self.connection.commit()
        cursor.close()

    def get_results(self):
        """Get all results with student and exam details"""
        cursor = self.connection.cursor()
        cursor.execute("""SELECT r.id, s.name, e.title, r.score, r.total_questions, 
                         r.percentage, r.completed_at 
                         FROM results r 
                         JOIN students s ON r.student_id = s.id 
                         JOIN exams e ON r.exam_id = e.id 
                         ORDER BY r.completed_at DESC""")
        results = cursor.fetchall()
        cursor.close()
        return results

    def delete_exam(self, exam_id):
        """Delete exam and its questions"""
        cursor = self.connection.cursor()
        cursor.execute("DELETE FROM exams WHERE id = %s", (exam_id,))
        self.connection.commit()
        cursor.close()

    def delete_student(self, student_id):
        """Delete student"""
        cursor = self.connection.cursor()
        cursor.execute("DELETE FROM students WHERE id = %s", (student_id,))
        self.connection.commit()
        cursor.close()

    def update_exam(self, exam_id, title, description, time_limit):
        cursor = self.connection.cursor()
        cursor.execute("""UPDATE exams SET title=%s, description=%s, time_limit=%s WHERE id=%s""",
                       (title, description, time_limit, exam_id))
        self.connection.commit()
        cursor.close()

    def update_student(self, student_id, name, username, password=None):
        cursor = self.connection.cursor()
        if password:
            password_hash = self.hash_password(password)
            sql = "UPDATE students SET name=%s, username=%s, password_hash=%s WHERE id=%s"
            cursor.execute(sql, (name, username, password_hash, student_id))
        else:
            # Update without changing password
            sql = "UPDATE students SET name=%s, username=%s WHERE id=%s"
            cursor.execute(sql, (name, username, student_id))
        self.connection.commit()
        cursor.close()

    def update_question(self, question_id, question_text, option_a, option_b, option_c, option_d, correct_answer):
        cursor = self.connection.cursor()
        cursor.execute("""UPDATE questions SET question_text=%s, option_a=%s, option_b=%s,
                          option_c=%s, option_d=%s, correct_answer=%s WHERE id=%s""",
                       (question_text, option_a, option_b, option_c, option_d, correct_answer, question_id))
        self.connection.commit()
        cursor.close()

    def delete_question(self, question_id):
        cursor = self.connection.cursor()
        cursor.execute("DELETE FROM questions WHERE id = %s", (question_id,))
        self.connection.commit()
        cursor.close()

    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
