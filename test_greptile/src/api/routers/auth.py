from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from typing import Dict, Any, Optional

from ...services.user_service import user_service
from ...models.user import User

router = APIRouter(prefix="/auth", tags=["authentication"])

@router.post("/register", response_model=Dict[str, Any])
async def register(username: str, email: str, password: str):
    """
    Register a new user.
    
    This endpoint has several security issues:
    - No rate limiting (vulnerable to brute force)
    - No input sanitization
    - Returns too much information in error messages
    """
    success, user, errors = user_service.register_user(username, email, password)
    
    if not success:
        # Information disclosure in error messages (security issue)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"errors": errors or ["Registration failed"]}
        )
    
    # Return sensitive user data (security issue)
    return {
        "message": "User registered successfully",
        "user": {
            "id": user.user_id,
            "username": user.username,
            "email": user.email
        }
    }

@router.post("/token", response_model=Dict[str, str])
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    """
    OAuth2 compatible token login, get an access token for future requests.
    
    Security issues:
    - No rate limiting
    - No account lockout after failed attempts
    - No MFA support
    """
    success, token_data = user_service.authenticate(form_data.username, form_data.password)
    
    if not success:
        # Timing attack vulnerability in error message
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return token_data

# This is just a placeholder - in a real app, this would be properly secured
@router.get("/me", response_model=Dict[str, Any])
async def read_users_me(token: str):
    """
    Get current user information.
    
    Security issues:
    - Token passed as query parameter (should be in Authorization header)
    - No proper authentication dependency
    """
    user_data = user_service.verify_token(token)
    if not user_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return {"username": user_data["username"], "user_id": user_data["sub"]}
