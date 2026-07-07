from sqlalchemy import Column,Integer,String,Boolean,Date,Time,DateTime,Enum,ForeignKey,UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.db import Base


# user role enum
class UserRole(str,enum.Enum):
    ADMIN="Admin"
    EMPLOYEE="Employee"


# shift type enum
class ShiftType(str,enum.Enum):
    REGULAR="Regular"
    NIGHT="Night"
    ROTATIONAL="Rotational"
    WEEKEND="Weekend"


# attendance status enum
class AttendanceStatus(str,enum.Enum):
    PRESENT="Present"
    ABSENT="Absent"
    HALF_DAY="Half Day"
    WORK_FROM_HOME="Work From Home"


# user model
class User(Base):
    __tablename__="users"

    # primary key
    id=Column(Integer,primary_key=True,index=True)

    # user name
    name=Column(String(100),nullable=False)

    # unique email
    email=Column(String(120),unique=True,index=True,nullable=False)

    # hashed password
    password=Column(String(255),nullable=False)

    # user role
    role=Column(Enum(UserRole),nullable=False,default=UserRole.EMPLOYEE)

    # active status
    is_active=Column(Boolean,default=True,nullable=False)

    # created time
    created_at=Column(DateTime,default=datetime.utcnow,nullable=False)

    # updated time
    updated_at=Column(DateTime,default=datetime.utcnow,onupdate=datetime.utcnow,nullable=False)

    # employee relationship
    employee=relationship("Employee",back_populates="user",uselist=False,cascade="all,delete")


# employee model
class Employee(Base):
    __tablename__="employees"

    # primary key
    id=Column(Integer,primary_key=True,index=True)

    # user foreign key
    user_id=Column(Integer,ForeignKey("users.id",ondelete="CASCADE"),unique=True,nullable=False)

    # phone number
    phone=Column(String(15),nullable=False)

    # department
    department=Column(String(100),nullable=False)

    # designation
    designation=Column(String(100),nullable=False)

    # active status
    is_active=Column(Boolean,default=True,nullable=False)

    # created time
    created_at=Column(DateTime,default=datetime.utcnow,nullable=False)

    # updated time
    updated_at=Column(DateTime,default=datetime.utcnow,onupdate=datetime.utcnow,nullable=False)

    # user relationship
    user=relationship("User",back_populates="employee")

    # attendance relationship
    attendances=relationship("Attendance",back_populates="employee",cascade="all,delete")


# shift model
class Shift(Base):
    __tablename__="shifts"

    # primary key
    id=Column(Integer,primary_key=True,index=True)

    # shift name
    shift_name=Column(String(100),unique=True,nullable=False)

    # shift start time
    start_time=Column(Time,nullable=False)

    # shift end time
    end_time=Column(Time,nullable=False)

    # shift type
    shift_type=Column(Enum(ShiftType),nullable=False)

    # created time
    created_at=Column(DateTime,default=datetime.utcnow,nullable=False)

    # updated time
    updated_at=Column(DateTime,default=datetime.utcnow,onupdate=datetime.utcnow,nullable=False)

    # attendance relationship
    attendances=relationship("Attendance",back_populates="shift")


# attendance model
class Attendance(Base):
    __tablename__="attendances"

    # one attendance per employee per day
    __table_args__=(UniqueConstraint("employee_id","date",name="uq_employee_date"),)

    # primary key
    id=Column(Integer,primary_key=True,index=True)

    # employee foreign key
    employee_id=Column(Integer,ForeignKey("employees.id",ondelete="CASCADE"),nullable=False)

    # shift foreign key
    shift_id=Column(Integer,ForeignKey("shifts.id",ondelete="CASCADE"),nullable=False)

    # attendance date
    date=Column(Date,nullable=False)

    # employee check in
    check_in=Column(Time,nullable=False)

    # employee check out
    check_out=Column(Time,nullable=False)

    # attendance status
    attendance_status=Column(Enum(AttendanceStatus),nullable=False)

    # created time
    created_at=Column(DateTime,default=datetime.utcnow,nullable=False)

    # updated time
    updated_at=Column(DateTime,default=datetime.utcnow,onupdate=datetime.utcnow,nullable=False)

    # employee relationship
    employee=relationship("Employee",back_populates="attendances")

    # shift relationship
    shift=relationship("Shift",back_populates="attendances")