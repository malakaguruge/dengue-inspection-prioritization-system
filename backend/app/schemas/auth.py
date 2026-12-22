
from pydantic import BaseModel, ConfigDict, EmailStr


class LoginRequest(BaseModel): #the email and password sent during login.
    email: EmailStr
    password: str


class TokenResponse(BaseModel): # the JWT returned after successful login.
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel): #safe user information returned by the API, without exposing the password hash.
    id: int
    name: str
    email: str 
    role: str
    is_active: bool

    model_config = ConfigDict(from_attributes=True)

#defines the structure of authentication requests and responses.