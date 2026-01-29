from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime


class UserRegister(BaseModel):
    email : EmailStr
    password :str = Field(..., min_length=6, max_length=72)  # Bcrypt max 72 bytes
    full_name : Optional[str] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: str
    email: EmailStr
    full_name: Optional[str] = None
    role : str = "user"
    is_active : bool = True
    create_at : datetime


    class Config:
        from_attributes = True


# test
# user = UserRegister(email= "agb@gmail.com", password="123456")
# print(user.model_dump())