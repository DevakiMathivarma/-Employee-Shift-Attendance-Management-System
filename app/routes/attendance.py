from datetime import date
from fastapi import APIRouter,Depends,Query,status
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import User
from app.schemas.attendance_schema import AttendanceCreateSchema,AttendanceUpdateSchema,AttendanceResponseSchema
from app.services.attendance_service import create_attendance_service,get_all_attendance_service,get_employee_attendance_service,update_attendance_service
from app.utils.auth import admin_required,get_current_user


# attendance router
router=APIRouter(prefix="/attendance",tags=["Attendance"])


# create attendance
@router.post("",response_model=AttendanceResponseSchema,status_code=status.HTTP_201_CREATED)
def create_attendance(attendance:AttendanceCreateSchema,db:Session=Depends(get_db),current_user:User=Depends(admin_required)):
    return create_attendance_service(attendance,db)


# get all attendance
@router.get("",status_code=status.HTTP_200_OK)
def get_all_attendance(employee_id:int|None=Query(None),department:str|None=Query(None),date:date|None=Query(None),page:int=Query(1,ge=1),limit:int=Query(10,ge=1,le=100),db:Session=Depends(get_db),current_user:User=Depends(admin_required)):
    return get_all_attendance_service(db,page,limit,employee_id,department,date)


# get employee attendance
@router.get("/{employee_id}",status_code=status.HTTP_200_OK)
def get_employee_attendance(employee_id:int,page:int=Query(1,ge=1),limit:int=Query(10,ge=1,le=100),db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    return get_employee_attendance_service(employee_id,db,current_user,page,limit)


# update attendance
@router.put("/{attendance_id}",response_model=AttendanceResponseSchema,status_code=status.HTTP_200_OK)
def update_attendance(attendance_id:int,attendance:AttendanceUpdateSchema,db:Session=Depends(get_db),current_user:User=Depends(admin_required)):
    return update_attendance_service(attendance_id,attendance,db)