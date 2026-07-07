from sqlalchemy.orm import Session,joinedload
from sqlalchemy.exc import SQLAlchemyError
from fastapi import HTTPException,status
import logging

from app.models import Attendance,Employee,Shift,UserRole,User
from app.schemas.attendance_schema import AttendanceCreateSchema
from sqlalchemy import func



# configure logger
logger=logging.getLogger(__name__)


# create attendance service
def create_attendance_service(attendance:AttendanceCreateSchema,db:Session):

    try:

        # check employee exists
        employee=db.query(Employee).options(
            joinedload(Employee.user)
        ).filter(
            Employee.id==attendance.employee_id
        ).first()

        if not employee:
            logger.warning(f"employee not found : {attendance.employee_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="employee not found"
            )

        # check employee active
        if not employee.is_active or not employee.user.is_active:
            logger.warning(f"inactive employee : {attendance.employee_id}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="employee is inactive"
            )

        # check shift exists
        shift=db.query(Shift).filter(
            Shift.id==attendance.shift_id
        ).first()

        if not shift:
            logger.warning(f"shift not found : {attendance.shift_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="shift not found"
            )

        # check duplicate attendance
        existing_attendance=db.query(Attendance).filter(
            Attendance.employee_id==attendance.employee_id,
            Attendance.date==attendance.date
        ).first()

        if existing_attendance:
            logger.warning(f"attendance already exists for employee {attendance.employee_id} on {attendance.date}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="attendance already marked for this employee on this date"
            )

        # validate check in and check out
        if attendance.check_out<=attendance.check_in:
            logger.warning(f"invalid attendance timings for employee {attendance.employee_id}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="check out time must be greater than check in time"
            )
                # create attendance
        new_attendance=Attendance(
            employee_id=attendance.employee_id,
            shift_id=attendance.shift_id,
            date=attendance.date,
            check_in=attendance.check_in,
            check_out=attendance.check_out,
            attendance_status=attendance.attendance_status
        )

        db.add(new_attendance)

        db.commit()

        db.refresh(new_attendance)

        # fetch attendance
        attendance_data=db.query(Attendance).options(
            joinedload(Attendance.employee).joinedload(Employee.user),
            joinedload(Attendance.shift)
        ).filter(
            Attendance.id==new_attendance.id
        ).first()

        logger.info(f"attendance created successfully for employee {employee.user.email}")

        return attendance_data

    except HTTPException:
        raise

    except SQLAlchemyError as e:

        db.rollback()

        logger.error(f"database error while creating attendance : {str(e)}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="failed to create attendance"
        )

    except Exception as e:

        db.rollback()

        logger.error(f"unexpected error while creating attendance : {str(e)}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="something went wrong"
        )


# get all attendance service
def get_all_attendance_service(db:Session,page:int=1,limit:int=10,employee_id:int|None=None,department:str|None=None,date=None):

    try:

        # attendance query
        query=db.query(Attendance).options(
            joinedload(Attendance.employee).joinedload(Employee.user),
            joinedload(Attendance.shift)
        )

        # filter by employee
        if employee_id:
            query=query.filter(
                Attendance.employee_id==employee_id
            )

        # filter by department
        if department:
            query=query.join(Employee).filter(
                Employee.department.ilike(f"%{department}%")
            )

        # filter by date
        if date:
            query=query.filter(
                Attendance.date==date
            )

        # pagination
        total_records=query.count()

        attendance=query.order_by(
            Attendance.date.desc()
        ).offset(
            (page-1)*limit
        ).limit(
            limit
        ).all()

        logger.info("attendance fetched successfully")

        return{
            "page":page,
            "limit":limit,
            "total_records":total_records,
            "total_pages":(total_records+limit-1)//limit,
            "attendance":attendance
        }

    except SQLAlchemyError as e:

        logger.error(f"database error : {str(e)}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="failed to fetch attendance"
        )

    except Exception as e:

        logger.error(f"unexpected error : {str(e)}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="something went wrong"
        )
    
# get employee attendance service
def get_employee_attendance_service(employee_id:int,db:Session,current_user:User,page:int=1,limit:int=10):

    try:

        # fetch employee
        employee=db.query(Employee).filter(
            Employee.id==employee_id
        ).first()

        if not employee:
            logger.warning(f"employee not found : {employee_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="employee not found"
            )

        # employee can view only own attendance
        if current_user.role==UserRole.EMPLOYEE and current_user.id!=employee.user_id:
            logger.warning(f"user {current_user.email} tried to access another employee attendance")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="you can only view your own attendance"
            )

        # attendance query
        query=db.query(Attendance).options(
            joinedload(Attendance.employee).joinedload(Employee.user),
            joinedload(Attendance.shift)
        ).filter(
            Attendance.employee_id==employee_id
        )

        # pagination
        total_records=query.count()

        attendance=query.order_by(
            Attendance.date.desc()
        ).offset(
            (page-1)*limit
        ).limit(
            limit
        ).all()

        logger.info("employee attendance fetched successfully")

        return{
            "page":page,
            "limit":limit,
            "total_records":total_records,
            "total_pages":(total_records+limit-1)//limit,
            "attendance":attendance
        }

    except HTTPException:
        raise

    except SQLAlchemyError as e:

        logger.error(f"database error : {str(e)}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="failed to fetch attendance"
        )

    except Exception as e:

        logger.error(f"unexpected error : {str(e)}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="something went wrong"
        )
from app.schemas.attendance_schema import AttendanceUpdateSchema


# update attendance service
def update_attendance_service(attendance_id:int,attendance:AttendanceUpdateSchema,db:Session):

    try:

        # fetch attendance
        existing_attendance=db.query(Attendance).options(
            joinedload(Attendance.employee).joinedload(Employee.user),
            joinedload(Attendance.shift)
        ).filter(
            Attendance.id==attendance_id
        ).first()

        if not existing_attendance:
            logger.warning(f"attendance not found : {attendance_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="attendance not found"
            )

        # get update data
        update_data=attendance.model_dump(exclude_unset=True)

        # validate shift
        if "shift_id" in update_data:

            shift=db.query(Shift).filter(
                Shift.id==update_data["shift_id"]
            ).first()

            if not shift:
                logger.warning(f"shift not found : {update_data['shift_id']}")
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="shift not found"
                )

            existing_attendance.shift_id=update_data["shift_id"]

        # validate duplicate attendance
        employee_id=existing_attendance.employee_id
        attendance_date=update_data.get("date",existing_attendance.date)

        duplicate_attendance=db.query(Attendance).filter(
            Attendance.employee_id==employee_id,
            Attendance.date==attendance_date,
            Attendance.id!=attendance_id
        ).first()

        if duplicate_attendance:
            logger.warning(f"attendance already exists for employee {employee_id} on {attendance_date}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="attendance already exists for this date"
            )

        # validate timings
        check_in=update_data.get("check_in",existing_attendance.check_in)
        check_out=update_data.get("check_out",existing_attendance.check_out)

        if check_out<=check_in:
            logger.warning(f"invalid attendance timings : {attendance_id}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="check out time must be greater than check in time"
            )

        # update date
        if "date" in update_data:
            existing_attendance.date=update_data["date"]

        # update check in
        if "check_in" in update_data:
            existing_attendance.check_in=update_data["check_in"]

        # update check out
        if "check_out" in update_data:
            existing_attendance.check_out=update_data["check_out"]

        # update attendance status
        if "attendance_status" in update_data:
            existing_attendance.attendance_status=update_data["attendance_status"]

        db.commit()

        db.refresh(existing_attendance)

        attendance_data=db.query(Attendance).options(
            joinedload(Attendance.employee).joinedload(Employee.user),
            joinedload(Attendance.shift)
        ).filter(
            Attendance.id==attendance_id
        ).first()

        logger.info(f"attendance updated successfully : {attendance_id}")

        return attendance_data

    except HTTPException:
        raise

    except SQLAlchemyError as e:

        db.rollback()

        logger.error(f"database error while updating attendance : {str(e)}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="failed to update attendance"
        )

    except Exception as e:

        db.rollback()

        logger.error(f"unexpected error while updating attendance : {str(e)}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="something went wrong"
        )