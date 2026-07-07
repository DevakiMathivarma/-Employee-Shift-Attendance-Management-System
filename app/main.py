from fastapi import FastAPI
from sqlalchemy.orm import Session
import logging

from app.db import Base,engine,SessionLocal
from app.services.auth_service import create_default_admin
from app.routes.auth import router as auth_router
from app.routes.employee import router as employee_router
from app.routes.shift import router as shift_router
from app.routes.attendance import router as attendance_router
from app.routes.dashboard import router as dashboard_router


# logging configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s"
)

logger=logging.getLogger(__name__)


# create database tables
Base.metadata.create_all(bind=engine)


# create fastapi app
app=FastAPI(
    title="Employee Shift & Attendance Management System",
    version="1.0.0",
    description="FastAPI Employee Shift & Attendance Management System"
)


# startup event
@app.on_event("startup")
def startup():

    logger.info("application started")

    db:Session=SessionLocal()

    try:

        create_default_admin(db)

        logger.info("default admin checked successfully")

    finally:

        db.close()


# include routers
app.include_router(auth_router)

app.include_router(employee_router)

app.include_router(shift_router)

app.include_router(attendance_router)

app.include_router(dashboard_router)


# root endpoint
@app.get("/")
def root():

    logger.info("root endpoint accessed")

    return{
        "message":"Employee Shift & Attendance Management System API"
    }