from pydantic import BaseModel,Field,ConfigDict,field_validator
from typing import Optional
from datetime import time

from app.models import ShiftType


# shift base schema
class ShiftBaseSchema(BaseModel):
    shift_name:str=Field(...,min_length=2,max_length=100)
    start_time:time
    end_time:time
    shift_type:ShiftType


    # validate shift name
    @field_validator("shift_name")
    @classmethod
    def validate_shift_name(cls,value:str):
        value=value.strip()
        if not value:
            raise ValueError("shift name cannot be empty")
        return value


# shift create schema
class ShiftCreateSchema(ShiftBaseSchema):
    pass


# shift update schema
class ShiftUpdateSchema(BaseModel):
    shift_name:Optional[str]=Field(None,min_length=2,max_length=100)
    start_time:Optional[time]=None
    end_time:Optional[time]=None
    shift_type:Optional[ShiftType]=None


    # validate shift name
    @field_validator("shift_name")
    @classmethod
    def validate_shift_name(cls,value):
        if value is None:
            return value
        value=value.strip()
        if not value:
            raise ValueError("shift name cannot be empty")
        return value


# shift response schema
class ShiftResponseSchema(ShiftBaseSchema):
    id:int

    model_config=ConfigDict(from_attributes=True)