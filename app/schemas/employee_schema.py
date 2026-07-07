from pydantic import BaseModel,EmailStr,Field,ConfigDict,field_validator
from typing import Optional
import re

from app.models import UserRole


# employee base schema
class EmployeeBaseSchema(BaseModel):
    name:str=Field(...,min_length=3,max_length=100)
    email:EmailStr
    phone:str
    department:str=Field(...,min_length=2,max_length=100)
    designation:str=Field(...,min_length=2,max_length=100)


    # validate name
    @field_validator("name")
    @classmethod
    def validate_name(cls,value:str):
        value=value.strip()
        if not value:
            raise ValueError("name cannot be empty")
        return value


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


# employee create schema
class EmployeeCreateSchema(EmployeeBaseSchema):
    password:str=Field(...,min_length=6,max_length=100)


# employee update schema
class EmployeeUpdateSchema(BaseModel):
    name:Optional[str]=Field(None,min_length=3,max_length=100)
    email:Optional[EmailStr]=None
    phone:Optional[str]=None
    department:Optional[str]=Field(None,min_length=2,max_length=100)
    designation:Optional[str]=Field(None,min_length=2,max_length=100)
    is_active:Optional[bool]=None


    # validate name
    @field_validator("name")
    @classmethod
    def validate_name(cls,value):
        if value is None:
            return value
        value=value.strip()
        if not value:
            raise ValueError("name cannot be empty")
        return value


    # validate phone
    @field_validator("phone")
    @classmethod
    def validate_phone(cls,value):
        if value is None:
            return value
        value=value.strip()
        if not re.fullmatch(r"^[6-9]\d{9}$",value):
            raise ValueError("phone number must contain exactly 10 digits")
        return value


    # validate department
    @field_validator("department")
    @classmethod
    def validate_department(cls,value):
        if value is None:
            return value
        value=value.strip()
        if not value:
            raise ValueError("department cannot be empty")
        return value


    # validate designation
    @field_validator("designation")
    @classmethod
    def validate_designation(cls,value):
        if value is None:
            return value
        value=value.strip()
        if not value:
            raise ValueError("designation cannot be empty")
        return value



class EmployeeUserSchema(BaseModel):
    id:int
    name:str
    email:EmailStr
    role:UserRole
    is_active:bool

    model_config=ConfigDict(from_attributes=True)


class EmployeeResponseSchema(BaseModel):
    id:int
    phone:str
    department:str
    designation:str
    is_active:bool
    user:EmployeeUserSchema

    model_config=ConfigDict(from_attributes=True)