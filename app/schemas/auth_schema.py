from pydantic import BaseModel,EmailStr,Field,ConfigDict,field_validator
from typing import Optional
import re

from app.models import UserRole


# auth base schema
class AuthBaseSchema(BaseModel):
    name:str=Field(...,min_length=3,max_length=100)
    email:EmailStr
    password:str=Field(...,min_length=6,max_length=100)


    # validate name
    @field_validator("name")
    @classmethod
    def validate_name(cls,value:str):
        value=value.strip()
        if not value:
            raise ValueError("name cannot be empty")
        return value


# user registration schema
class RegisterSchema(AuthBaseSchema):
    phone:str
    department:str=Field(...,min_length=2,max_length=100)
    designation:str=Field(...,min_length=2,max_length=100)


    # validate phone number
    @field_validator("phone")
    @classmethod
    def validate_phone(cls,value:str):
        value=value.strip()
        if not re.fullmatch(r"^[6-9]\d{9}$",value):
            raise ValueError("phone number must contain exactly 10 digits")
        return value


    # validate department
    @field_validator("department")
    @classmethod
    def validate_department(cls,value:str):
        value=value.strip()
        if not value:
            raise ValueError("department cannot be empty")
        return value


    # validate designation
    @field_validator("designation")
    @classmethod
    def validate_designation(cls,value:str):
        value=value.strip()
        if not value:
            raise ValueError("designation cannot be empty")
        return value


# user login schema
class LoginSchema(BaseModel):
    email:EmailStr
    password:str=Field(...,min_length=6,max_length=100)


# change password schema
class ChangePasswordSchema(BaseModel):
    current_password:str=Field(...,min_length=6,max_length=100)
    new_password:str=Field(...,min_length=6,max_length=100)


# token response schema
class TokenSchema(BaseModel):
    access_token:str
    token_type:str


# token payload schema
class TokenDataSchema(BaseModel):
    user_id:int
    role:UserRole


# user response schema
class UserResponseSchema(BaseModel):
    id:int
    name:str
    email:EmailStr
    role:UserRole
    is_active:bool

    model_config=ConfigDict(from_attributes=True)