from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.authentication.dependencies import get_current_user
from app.core.security import create_access_token, verify_password
from app.db.session import get_db
from app.models import User
from app.schemas.auth import TokenResponse, UserResponse

from app.core.permissions import require_roles


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
) #This creates an API router.


@router.post("/login", response_model=TokenResponse) #loggin API
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    # Find the user using their email address.
    user = db.scalar(
        select(User).where(User.email == form_data.username)
    )

    # Reject incorrect credentials.
    if user is None or not verify_password(
        form_data.password,
        user.password_hash,
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Reject inactive accounts.
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This account is inactive",
        )

    # Generate a JWT access token.
    access_token = create_access_token(
        user_id=user.id,
        role=user.role,
    )

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
    )


@router.get("/me", response_model=UserResponse) #current user API
def get_me(
    current_user: User = Depends(get_current_user),
):
    # Return information about the authenticated user.
    return current_user

@router.get("/admin-test")
def admin_test(
    current_user: User = Depends(require_roles("admin")),
):
    return {
        "message": "Admin access granted",
        "user": current_user.email,
        "role": current_user.role,
    }


#This code is a FastAPI Authentication Router. 
# Its main purpose is to manage user authentication, verify login credentials, 
# generate JWT access tokens, identify logged-in users, and control access based on user roles.