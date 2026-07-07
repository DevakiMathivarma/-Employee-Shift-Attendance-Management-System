from pydantic import BaseModel,Field,ConfigDict,model_validator
from typing import Optional
from datetime import date,time
import datetime   

from app.models import AttendanceStatus
from app.schemas.employee_schema import EmployeeResponseSchema
from app.schemas.shift_schema import ShiftResponseSchema


# attendance base schema
class AttendanceBaseSchema(BaseModel):
    employee_id:int
    shift_id:int
    date:date
    check_in:time
    check_out:time
    attendance_status:AttendanceStatus


    # validate check in and check out
    @model_validator(mode="after")
    def validate_check_in_check_out(self):
        if self.check_out<=self.check_in:
            raise ValueError("check out time must be greater than check in time")
        return self


# attendance create schema
class AttendanceCreateSchema(AttendanceBaseSchema):
    pass


# attendance update schema
class AttendanceUpdateSchema(BaseModel):
    shift_id:Optional[int]=None
    date:Optional[datetime.date]=None
    check_in:Optional[time]=None
    check_out:Optional[time]=None
    attendance_status:Optional[AttendanceStatus]=None


    # validate check in and check out
    @model_validator(mode="after")
    def validate_check_in_check_out(self):
        if self.check_in is not None and self.check_out is not None:
            if self.check_out<=self.check_in:
                raise ValueError("check out time must be greater than check in time")
        return self


# attendance response schema
class AttendanceResponseSchema(BaseModel):
    id:int
    date:date
    check_in:time
    check_out:time
    attendance_status:AttendanceStatus
    employee:EmployeeResponseSchema
    shift:ShiftResponseSchema

    model_config=ConfigDict(from_attributes=True)