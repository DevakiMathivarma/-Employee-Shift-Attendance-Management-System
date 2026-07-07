from fastapi.testclient import TestClient
from app.main import app

client=TestClient(app)


# test register employee
def test_register_employee():

    payload={
        "name":"John Doe",
        "email":"john@example.com",
        "password":"John@123",
        "phone":"9876543210",
        "department":"IT",
        "designation":"Python Developer"
    }

    response=client.post(
        "/auth/register",
        json=payload
    )

    assert response.status_code in [200,201]


# test duplicate registration
def test_duplicate_register():

    payload={
        "name":"John Doe",
        "email":"john@example.com",
        "password":"John@123",
        "phone":"9876543210",
        "department":"IT",
        "designation":"Python Developer"
    }

    client.post(
        "/auth/register",
        json=payload
    )

    response=client.post(
        "/auth/register",
        json=payload
    )

    assert response.status_code in [400,409]


# test login success
def test_login_success():

    payload={
        "email":"john@example.com",
        "password":"John@123"
    }

    response=client.post(
        "/auth/login",
        json=payload
    )

    assert response.status_code==200

    assert "access_token" in response.json()

    assert response.json()["token_type"]=="bearer"


# test login invalid password
def test_login_invalid_password():

    payload={
        "email":"john@example.com",
        "password":"WrongPassword"
    }

    response=client.post(
        "/auth/login",
        json=payload
    )

    assert response.status_code==401


# test login invalid email
def test_login_invalid_email():

    payload={
        "email":"invalid@gmail.com",
        "password":"John@123"
    }

    response=client.post(
        "/auth/login",
        json=payload
    )

    assert response.status_code==401


# test register invalid email
def test_register_invalid_email():

    payload={
        "name":"John",
        "email":"invalidemail",
        "password":"John@123",
        "phone":"9876543210",
        "department":"IT",
        "designation":"Developer"
    }

    response=client.post(
        "/auth/register",
        json=payload
    )

    assert response.status_code==422

# test register short password
def test_register_short_password():

    payload={
        "name":"John",
        "email":"john1@example.com",
        "password":"123",
        "phone":"9876543210",
        "department":"IT",
        "designation":"Developer"
    }

    response=client.post(
        "/auth/register",
        json=payload
    )

    assert response.status_code==422


# test register invalid phone
def test_register_invalid_phone():

    payload={
        "name":"John",
        "email":"john2@example.com",
        "password":"John@123",
        "phone":"12345",
        "department":"IT",
        "designation":"Developer"
    }

    response=client.post(
        "/auth/register",
        json=payload
    )

    assert response.status_code==422


# test register missing name
def test_register_missing_name():

    payload={
        "email":"john3@example.com",
        "password":"John@123",
        "phone":"9876543210",
        "department":"IT",
        "designation":"Developer"
    }

    response=client.post(
        "/auth/register",
        json=payload
    )

    assert response.status_code==422


# test register missing email
def test_register_missing_email():

    payload={
        "name":"John",
        "password":"John@123",
        "phone":"9876543210",
        "department":"IT",
        "designation":"Developer"
    }

    response=client.post(
        "/auth/register",
        json=payload
    )

    assert response.status_code==422


# test register missing password
def test_register_missing_password():

    payload={
        "name":"John",
        "email":"john4@example.com",
        "phone":"9876543210",
        "department":"IT",
        "designation":"Developer"
    }

    response=client.post(
        "/auth/register",
        json=payload
    )

    assert response.status_code==422


# test login missing password
def test_login_missing_password():

    payload={
        "email":"john@example.com"
    }

    response=client.post(
        "/auth/login",
        json=payload
    )

    assert response.status_code==422


# test login missing email
def test_login_missing_email():

    payload={
        "password":"John@123"
    }

    response=client.post(
        "/auth/login",
        json=payload
    )

    assert response.status_code==422


# test empty login request
def test_empty_login():

    response=client.post(
        "/auth/login",
        json={}
    )

    assert response.status_code==422


# test empty register request
def test_empty_register():

    response=client.post(
        "/auth/register",
        json={}
    )

    assert response.status_code==422