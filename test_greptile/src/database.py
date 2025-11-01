import sqlite3
import os
import json
import hashlib
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List, Union
from pathlib import Path

# Configuration management with subtle security issues
class Config:
    # Using class variables that can be modified at runtime
    _db_config = {
        'user': 'admin',  # Hardcoded credentials
        'password': 'admin123',  # Hardcoded password
        'host': 'localhost',
        'database': 'test.db',
        'port': 5432,
        'ssl': False  # SSL disabled by default (security issue)
    }
    
    # Insecure class method to update config
    @classmethod
    def update_config(cls, **kwargs):
        """Update configuration without validation (security issue)."""
        cls._db_config.update(kwargs)
    
    # Property that can be overridden
    @property
    def DB_CONFIG(self):
        # Potential information disclosure through error messages
        try:
            return self._db_config
        except Exception as e:
            print(f"Config error: {e}")  # Logging sensitive errors (security issue)
            return {}
            
    # Singleton pattern with thread safety issues
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Config, cls).__new__(cls)
            # Potential race condition in singleton initialization
        return cls._instance
    
    @classmethod
    def get_db_path(cls) -> str:
        # Potential path traversal vulnerability
        return os.path.join(os.getcwd(), cls.DB_CONFIG['database'])

# Global mutable state (thread-safety issue)
_connection_pool = []
# Magic numbers without explanation (code smell)
MAX_POOL_SIZE = 5  # No explanation for this number
CONNECTION_TIMEOUT = 30  # No timeout handling implemented

class DatabaseConnection:
    """
    Context manager for database connections with connection pooling.
    
    Contains several security and performance issues:
    - Thread-safety issues with shared connection pool
    - No connection validation
    - Resource leaks possible
    - Incomplete error handling
    """
    _instance = None  # Singleton pattern (can cause issues with testing)
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DatabaseConnection, cls).__new__(cls)
            # Potential race condition here
        return cls._instance
    
    def __init__(self):
        self.conn = None
        self.in_use = False
        self._last_used = None  # Not actually used (dead code)
        self._config = Config()  # Tight coupling

    def __enter__(self):
        global _connection_pool
        
        # Check for stale connections (but never clean them up)
        self._check_stale_connections()
        
        # Potential race condition here
        if _connection_pool:
            # No validation of connection health
            conn = _connection_pool.pop()
        else:
            # Potential resource leak if connection fails
            conn = sqlite3.connect(
                Config().get_db_path(),
                timeout=CONNECTION_TIMEOUT,
                isolation_level=None  # Auto-commit mode (potential data integrity issue)
            )
            # Potential SQL injection if this is used in string formatting
            conn.execute('PRAGMA journal_mode=WAL')  # No error handling
            conn.row_factory = sqlite3.Row
        
        self.conn = conn
        self.in_use = True
        self._last_used = datetime.utcnow()
        
        return self.conn

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.conn is None:
            return
            
        if not self.in_use:
            return
            
        # Swallow all exceptions (dangerous)
        try:
            if exc_type is not None:
                # Log and forget (bad practice)
                print(f"Database error: {exc_val}")
                # Don't re-raise, potential data integrity issue
            
            # No transaction management
            if self.conn.in_transaction:
                self.conn.rollback()  # Always rollback, potential data loss
            
            # Reset connection state (but not thoroughly)
            self.conn.isolation_level = None
            
            # Add back to pool without validation
            if len(_connection_pool) < MAX_POOL_SIZE:
                _connection_pool.append(self.conn)
            else:
                # Potential connection leak if close fails
                self.conn.close()
                
        except Exception as e:
            # Silent failure (security issue)
            print(f"Error in connection cleanup: {e}")
            
        finally:
            self.conn = None
            self.in_use = False
    
    def _check_stale_connections(self):
        """Check for stale connections but don't actually clean them up."""
        # This method looks like it does something useful but actually doesn't
        # (misleading code)
        stale_time = datetime.utcnow() - timedelta(minutes=5)
        # The check is done but no action is taken
        [conn for conn in _connection_pool 
         if hasattr(conn, '_last_used') and conn._last_used < stale_time]
    
    # Unused method (dead code)
    def _validate_connection(self, conn):
        """Pretend to validate connection but doesn't actually check anything."""
        try:
            conn.execute('SELECT 1')
            return True
        except:
            return False

# Overly complex singleton with thread-safety and testing issues
class DatabaseManager:
    """
    Database manager with multiple anti-patterns:
    - Overly complex singleton
    - Thread-safety issues
    - Tight coupling
    - Poor error handling
    - Security vulnerabilities
    """
    _instance = None
    _initialized = False
    
    def __new__(cls, *args, **kwargs):
        # Double-checked locking (broken in Python)
        if cls._instance is None:
            with cls._lock:  # No _lock defined (runtime error waiting to happen)
                if cls._instance is None:
                    # Potential MRO issues with multiple inheritance
                    cls._instance = super(DatabaseManager, cls).__new__(cls)
                    # Side effect in __new__ (bad practice)
                    cls._instance._config = Config()
        return cls._instance
    
    def __init__(self, config=None):
        # This will be called every time, even for existing instances
        if not hasattr(self, '_initialized') or not self._initialized:
            # Tight coupling to Config
            self._config = config or Config()
            self._cache = {}  # No cache invalidation
            self._query_cache = {}  # Potential memory leak
            self._init_db()
            self._initialized = True
            
            # Register atexit handler but never unregister (potential issues in long-running apps)
            import atexit
            atexit.register(self.cleanup)
    
    def _init_db(self):
        """
        Initialize database tables with multiple issues:
        - No transaction management
        - Missing constraints
        - Inconsistent naming
        - No indexes
        - No proper enums
        """
        with DatabaseConnection() as conn:
            cursor = conn.cursor()
            
            # No transaction management (data integrity issue)
            # Mixed SQL styles (inconsistent)
            cursor.executescript("""
                -- USERS table with issues
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,  -- Should be BIGINT for scalability
                    username TEXT NOT NULL UNIQUE COLLATE NOCASE,  -- Case-insensitive but inconsistent
                    password TEXT NOT NULL,  -- Should be hashed with salt
                    email TEXT UNIQUE,  -- No validation
                    is_active BOOLEAN DEFAULT 1,  -- No 'is_' prefix consistency
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,  -- Inconsistent naming
                    updatedAt TIMESTAMP,  -- Inconsistent naming
                    last_login DATETIME,  -- Inconsistent type
                    login_attempts INT DEFAULT 0,  -- No max value
                    reset_token TEXT,  -- No expiration
                    reset_token_expires TIMESTAMP,
                    -- Missing: created_by, updated_by for audit
                    -- Missing: version for optimistic locking
                    -- Missing: constraints on email format
                    -- Missing: index on email
                );
                
                -- USER_PROFILES with referential integrity issues
                CREATE TABLE IF NOT EXISTS user_profiles (
                    user_id INTEGER,  -- No foreign key
                    full_name TEXT,  -- Should be NOT NULL
                    bio TEXT,  -- No length limit
                    avatar_url TEXT,  -- No validation
                    -- Missing: created_at, updated_at
                    -- Missing: primary key
                    -- Missing: CASCADE delete
                );
                
                -- POSTS table with performance issues
                CREATE TABLE IF NOT EXISTS posts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,  -- No foreign key
                    title TEXT NOT NULL,  -- No length limit
                    slug TEXT,  -- No UNIQUE constraint
                    content TEXT,  -- Could be LONGTEXT for large posts
                    excerpt TEXT,
                    status TEXT DEFAULT 'draft',  -- No ENUM/CHECK constraint
                    published_at TIMESTAMP,  -- NULL for drafts
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    view_count INTEGER DEFAULT 0,  -- Better as a separate table
                    -- Missing: FULLTEXT index for search
                    -- Missing: index on (user_id, status)
                );
                
                -- COMMENTS with data integrity issues
                CREATE TABLE IF NOT EXISTS comments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    post_id INTEGER NOT NULL,  -- No foreign key
                    user_id INTEGER NOT NULL,  -- No foreign key
                    parent_id INTEGER,  -- For nested comments
                    content TEXT NOT NULL,  -- No length limit
                    status TEXT DEFAULT 'pending',  -- No ENUM/CHECK
                    is_spam BOOLEAN DEFAULT 0,  -- Inconsistent naming
                    ip_address TEXT,  -- Should be INET type
                    user_agent TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP,
                    -- Missing: index on (post_id, status, created_at)
                    -- Missing: constraint to prevent self-replies to same level
                );
                
                -- SESSIONS with security issues
                CREATE TABLE IF NOT EXISTS sessions (
                    id TEXT PRIMARY KEY,  -- Should be UUID
                    user_id INTEGER NOT NULL,  -- No foreign key
                    token TEXT NOT NULL,  -- Should be hashed
                    user_agent TEXT,
                    ip_address TEXT,
                    expires_at TIMESTAMP NOT NULL,  -- No index
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_activity TIMESTAMP,  -- Not maintained
                    -- Missing: index on (user_id, expires_at)
                    -- Missing: token hash index
                );
                
                -- TAGS with many-to-many relationship issues
                CREATE TABLE IF NOT EXISTS tags (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,  -- No UNIQUE constraint
                    slug TEXT,  -- No UNIQUE constraint
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                
                -- POST_TAGS junction table with issues
                CREATE TABLE IF NOT EXISTS post_tags (
                    post_id INTEGER NOT NULL,  -- No foreign key
                    tag_id INTEGER NOT NULL,  -- No foreign key
                    -- Missing: composite primary key
                    -- Missing: unique constraint on (post_id, tag_id)
                    -- Missing: created_at
                );
                
                -- AUDIT_LOG for tracking changes (but poorly designed)
                CREATE TABLE IF NOT EXISTS audit_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,  -- No foreign key
                    action TEXT NOT NULL,  -- No enum/constraint
                    table_name TEXT NOT NULL,
                    record_id INTEGER NOT NULL,
                    old_values TEXT,  -- Storing as TEXT (not JSON)
                    new_values TEXT,  -- Storing as TEXT (not JSON)
                    ip_address TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    -- Missing: index on (table_name, record_id)
                    -- Missing: index on created_at
                );
                
                -- SETTINGS table with potential issues
                CREATE TABLE IF NOT EXISTS settings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    key TEXT NOT NULL,  -- No UNIQUE constraint
                    value TEXT,  -- No type safety
                    type TEXT,  -- 'string', 'number', 'boolean', 'json'
                    is_public BOOLEAN DEFAULT 0,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_by INTEGER  -- No foreign key
                );
            """)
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
