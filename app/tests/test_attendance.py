from fastapi.testclient import TestClient
from app.main import app

client=TestClient(app)


# sample admin token
admin_token="your_admin_token_here"

headers={
    "Authorization":f"Bearer {admin_token}"
}


# test create attendance
def test_create_attendance():

    payload={
        "employee_id":1,
        "shift_id":1,
        "date":"2026-07-10",
        "check_in":"09:00:00",
        "check_out":"18:00:00",
        "attendance_status":"Present"
    }

    response=client.post(
        "/attendance",
        headers=headers,
        json=payload
    )

    assert response.status_code in [200,201]


# test duplicate attendance
def test_duplicate_attendance():

    payload={
        "employee_id":1,
        "shift_id":1,
        "date":"2026-07-10",
        "check_in":"09:00:00",
        "check_out":"18:00:00",
        "attendance_status":"Present"
    }

    client.post(
        "/attendance",
        headers=headers,
        json=payload
    )

    response=client.post(
        "/attendance",
        headers=headers,
        json=payload
    )

    assert response.status_code in [400,409]


# test invalid employee
def test_invalid_employee():

    payload={
        "employee_id":999,
        "shift_id":1,
        "date":"2026-07-11",
        "check_in":"09:00:00",
        "check_out":"18:00:00",
        "attendance_status":"Present"
    }

    response=client.post(
        "/attendance",
        headers=headers,
        json=payload
    )

    assert response.status_code==404


# test invalid shift
def test_invalid_shift():

    payload={
        "employee_id":1,
        "shift_id":999,
        "date":"2026-07-11",
        "check_in":"09:00:00",
        "check_out":"18:00:00",
        "attendance_status":"Present"
    }

    response=client.post(
        "/attendance",
        headers=headers,
        json=payload
    )

    assert response.status_code==404


# test invalid attendance timing
def test_invalid_attendance_time():

    payload={
        "employee_id":1,
        "shift_id":1,
        "date":"2026-07-12",
        "check_in":"18:00:00",
        "check_out":"09:00:00",
        "attendance_status":"Present"
    }

    response=client.post(
        "/attendance",
        headers=headers,
        json=payload
    )

    assert response.status_code in [400,422]


# test get all attendance
def test_get_all_attendance():

    response=client.get(
        "/attendance",
        headers=headers
    )

    assert response.status_code==200


# test get employee attendance
def test_get_employee_attendance():

    response=client.get(
        "/attendance/1",
        headers=headers
    )

    assert response.status_code in [200,404]


# test get invalid employee attendance
def test_get_invalid_employee_attendance():

    response=client.get(
        "/attendance/999",
        headers=headers
    )

    assert response.status_code==404


# test update attendance
def test_update_attendance():

    payload={
        "check_out":"19:00:00",
        "attendance_status":"Half Day"
    }

    response=client.put(
        "/attendance/1",
        headers=headers,
        json=payload
    )

    assert response.status_code in [200,404]


# test update invalid attendance
def test_update_invalid_attendance():

    payload={
        "attendance_status":"Absent"
    }

    response=client.put(
        "/attendance/999",
        headers=headers,
        json=payload
    )

    assert response.status_code==404


# test attendance without token
def test_attendance_without_token():

    response=client.get(
        "/attendance"
    )

    assert response.status_code==401


# test create attendance without token
def test_create_attendance_without_token():

    payload={
        "employee_id":1,
        "shift_id":1,
        "date":"2026-07-15",
        "check_in":"09:00:00",
        "check_out":"18:00:00",
        "attendance_status":"Present"
    }

    response=client.post(
        "/attendance",
        json=payload
    )

    assert response.status_code==401


# test update attendance without token
def test_update_attendance_without_token():

    payload={
        "attendance_status":"Present"
    }

    response=client.put(
        "/attendance/1",
        json=payload
    )

    assert response.status_code==401


# test attendance invalid token
def test_attendance_invalid_token():

    response=client.get(
        "/attendance",
        headers={
            "Authorization":"Bearer invalidtoken"
        }
    )

    assert response.status_code==401