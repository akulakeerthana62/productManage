from pydantic import BaseModel, Field, EmailStr
from typing import Optional
from datetime import datetime
from enum import Enum
 
class UserRole(str, Enum):
    ADMIN = "admin"
    MANAGER = "manager"
    STAFF = "staff"
 
class UserBase(BaseModel):
    email: EmailStr
    full_name: str = Field(..., min_length=2, max_length=100)
    role: UserRole = UserRole.STAFF
 
class UserCreate(UserBase):
    password: str = Field(..., min_length=8)
 
class UserLogin(BaseModel):
    email: EmailStr
    password: str
 
class UserResponse(UserBase):
    id: str
    is_active: bool
    created_at: datetime
 
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
