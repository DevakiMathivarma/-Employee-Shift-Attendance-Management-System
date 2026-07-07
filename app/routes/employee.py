from fastapi import APIRouter,Depends,Query,status
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import User
from app.schemas.employee_schema import EmployeeResponseSchema,EmployeeUpdateSchema
from app.services.employee_service import get_all_employees_service,get_employee_by_id_service,update_employee_service,delete_employee_service
from app.utils.auth import get_current_user


# employee router
router=APIRouter(prefix="/employees",tags=["Employees"])


# get all employees
@router.get("/",status_code=status.HTTP_200_OK)
def get_all_employees(page:int=Query(1,ge=1),limit:int=Query(10,ge=1,le=100),db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    return get_all_employees_service(db,current_user,page,limit)


# get employee by id
@router.get("/{employee_id}",response_model=EmployeeResponseSchema,status_code=status.HTTP_200_OK)
def get_employee_by_id(employee_id:int,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    return get_employee_by_id_service(employee_id,db,current_user)


# update employee
@router.put("/{employee_id}",response_model=EmployeeResponseSchema,status_code=status.HTTP_200_OK)
def update_employee(employee_id:int,employee:EmployeeUpdateSchema,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    return update_employee_service(employee_id,employee,db,current_user)


# delete employee
@router.delete("/{employee_id}",status_code=status.HTTP_200_OK)
def delete_employee(employee_id:int,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    return delete_employee_service(employee_id,db,current_user)