# Employee Shift & Attendance Management System

## Overview

The Employee Shift & Attendance Management System is a FastAPI-based backend application developed to manage employees, shifts, attendance records, and reports. The application uses JWT Authentication, Role-Based Access Control (RBAC), SQLAlchemy ORM, and Pydantic validation while following a clean architecture.

---

# Features

## Authentication

- Employee Self Registration
- JWT Authentication
- Password Hashing using Bcrypt
- Role-Based Authorization
- Default Admin Creation

---

## Employee Management

- View All Employees
- View Employee By ID
- Update Employee
- Soft Delete Employee

---

## Shift Management

- Create Shift
- View All Shifts
- Update Shift
- Multiple Shift Types
  - Regular
  - Night
  - Rotational
  - Weekend

---

## Attendance Management

- Create Attendance
- View Attendance
- View Employee Attendance
- Update Attendance
- One Attendance Record Per Employee Per Day
- Attendance Status
  - Present
  - Absent
  - Half Day
  - Work From Home

---

## Reports

- Dashboard Summary
- Monthly Attendance Report
- Department-wise Report
- Employee-wise Report
- Attendance Status Report
- Attendance Search
- Pagination

---

# Technology Stack

- Python 3.9+
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic
- JWT Authentication
- Passlib (bcrypt)
- Python-Jose
- Uvicorn
- Pytest

---

# Project Structure

```text
Employee_shift_and_attendance/
│
├── app/
│   ├── routes/
│   │   ├── auth.py
│   │   ├── employee.py
│   │   ├── shift.py
│   │   ├── attendance.py
│   │   └── dashboard.py
│   │
│   ├── services/
│   │   ├── auth_service.py
│   │   ├── employee_service.py
│   │   ├── shift_service.py
│   │   ├── attendance_service.py
│   │   └── dashboard_service.py
│   │
│   ├── schemas/
│   ├── utils/
│   ├── models.py
│   ├── db.py
│   └── main.py
│
├── tests/
│   ├── test_auth.py
│   ├── test_employee.py
│   ├── test_shift.py
│   └── test_attendance.py
│
├── .env
├── requirements.txt
└── README.md
```

---

# Installation

## Clone the Repository

```bash
git clone <your-github-repository-url>
```

```bash
cd Employee_shift_and_attendance
```

---

## Create Virtual Environment

```bash
python -m venv .venv
```

---

## Activate Virtual Environment

### Windows

```bash
.venv\Scripts\activate
```

### Linux / macOS

```bash
source .venv/bin/activate
```

---

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

# Environment Variables

Create a **.env** file in the project root.

```env
DATABASE_URL=sqlite:///./employee_shift_attendance.db

SECRET_KEY=your_secret_key

ALGORITHM=HS256

ACCESS_TOKEN_EXPIRE_MINUTES=30

DEFAULT_ADMIN_NAME=Admin

DEFAULT_ADMIN_EMAIL=admin@gmail.com

DEFAULT_ADMIN_PASSWORD=Admin@123
```

---

# Run the Application

```bash
uvicorn app.main:app --reload
```

Application URL

```
http://127.0.0.1:8000
```

---

# API Documentation

Swagger UI

```
http://127.0.0.1:8000/docs
```

ReDoc

```
http://127.0.0.1:8000/redoc
```

---

# Default Admin Credentials

| Email | Password |
|--------|----------|
| admin@gmail.com | Admin@123 |

---

# Authentication

## Register Employee

```
POST /auth/register
```

## Login

```
POST /auth/login
```

Use the generated JWT Token in the Authorization header.

```
Authorization

Bearer <access_token>
```

---

# API Endpoints

## Authentication

| Method | Endpoint |
|---------|----------|
| POST | /auth/register |
| POST | /auth/login |

---

## Employees

| Method | Endpoint |
|---------|----------|
| GET | /employees |
| GET | /employees/{employee_id} |
| PUT | /employees/{employee_id} |
| DELETE | /employees/{employee_id} |

---

## Shifts

| Method | Endpoint |
|---------|----------|
| POST | /shifts |
| GET | /shifts |
| PUT | /shifts/{shift_id} |

---

## Attendance

| Method | Endpoint |
|---------|----------|
| POST | /attendance |
| GET | /attendance |
| GET | /attendance/{employee_id} |
| PUT | /attendance/{attendance_id} |

---

## Dashboard

| Method | Endpoint |
|---------|----------|
| GET | /dashboard/summary |
| GET | /dashboard/monthly-report |
| GET | /dashboard/department-report |
| GET | /dashboard/employee-report |
| GET | /dashboard/status-report |
| GET | /dashboard/search |

---

# Business Rules

- Employees can self-register.
- Default Admin account is created automatically.
- Employee email must be unique.
- Shift names must be unique.
- One attendance record is allowed per employee per day.
- Check-out time must be greater than Check-in time.
- Employees can only view their own attendance.
- Admin can manage employees, shifts, attendance, and reports.
- Employee deletion is implemented as a Soft Delete.

---

# Running Tests

Run all tests

```bash
pytest
```

Run specific test files

```bash
pytest tests/test_auth.py
```

```bash
pytest tests/test_employee.py
```

```bash
pytest tests/test_shift.py
```

```bash
pytest tests/test_attendance.py
```

---

# Deliverables

- JWT Authentication
- Role-Based Authorization
- Employee Management
- Shift Management
- Attendance Management
- Dashboard Reports
- SQLAlchemy ORM
- Pydantic Validation
- Logging
- Swagger Documentation
- Postman Collection
- Pytest Test Cases
- GitHub Repository

