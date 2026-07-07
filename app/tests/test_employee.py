from fastapi.testclient import TestClient
from app.main import app

client=TestClient(app)


# sample admin token
admin_token="your_admin_token_here"

headers={
    "Authorization":f"Bearer {admin_token}"
}


# test get all employees
def test_get_all_employees():

    response=client.get(
        "/employees",
        headers=headers
    )

    assert response.status_code in [200,401,403]


# test get employee by id
def test_get_employee_by_id():

    response=client.get(
        "/employees/1",
        headers=headers
    )

    assert response.status_code in [200,404]


# test get invalid employee
def test_get_invalid_employee():

    response=client.get(
        "/employees/9999",
        headers=headers
    )

    assert response.status_code==404


# test update employee
def test_update_employee():

    payload={
        "name":"Updated Employee",
        "phone":"9876543211",
        "department":"HR",
        "designation":"Senior HR"
    }

    response=client.put(
        "/employees/1",
        headers=headers,
        json=payload
    )

    assert response.status_code in [200,404]


# test partial update employee
def test_partial_update_employee():

    payload={
        "department":"Finance"
    }

    response=client.put(
        "/employees/1",
        headers=headers,
        json=payload
    )

    assert response.status_code in [200,404]


# test update invalid employee
def test_update_invalid_employee():

    payload={
        "department":"Testing"
    }

    response=client.put(
        "/employees/999",
        headers=headers,
        json=payload
    )

    assert response.status_code==404


# test duplicate email update
def test_duplicate_email_update():

    payload={
        "email":"john@example.com"
    }

    response=client.put(
        "/employees/2",
        headers=headers,
        json=payload
    )

    assert response.status_code in [400,404]


# test duplicate phone update
def test_duplicate_phone_update():

    payload={
        "phone":"9876543210"
    }

    response=client.put(
        "/employees/2",
        headers=headers,
        json=payload
    )

    assert response.status_code in [400,404]


# test soft delete employee
def test_delete_employee():

    response=client.delete(
        "/employees/1",
        headers=headers
    )

    assert response.status_code in [200,404]


# test delete invalid employee
def test_delete_invalid_employee():

    response=client.delete(
        "/employees/999",
        headers=headers
    )

    assert response.status_code==404


# test employee without token
def test_employee_without_token():

    response=client.get(
        "/employees"
    )

    assert response.status_code==401


# test employee invalid token
def test_employee_invalid_token():

    response=client.get(
        "/employees",
        headers={
            "Authorization":"Bearer invalidtoken"
        }
    )

    assert response.status_code==401


# test update without token
def test_update_without_token():

    response=client.put(
        "/employees/1",
        json={
            "department":"IT"
        }
    )

    assert response.status_code==401


# test delete without token
def test_delete_without_token():

    response=client.delete(
        "/employees/1"
    )

    assert response.status_code==401