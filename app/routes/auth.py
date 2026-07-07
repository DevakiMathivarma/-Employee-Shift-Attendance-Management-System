from fastapi import APIRouter,Depends,status
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas.auth_schema import RegisterSchema,LoginSchema,TokenSchema
from app.services.auth_service import register_service,login_service


# auth router
router=APIRouter(prefix="/auth",tags=["Authentication"])


# employee registration
@router.post("/register",status_code=status.HTTP_201_CREATED)
def register(user:RegisterSchema,db:Session=Depends(get_db)):
    return register_service(user,db)


# user login
@router.post("/login",response_model=TokenSchema,status_code=status.HTTP_200_OK)
def login(user:LoginSchema,db:Session=Depends(get_db)):
    return login_service(user,db)