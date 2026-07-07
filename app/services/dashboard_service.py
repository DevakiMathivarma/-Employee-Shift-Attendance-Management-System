from sqlalchemy.orm import Session,joinedload
from sqlalchemy import func

from app.models import Employee,Shift,Attendance,AttendanceStatus,User


# dashboard summary
def get_dashboard_summary_service(db:Session):

    total_employees=db.query(Employee).count()

    active_employees=db.query(Employee).filter(
        Employee.is_active==True
    ).count()

    total_shifts=db.query(Shift).count()

    total_attendance=db.query(Attendance).count()

    present_count=db.query(Attendance).filter(
        Attendance.attendance_status==AttendanceStatus.PRESENT
    ).count()

    absent_count=db.query(Attendance).filter(
        Attendance.attendance_status==AttendanceStatus.ABSENT
    ).count()

    half_day_count=db.query(Attendance).filter(
        Attendance.attendance_status==AttendanceStatus.HALF_DAY
    ).count()

    wfh_count=db.query(Attendance).filter(
        Attendance.attendance_status==AttendanceStatus.WORK_FROM_HOME
    ).count()

    return{
        "total_employees":total_employees,
        "active_employees":active_employees,
        "total_shifts":total_shifts,
        "total_attendance":total_attendance,
        "present":present_count,
        "absent":absent_count,
        "half_day":half_day_count,
        "work_from_home":wfh_count
    }


# monthly attendance report
def get_monthly_attendance_report_service(month:int,year:int,db:Session):

    attendance=db.query(
        Employee.id,
        User.name,
        func.count(Attendance.id).label("total_days"),
        func.sum(Attendance.attendance_status==AttendanceStatus.PRESENT).label("present"),
        func.sum(Attendance.attendance_status==AttendanceStatus.ABSENT).label("absent"),
        func.sum(Attendance.attendance_status==AttendanceStatus.HALF_DAY).label("half_day"),
        func.sum(Attendance.attendance_status==AttendanceStatus.WORK_FROM_HOME).label("work_from_home")
    ).join(
        Attendance,Employee.id==Attendance.employee_id
    ).join(
        User,Employee.user_id==User.id
    ).filter(
        func.extract("month",Attendance.date)==month,
        func.extract("year",Attendance.date)==year
    ).group_by(
        Employee.id,
        User.name
    ).all()

    return attendance


# department wise report
def get_department_report_service(db:Session):

    report=db.query(
        Employee.department,
        func.count(Employee.id).label("total_employees")
    ).group_by(
        Employee.department
    ).all()

    return report


# employee wise report
def get_employee_report_service(db:Session):

    report=db.query(
        Employee.id,
        User.name,
        Employee.department,
        Employee.designation,
        func.count(Attendance.id).label("attendance_count")
    ).join(
        User,Employee.user_id==User.id
    ).outerjoin(
        Attendance,Employee.id==Attendance.employee_id
    ).group_by(
        Employee.id,
        User.name,
        Employee.department,
        Employee.designation
    ).all()

    return report


# status wise counts
def get_attendance_status_report_service(db:Session):

    report=db.query(
        Attendance.attendance_status,
        func.count(Attendance.id).label("count")
    ).group_by(
        Attendance.attendance_status
    ).all()

    return report


# search attendance
def search_attendance_service(db:Session,employee_id:int=None,department:str=None,date=None):

    query=db.query(Attendance).options(
        joinedload(Attendance.employee).joinedload(Employee.user),
        joinedload(Attendance.shift)
    )

    if employee_id:
        query=query.filter(
            Attendance.employee_id==employee_id
        )

    if department:
        query=query.join(Employee).filter(
            Employee.department.ilike(f"%{department}%")
        )

    if date:
        query=query.filter(
            Attendance.date==date
        )

    return query.all()