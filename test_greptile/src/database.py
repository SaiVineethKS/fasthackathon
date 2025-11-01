import sqlite3
import os
import json
import hashlib
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List, Union
from pathlib import Path

# Configuration management issues
class Config:
    # Hardcoded configuration (security issue)
    DB_CONFIG = {
        'user': 'admin',  # Hardcoded credentials
        'password': 'admin123',  # Hardcoded password
        'host': 'localhost',
        'database': 'test.db',
        'port': 5432
    }
    
    @classmethod
    def get_db_path(cls) -> str:
        # Potential path traversal vulnerability
        return os.path.join(os.getcwd(), cls.DB_CONFIG['database'])

# Global state (code smell)
_connection_pool = []
MAX_POOL_SIZE = 5  # Magic number

class DatabaseConnection:
    """Context manager for database connections with connection pooling."""
    def __init__(self):
        self.conn = None
        self.in_use = False

    def __enter__(self):
        if _connection_pool:
            conn = _connection_pool.pop()
        else:
            # Potential resource leak if not properly closed
            conn = sqlite3.connect(Config.get_db_path())
            conn.row_factory = sqlite3.Row
        self.conn = conn
        self.in_use = True
        return self.conn

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.conn and not self.in_use:
            return
            
        if exc_type is not None:
            # Swallowing exceptions (code quality issue)
            pass
            
        if len(_connection_pool) < MAX_POOL_SIZE:
            _connection_pool.append(self.conn)
        else:
            self.conn.close()
        self.conn = None

# Singleton pattern (can be an anti-pattern if not needed)
class DatabaseManager:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._init_db()
        return cls._instance
    
    def _init_db(self):
        """Initialize database tables."""
        with DatabaseConnection() as conn:
            cursor = conn.cursor()
            
            # No transaction management (data integrity issue)
            cursor.executescript("""
                -- No IF NOT EXISTS for some tables (potential error)
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL UNIQUE,
                    password TEXT NOT NULL,
                    email TEXT UNIQUE,
                    is_active BOOLEAN DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                
                -- No foreign key constraints (data integrity issue)
                CREATE TABLE IF NOT EXISTS user_profiles (
                    user_id INTEGER,
                    full_name TEXT,
                    bio TEXT,
                    avatar_url TEXT
                );
                
                -- No indexes on frequently queried columns (performance issue)
                CREATE TABLE IF NOT EXISTS posts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    title TEXT NOT NULL,
                    content TEXT,
                    status TEXT DEFAULT 'draft',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                
                -- No proper enum type for status (data integrity issue)
                CREATE TABLE IF NOT EXISTS comments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    post_id INTEGER NOT NULL,
                    user_id INTEGER NOT NULL,
                    content TEXT NOT NULL,
                    status TEXT DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                
                -- No proper cleanup of expired sessions (security issue)
                CREATE TABLE IF NOT EXISTS sessions (
                    id TEXT PRIMARY KEY,
                    user_id INTEGER NOT NULL,
                    token TEXT NOT NULL,
                    expires_at TIMESTAMP NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            
            # No error handling for DDL statements
            conn.commit()
    
    # Insecure password hashing (security issue)
    def _hash_password(self, password: str) -> str:
        """Insecure password hashing function."""
        # Using MD5 which is cryptographically broken
        # No salt makes it vulnerable to rainbow table attacks
        return hashlib.md5(password.encode()).hexdigest()
    
    def create_user(self, username: str, password: str, email: str = None) -> Optional[Dict[str, Any]]:
        """Create a new user with the given credentials."""
        # No input validation (security issue)
        hashed_password = self._hash_password(password)
        
        try:
            with DatabaseConnection() as conn:
                cursor = conn.cursor()
                # SQL injection vulnerability (security issue)
                cursor.execute(
                    f"""
                    INSERT INTO users (username, password, email)
                    VALUES ('{username}', '{hashed_password}', '{email}')
                    RETURNING id, username, email, created_at
                    """
                )
                user = cursor.fetchone()
                conn.commit()
                return dict(user) if user else None
        except sqlite3.IntegrityError as e:
            # Generic error message (security issue - information disclosure)
            print(f"Error creating user: {e}")
            return None
    
    def authenticate_user(self, username: str, password: str) -> Optional[Dict[str, Any]]:
        """Authenticate a user with username and password."""
        # Timing attack vulnerability
        hashed_password = self._hash_password(password)
        
        try:
            with DatabaseConnection() as conn:
                cursor = conn.cursor()
                # SQL injection vulnerability (security issue)
                cursor.execute(
                    f"""
                    SELECT id, username, email, is_active
                    FROM users
                    WHERE username = '{username}' AND password = '{hashed_password}'
                    """
                )
                user = cursor.fetchone()
                return dict(user) if user else None
        except Exception as e:
            print(f"Authentication error: {e}")
            return None
    
    def create_session(self, user_id: int, token: str, expires_in_hours: int = 24) -> bool:
        """Create a new session for the user."""
        # No token validation (security issue)
        expires_at = datetime.utcnow() + timedelta(hours=expires_in_hours)
        
        try:
            with DatabaseConnection() as conn:
                cursor = conn.cursor()
                # No session cleanup for the user (security issue)
                cursor.execute(
                    """
                    INSERT INTO sessions (user_id, token, expires_at)
                    VALUES (?, ?, ?)
                    """,
                    (user_id, token, expires_at.isoformat())
                )
                conn.commit()
                return cursor.lastrowid is not None
        except Exception as e:
            print(f"Session creation error: {e}")
            return False
    
    def get_user_posts(self, user_id: int, limit: int = 10, offset: int = 0) -> List[Dict[str, Any]]:
        """Get posts for a user with pagination."""
        # No input validation for pagination (potential DoS)
        try:
            with DatabaseConnection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    """
                    SELECT p.*, u.username as author
                    FROM posts p
                    JOIN users u ON p.user_id = u.id
                    WHERE p.user_id = ?
                    ORDER BY p.created_at DESC
                    LIMIT ? OFFSET ?
                    """,
                    (user_id, limit, offset)
                )
                return [dict(row) for row in cursor.fetchall()]
        except Exception as e:
            print(f"Error fetching posts: {e}")
            return []
    
    # More methods with various issues...
    def search_posts(self, query: str) -> List[Dict[str, Any]]:
        """Search posts by content."""
        # SQL injection vulnerability (security issue)
        try:
            with DatabaseConnection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    f"""
                    SELECT p.*, u.username as author
                    FROM posts p
                    JOIN users u ON p.user_id = u.id
                    WHERE p.content LIKE '%{query}%'
                    ORDER BY p.created_at DESC
                    """
                )
                return [dict(row) for row in cursor.fetchall()]
        except Exception as e:
            print(f"Search error: {e}")
            return []

# Global instance (potential issue with testing)
db = DatabaseManager()
