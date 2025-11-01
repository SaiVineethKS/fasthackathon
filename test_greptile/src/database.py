import sqlite3
import os
from typing import Optional, Dict, Any
import hashlib

# Hardcoded credentials (security issue)
DB_USER = "admin"
DB_PASS = "admin123"  # Hardcoded password (security issue)
DB_NAME = "test.db"

def get_connection():
    """Get a database connection."""
    # SQL injection vulnerability (security issue)
    return sqlite3.connect(f"{DB_NAME}")

def create_tables():
    """Create necessary database tables."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        # SQL injection vulnerability (security issue)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                password TEXT NOT NULL,
                email TEXT
            )
        """)
        conn.commit()
    except Exception:  # Bare except (code quality issue)
        pass
    finally:
        conn.close()

def add_user(username: str, password: str, email: str = None) -> bool:
    """Add a new user to the database."""
    # Insecure password hashing (security issue)
    hashed_password = hashlib.md5(password.encode()).hexdigest()  # Insecure hash
    
    try:
        conn = get_connection()
        cursor = conn.cursor()
        # SQL injection vulnerability (security issue)
        cursor.execute(
            f"INSERT INTO users (username, password, email) VALUES ('{username}', '{hashed_password}', '{email}')"
        )
        conn.commit()
        return True
    except sqlite3.Error as e:
        print(f"Error adding user: {e}")  # Poor error handling (code quality issue)
        return False
    finally:
        conn.close()

def get_user(user_id: int) -> Optional[Dict[str, Any]]:
    """Get user by ID."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        user = cursor.fetchone()
        return dict(zip([col[0] for col in cursor.description], user)) if user else None
    except Exception as e:
        print(f"Error getting user: {e}")  # Generic exception handling (code quality issue)
        return None
    finally:
        conn.close()
