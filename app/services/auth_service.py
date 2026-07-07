from sqlalchemy.orm import Session
from fastapi import HTTPException,status
from sqlalchemy.exc import SQLAlchemyError
from app.models import User,Employee,UserRole
from app.schemas.auth_schema import RegisterSchema,TokenSchema
from app.schemas.auth_schema import LoginSchema
from app.utils.auth import hash_password,verify_password,create_access_token
import logging
import os

# configure logger
logger=logging.getLogger(__name__)

# register employee service
def register_service(user:RegisterSchema,db:Session):

    # check email already exists
    existing_user=db.query(User).filter(User.email==user.email.strip().lower()).first()

    if existing_user:
        logger.warning(f"registration failed,email already exists : {user.email}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="email already registered")

    try:

        # create user
        new_user=User(
            name=user.name.strip(),
            email=user.email.strip().lower(),
            password=hash_password(user.password),
            role=UserRole.EMPLOYEE,
            is_active=True
        )

        db.add(new_user)

        # save user id
        db.flush()

        # create employee profile
        employee=Employee(
    user_id=new_user.id,
    phone=user.phone,
    department=user.department,
    designation=user.designation,
    is_active=True
)

        db.add(employee)

        db.commit()

        db.refresh(new_user)

        logger.info(f"employee registered successfully : {new_user.email}")

        return{
            "message":"employee registered successfully"
        }

    except SQLAlchemyError as e:

        db.rollback()

        logger.error(f"database error during registration : {str(e)}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="failed to register employee"
        )

    except Exception as e:

        db.rollback()

        logger.error(f"unexpected registration error : {str(e)}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="something went wrong"
        )


# create default admin
def create_default_admin(db:Session):

    # check admin already exists
    admin=db.query(User).filter(User.role==UserRole.ADMIN).first()

    if admin:
        logger.info("default admin already exists")
        return

    try:

        # create admin user
        admin_user=User(
            name=os.getenv("DEFAULT_ADMIN_NAME","Admin"),
            email=os.getenv("DEFAULT_ADMIN_EMAIL","admin@gmail.com"),
            password=hash_password(os.getenv("DEFAULT_ADMIN_PASSWORD","Admin@123")),
            role=UserRole.ADMIN,
            is_active=True
        )

        db.add(admin_user)

        db.flush()

        # create employee profile for admin
        admin_employee=Employee(
            user_id=admin_user.id,
            phone="9999999999",
            department="Administration",
            designation="System Administrator",
            is_active=True
        )

        db.add(admin_employee)

        db.commit()

        logger.info("default admin created successfully")

    except SQLAlchemyError as e:

        db.rollback()

        logger.error(f"failed to create default admin : {str(e)}")

        raise

    except Exception as e:

        db.rollback()

        logger.error(f"unexpected error while creating admin : {str(e)}")

        raise



# login service
def login_service(user:LoginSchema,db:Session):

    try:

        # check user exists
        existing_user=db.query(User).filter(User.email==user.email.strip().lower()).first()

        if not existing_user:
            logger.warning(f"login failed,user not found : {user.email}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="invalid email or password"
            )

        # check user active
        if not existing_user.is_active:
            logger.warning(f"inactive user tried to login : {user.email}")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="user account is inactive"
            )

        # verify password
        if not verify_password(user.password,existing_user.password):
            logger.warning(f"invalid password : {user.email}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="invalid email or password"
            )

        # generate access token
        access_token=create_access_token(
            {
                "user_id":existing_user.id,
                "role":existing_user.role.value
            }
        )

        logger.info(f"user logged in successfully : {existing_user.email}")

        return TokenSchema(
            access_token=access_token,
            token_type="bearer"
        )

    except HTTPException:
        raise

    except SQLAlchemyError as e:

        logger.error(f"database error during login : {str(e)}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="database error"
        )

    except Exception as e:

        logger.error(f"unexpected login error : {str(e)}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="something went wrong"
        )