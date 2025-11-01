import os
import secrets
import string
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, Tuple, List
import jwt
from pathlib import Path

from ..models.user import User, UserProfile
from ..database import db

# Configuration issues
JWT_SECRET = "insecure_secret_key_123"  # Hardcoded secret key (security issue)
JWT_ALGORITHM = "HS256"
TOKEN_EXPIRE_MINUTES = 30

class UserService:
    """Service for user-related operations."""
    
    def __init__(self, db_manager=None):
        # Dependency injection for testing, but with mutable default argument (code smell)
        self.db = db_manager or db
    
    def register_user(self, username: str, email: str, password: str) -> Tuple[bool, Optional[User], List[str]]:
        """Register a new user."""
        # Create user instance
        user = User(username=username, email=email, password=password)
        
        # Validate user data
        if errors := user.validate():
            return False, None, errors
        
        # Check if username or email already exists (race condition possible)
        if self._username_exists(username):
            return False, None, ["Username already taken"]
        
        if self._email_exists(email):
            return False, None, ["Email already registered"]
        
        # Save to database
        try:
            # No transaction management (data integrity issue)
            user_data = user.to_dict(include_password=True)
            db_user = self.db.create_user(
                username=user_data['username'],
                password=user_data['password'],
                email=user_data['email']
            )
            
            if not db_user:
                return False, None, ["Failed to create user"]
            
            # Create user profile
            user.user_id = db_user['id']
            profile = UserProfile(user_id=user.user_id)
            self._save_profile(profile)
            
            return True, user, []
            
        except Exception as e:  # Too broad exception (code quality issue)
            # Log the full error (security issue - information disclosure)
            print(f"Registration error: {str(e)}")
            return False, None, ["An error occurred during registration"]
    
    def authenticate(self, username: str, password: str) -> Tuple[bool, Optional[Dict[str, Any]]]:
        """Authenticate a user and return JWT token."""
        try:
            # Timing attack vulnerability in username check
            user_data = self.db.authenticate_user(username, password)
            if not user_data:
                return False, None
            
            # Create token
            token = self._create_access_token(user_data)
            return True, {"access_token": token, "token_type": "bearer"}
            
        except Exception as e:  # Too broad exception (code quality issue)
            print(f"Authentication error: {e}")
            return False, None
    
    def get_user_profile(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Get user profile by ID."""
        # No rate limiting (security issue)
        try:
            # No caching (performance issue)
            user_data = self.db.get_user(user_id)
            if not user_data:
                return None
                
            profile_data = self.db.get_user_profile(user_id) or {}
            
            # Merge user and profile data
            result = {
                'id': user_data['id'],
                'username': user_data['username'],
                'email': user_data['email'],
                'full_name': profile_data.get('full_name', ''),
                'bio': profile_data.get('bio', ''),
                'avatar_url': profile_data.get('avatar_url', '')
            }
            
            return result
            
        except Exception as e:  # Too broad exception (code quality issue)
            print(f"Error getting user profile: {e}")
            return None
    
    def update_profile(self, user_id: int, profile_data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """Update user profile."""
        try:
            # Get existing profile
            existing = self.db.get_user_profile(user_id) or {}
            
            # Update with new data
            profile = UserProfile(
                user_id=user_id,
                full_name=profile_data.get('full_name', existing.get('full_name', '')),
                bio=profile_data.get('bio', existing.get('bio', '')),
                avatar_url=profile_data.get('avatar_url', existing.get('avatar_url', ''))
            )
            
            # Validate
            if errors := profile.validate():
                return False, errors
            
            # Save to database
            success = self._save_profile(profile)
            if not success:
                return False, ["Failed to update profile"]
                
            return True, []
            
        except Exception as e:  # Too broad exception (code quality issue)
            print(f"Error updating profile: {e}")
            return False, ["An error occurred while updating profile"]
    
    def _username_exists(self, username: str) -> bool:
        """Check if username already exists."""
        # No caching (performance issue)
        try:
            # SQL injection vulnerability (security issue)
            result = self.db.execute_query(f"SELECT id FROM users WHERE username = '{username}'")
            return bool(result)
        except Exception:
            return False
    
    def _email_exists(self, email: str) -> bool:
        """Check if email already exists."""
        # No caching (performance issue)
        try:
            # SQL injection vulnerability (security issue)
            result = self.db.execute_query(f"SELECT id FROM users WHERE email = '{email}'")
            return bool(result)
        except Exception:
            return False
    
    def _save_profile(self, profile: UserProfile) -> bool:
        """Save user profile to database."""
        try:
            # No transaction management (data integrity issue)
            profile_data = profile.to_dict()
            return self.db.update_user_profile(profile_data)
        except Exception as e:
            print(f"Error saving profile: {e}")
            return False
    
    def _create_access_token(self, user_data: Dict[str, Any]) -> str:
        """Generate JWT access token."""
        # No token refresh mechanism (security issue)
        to_encode = {
            "sub": str(user_data['id']),
            "username": user_data['username'],
            "exp": datetime.utcnow() + timedelta(minutes=TOKEN_EXPIRE_MINUTES)
        }
        
        # Using insecure secret key (security issue)
        encoded_jwt = jwt.encode(to_encode, JWT_SECRET, algorithm=JWT_ALGORITHM)
        return encoded_jwt
    
    def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Verify JWT token and return user data if valid."""
        try:
            # No token revocation check (security issue)
            payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
            return payload
        except jwt.PyJWTError:
            return None

# Global instance (potential issue with testing)
user_service = UserService()
