from datetime import datetime,timedelta,timezone
from jose import jwt,JWTError
from passlib.context import CryptContext
from fastapi import Depends,HTTPException,status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from dotenv import load_dotenv
import os

from app.db import get_db
from app.models import User


# load environment variables
load_dotenv()


# secret key
SECRET_KEY=os.getenv("SECRET_KEY")

# jwt algorithm
ALGORITHM=os.getenv("ALGORITHM")

# token expiry time
ACCESS_TOKEN_EXPIRE_MINUTES=int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES"))


# password hashing
pwd_context=CryptContext(schemes=["bcrypt"],deprecated="auto")


# oauth2 scheme
oauth2_scheme=OAuth2PasswordBearer(tokenUrl="/auth/login")


# hash password
def hash_password(password:str):
    return pwd_context.hash(password)


# verify password
def verify_password(plain_password:str,hashed_password:str):
    return pwd_context.verify(plain_password,hashed_password)


# create access token
def create_access_token(data:dict):
    to_encode=data.copy()
    expire=datetime.now(timezone.utc)+timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp":expire})
    return jwt.encode(to_encode,SECRET_KEY,algorithm=ALGORITHM)


# get current user
def get_current_user(token:str=Depends(oauth2_scheme),db:Session=Depends(get_db)):
    credentials_exception=HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="could not validate credentials",
        headers={"WWW-Authenticate":"Bearer"}
    )

    try:
        payload=jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])
        user_id=payload.get("user_id")

        if user_id is None:
            raise credentials_exception

    except JWTError:
        raise credentials_exception

    user=db.query(User).filter(User.id==user_id).first()

    if not user:
        raise credentials_exception

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="inactive user"
        )

    return user


# admin authorization
def admin_required(current_user:User=Depends(get_current_user)):
    if current_user.role!="Admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="admin access required"
        )
    return current_user


# employee authorization
def employee_required(current_user:User=Depends(get_current_user)):
    if current_user.role!="Employee":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="employee access required"
        )
    return current_user