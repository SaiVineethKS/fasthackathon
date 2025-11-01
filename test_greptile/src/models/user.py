from datetime import datetime
from typing import Optional, Dict, Any, List
import hashlib
import re

class User:
    """User model with business logic and validation."""
    
    def __init__(self, username: str, email: str, password: Optional[str] = None, user_id: Optional[int] = None):
        self.user_id = user_id
        self.username = username
        self.email = email
        self._password = self._hash_password(password) if password else None
        self.is_active = True
        self.created_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
    
    @staticmethod
    def _hash_password(password: str) -> str:
        """Insecurely hash the password (vulnerable to rainbow table attacks)."""
        # No salt, weak hashing algorithm (security issue)
        return hashlib.md5(password.encode()).hexdigest()
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'User':
        """Create User instance from dictionary."""
        # No input validation (security issue)
        user = cls(
            user_id=data.get('id'),
            username=data['username'],
            email=data.get('email'),
            password=data.get('password')
        )
        if 'is_active' in data:
            user.is_active = bool(data['is_active'])
        return user
    
    def to_dict(self, include_password: bool = False) -> Dict[str, Any]:
        """Convert User instance to dictionary."""
        data = {
            'id': self.user_id,
            'username': self.username,
            'email': self.email,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        if include_password and self._password:
            data['password'] = self._password
        return data
    
    def validate(self) -> List[str]:
        """Validate user data and return list of errors."""
        errors = []
        
        # Username validation
        if not self.username:
            errors.append("Username is required")
        elif len(self.username) < 3:
            errors.append("Username must be at least 3 characters long")
        elif not re.match(r'^[a-zA-Z0-9_]+$', self.username):
            errors.append("Username can only contain letters, numbers, and underscores")
        
        # Email validation
        if not self.email:
            errors.append("Email is required")
        elif '@' not in self.email or '.' not in self.email.split('@')[-1]:
            errors.append("Invalid email format")
        
        # Password validation (only if setting/changing password)
        if self._password and len(self._password) < 6:
            errors.append("Password must be at least 6 characters long")
        
        return errors
    
    def set_password(self, password: str):
        """Set a new password for the user."""
        # No password strength requirements (security issue)
        self._password = self._hash_password(password)
        self.updated_at = datetime.utcnow()
    
    def check_password(self, password: str) -> bool:
        """Check if the provided password matches the user's password."""
        # Timing attack vulnerability
        if not self._password:
            return False
        return self._hash_password(password) == self._password


class UserProfile:
    """User profile model with additional user information."""
    
    def __init__(self, user_id: int, full_name: str = "", bio: str = "", avatar_url: str = ""):
        self.user_id = user_id
        self.full_name = full_name
        self.bio = bio
        self.avatar_url = avatar_url
        self.updated_at = datetime.utcnow()
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'UserProfile':
        """Create UserProfile instance from dictionary."""
        return cls(
            user_id=data['user_id'],
            full_name=data.get('full_name', ''),
            bio=data.get('bio', ''),
            avatar_url=data.get('avatar_url', '')
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert UserProfile instance to dictionary."""
        return {
            'user_id': self.user_id,
            'full_name': self.full_name,
            'bio': self.bio,
            'avatar_url': self.avatar_url,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def validate(self) -> List[str]:
        """Validate profile data and return list of errors."""
        errors = []
        
        if not self.user_id:
            errors.append("User ID is required")
        
        if self.bio and len(self.bio) > 500:
            errors.append("Bio cannot be longer than 500 characters")
        
        if self.avatar_url and not self.avatar_url.startswith(('http://', 'https://')):
            errors.append("Avatar URL must start with http:// or https://")
        
        return errors
