from fastapi import APIRouter,Depends,Query,status
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas.shift_schema import ShiftCreateSchema,ShiftUpdateSchema,ShiftResponseSchema
from app.services.shift_service import create_shift_service,get_all_shifts_service,update_shift_service
from app.utils.auth import admin_required
from app.models import User


# shift router
router=APIRouter(prefix="/shifts",tags=["Shifts"])


# create shift
@router.post("",response_model=ShiftResponseSchema,status_code=status.HTTP_201_CREATED)
def create_shift(shift:ShiftCreateSchema,db:Session=Depends(get_db),current_user:User=Depends(admin_required)):
    return create_shift_service(shift,db)


# get all shifts
@router.get("",status_code=status.HTTP_200_OK)
def get_all_shifts(page:int=Query(1,ge=1),limit:int=Query(10,ge=1,le=100),db:Session=Depends(get_db),current_user:User=Depends(admin_required)):
    return get_all_shifts_service(db,page,limit)


# update shift
@router.put("/{shift_id}",response_model=ShiftResponseSchema,status_code=status.HTTP_200_OK)
def update_shift(shift_id:int,shift:ShiftUpdateSchema,db:Session=Depends(get_db),current_user:User=Depends(admin_required)):
    return update_shift_service(shift_id,shift,db)