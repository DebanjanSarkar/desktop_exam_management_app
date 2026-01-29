"""
Database Configuration for Exam System
"""

# MySQL Database Configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',  # Change this to your MySQL username
    'password': '1234',  # Change this to your MySQL password
    'database': 'exam_system_db',
    'charset': 'utf8mb4'
}

# Application Configuration
APP_CONFIG = {
    'title': 'Professional Exam System',
    'geometry': '1200x800',
    'min_size': (1000, 700),
    'color_scheme': {
        'primary': '#6366f1',      # Indigo
        'secondary': '#8b5cf6',    # Purple  
        'success': '#10b981',      # Emerald
        'danger': '#ef4444',       # Red
        'warning': '#f59e0b',      # Amber
        'background': '#f8fafc',   # Slate 50
        'surface': '#ffffff',      # White
        'text': '#1e293b',         # Slate 800
        'text_light': '#64748b',   # Slate 500
        'border': '#e2e8f0'        # Slate 200
    },
    'fonts': {
        'default': ('Segoe UI', 10),
        'heading': ('Segoe UI', 14, 'bold'),
        'large': ('Segoe UI', 12),
        'small': ('Segoe UI', 9)
    }
}
