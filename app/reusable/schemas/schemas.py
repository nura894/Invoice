from pydantic import BaseModel, EmailStr, Field
from typing import Optional


    
class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str = Field(..., min_length = 4, max_length=64)
    role: str
    

class UserResponse(BaseModel):
    id: int
    name : str
    
        


    
    
    
    
    
    
    
    
    
# class ForgotPassword(BaseModel):
#     email: EmailStr = Field(...) 
    
#     @field_validator("email")
#     @classmethod
#     def check_length(cls, v):
#         v= v.strip().lower()
#         if len(v) > 52:
#             raise ValueError("Email too long")
#         return v   
    
    

# class ResetPasswordRequest(BaseModel):
#     token: str
#     password: str = Field(..., min_length = 4, max_length=64)   