from datetime import date
from fastapi import APIRouter,Depends,Query,status
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import User
from app.services.dashboard_service import get_dashboard_summary_service,get_monthly_attendance_report_service,get_department_report_service,get_employee_report_service,get_attendance_status_report_service,search_attendance_service
from app.utils.auth import admin_required


# dashboard router
router=APIRouter(prefix="/dashboard",tags=["Dashboard"])


# dashboard summary
@router.get("/summary",status_code=status.HTTP_200_OK)
def get_dashboard_summary(db:Session=Depends(get_db),current_user:User=Depends(admin_required)):
    return get_dashboard_summary_service(db)


# monthly attendance report
@router.get("/monthly-report",status_code=status.HTTP_200_OK)
def get_monthly_report(month:int=Query(...,ge=1,le=12),year:int=Query(...,ge=2000),db:Session=Depends(get_db),current_user:User=Depends(admin_required)):
    return get_monthly_attendance_report_service(month,year,db)


# department wise report
@router.get("/department-report",status_code=status.HTTP_200_OK)
def get_department_report(db:Session=Depends(get_db),current_user:User=Depends(admin_required)):
    return get_department_report_service(db)


# employee wise report
@router.get("/employee-report",status_code=status.HTTP_200_OK)
def get_employee_report(db:Session=Depends(get_db),current_user:User=Depends(admin_required)):
    return get_employee_report_service(db)


# attendance status report
@router.get("/status-report",status_code=status.HTTP_200_OK)
def get_status_report(db:Session=Depends(get_db),current_user:User=Depends(admin_required)):
    return get_attendance_status_report_service(db)


# search attendance
@router.get("/search",status_code=status.HTTP_200_OK)
def search_attendance(employee_id:int|None=Query(None),department:str|None=Query(None),date:date|None=Query(None),db:Session=Depends(get_db),current_user:User=Depends(admin_required)):
    return search_attendance_service(db,employee_id,department,date)