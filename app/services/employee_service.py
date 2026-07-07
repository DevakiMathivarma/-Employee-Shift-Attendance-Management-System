from sqlalchemy.orm import Session,joinedload
from sqlalchemy.exc import SQLAlchemyError
from fastapi import HTTPException,status
import logging
from app.schemas.employee_schema import EmployeeUpdateSchema

from app.models import User,Employee,UserRole


# configure logger
logger=logging.getLogger(__name__)


# get employee by id service
def get_employee_by_id_service(employee_id:int,db:Session,current_user:User):

    try:

        # fetch employee
        employee=db.query(Employee).options(
            joinedload(Employee.user)
        ).filter(
            Employee.id==employee_id
        ).first()

        # check employee exists
        if not employee:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="employee not found"
            )

        # employee can view only own profile
        if current_user.role==UserRole.EMPLOYEE and current_user.id!=employee.user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="you can only view your own profile"
            )

        return employee

    except HTTPException:
        raise

    except SQLAlchemyError:

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="failed to fetch employee"
        )

    except Exception:

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="something went wrong"
        )
# get all employees service
def get_all_employees_service(db:Session,current_user:User,page:int=1,limit:int=10):

    # admin only
    if current_user.role!=UserRole.ADMIN:
        logger.warning(f"user {current_user.email} attempted to view all employees")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="admin access required"
        )

    # validate pagination
    if page<1:
        page=1

    if limit<1:
        limit=10

    if limit>100:
        limit=100

    skip=(page-1)*limit

    try:

        # total employees
        total_records=db.query(Employee).count()

        # fetch employees
        employees=db.query(Employee).options(
            joinedload(Employee.user)
        ).order_by(
            Employee.id
        ).offset(
            skip
        ).limit(
            limit
        ).all()

        logger.info(f"{len(employees)} employees fetched successfully")

        return{
            "page":page,
            "limit":limit,
            "total_records":total_records,
            "total_pages":(total_records+limit-1)//limit,
            "employees":employees
        }

    except SQLAlchemyError as e:

        logger.error(f"database error while fetching employees : {str(e)}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="failed to fetch employees"
        )

    except Exception as e:

        logger.error(f"unexpected error while fetching employees : {str(e)}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="something went wrong"
        ) 
    



# update employee service
def update_employee_service(employee_id:int,employee:EmployeeUpdateSchema,db:Session,current_user:User):

    try:

        # fetch employee
        existing_employee=db.query(Employee).options(
            joinedload(Employee.user)
        ).filter(
            Employee.id==employee_id
        ).first()

        # check employee exists
        if not existing_employee:
            logger.warning(f"employee not found : {employee_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="employee not found"
            )

        # authorization
        if current_user.role!=UserRole.ADMIN and current_user.id!=existing_employee.user.id:
            logger.warning(f"user {current_user.email} attempted to update another employee")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="you are not authorized to update this employee"
            )

        # get updated fields
        update_data=employee.model_dump(exclude_unset=True)

        # validate email
        if "email" in update_data:

            email=update_data["email"].strip().lower()

            email_exists=db.query(User).filter(
                User.email==email,
                User.id!=existing_employee.user.id
            ).first()

            if email_exists:
                logger.warning(f"email already exists : {email}")
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="email already registered"
                )

            existing_employee.user.email=email

        # validate phone
        if "phone" in update_data:

            phone=update_data["phone"].strip()

            phone_exists=db.query(Employee).filter(
                Employee.phone==phone,
                Employee.id!=existing_employee.id
            ).first()

            if phone_exists:
                logger.warning(f"phone already exists : {phone}")
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="phone number already exists"
                )

            existing_employee.phone=phone

        # update name
        if "name" in update_data:
            existing_employee.user.name=update_data["name"].strip()

        # update department
        if "department" in update_data:
            existing_employee.department=update_data["department"].strip()

        # update designation
        if "designation" in update_data:
            existing_employee.designation=update_data["designation"].strip()

        # update active status
        if current_user.role==UserRole.ADMIN and "is_active" in update_data:
            existing_employee.is_active=update_data["is_active"]
            existing_employee.user.is_active=update_data["is_active"]

        db.commit()

        db.refresh(existing_employee)

        employee_data=db.query(Employee).options(
            joinedload(Employee.user)
        ).filter(
            Employee.id==employee_id
        ).first()

        logger.info(f"employee updated successfully : {employee_data.user.email}")

        return employee_data

    except HTTPException:
        raise

    except SQLAlchemyError as e:

        db.rollback()

        logger.error(f"database error while updating employee : {str(e)}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="failed to update employee"
        )

    except Exception as e:

        db.rollback()

        logger.error(f"unexpected error while updating employee : {str(e)}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="something went wrong"
        )
    
    
# delete employee service
def delete_employee_service(employee_id:int,db:Session,current_user:User):

    # check admin authorization
    if current_user.role!=UserRole.ADMIN:
        logger.warning(f"user {current_user.email} attempted to delete employee")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="admin access required"
        )

    try:

        # fetch employee
        employee=db.query(Employee).options(
            joinedload(Employee.user)
        ).filter(
            Employee.id==employee_id
        ).first()

        # check employee exists
        if not employee:
            logger.warning(f"employee not found : {employee_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="employee not found"
            )

        # check already inactive
        if not employee.is_active:
            logger.warning(f"employee already inactive : {employee.user.email}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="employee already deleted"
            )

        # soft delete employee
        employee.is_active=False

        # deactivate user
        employee.user.is_active=False

        db.commit()

        logger.info(f"employee soft deleted successfully : {employee.user.email}")

        return{
            "message":"employee deleted successfully"
        }

    except HTTPException:
        raise

    except SQLAlchemyError as e:

        db.rollback()

        logger.error(f"database error while deleting employee : {str(e)}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="failed to delete employee"
        )

    except Exception as e:

        db.rollback()

        logger.error(f"unexpected error while deleting employee : {str(e)}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="something went wrong"
        )