from fastapi.testclient import TestClient
from app.main import app

client=TestClient(app)


# sample admin token
admin_token="your_admin_token_here"

headers={
    "Authorization":f"Bearer {admin_token}"
}


# test create shift
def test_create_shift():

    payload={
        "shift_name":"Morning Shift",
        "start_time":"09:00:00",
        "end_time":"18:00:00",
        "shift_type":"Regular"
    }

    response=client.post(
        "/shifts",
        headers=headers,
        json=payload
    )

    assert response.status_code in [200,201]


# test duplicate shift
def test_duplicate_shift():

    payload={
        "shift_name":"Morning Shift",
        "start_time":"09:00:00",
        "end_time":"18:00:00",
        "shift_type":"Regular"
    }

    client.post(
        "/shifts",
        headers=headers,
        json=payload
    )

    response=client.post(
        "/shifts",
        headers=headers,
        json=payload
    )

    assert response.status_code in [400,409]


# test invalid shift timing
def test_invalid_shift_time():

    payload={
        "shift_name":"Night Shift",
        "start_time":"18:00:00",
        "end_time":"09:00:00",
        "shift_type":"Night"
    }

    response=client.post(
        "/shifts",
        headers=headers,
        json=payload
    )

    assert response.status_code in [400,422]


# test get all shifts
def test_get_all_shifts():

    response=client.get(
        "/shifts",
        headers=headers
    )

    assert response.status_code==200


# test update shift
def test_update_shift():

    payload={
        "shift_name":"Updated Morning Shift",
        "end_time":"19:00:00"
    }

    response=client.put(
        "/shifts/1",
        headers=headers,
        json=payload
    )

    assert response.status_code in [200,404]


# test update invalid shift
def test_update_invalid_shift():

    payload={
        "shift_name":"Testing Shift"
    }

    response=client.put(
        "/shifts/999",
        headers=headers,
        json=payload
    )

    assert response.status_code==404


# test update duplicate shift
def test_update_duplicate_shift():

    payload={
        "shift_name":"Morning Shift"
    }

    response=client.put(
        "/shifts/2",
        headers=headers,
        json=payload
    )

    assert response.status_code in [400,404]


# test create shift without token
def test_create_shift_without_token():

    payload={
        "shift_name":"General Shift",
        "start_time":"09:00:00",
        "end_time":"18:00:00",
        "shift_type":"Regular"
    }

    response=client.post(
        "/shifts",
        json=payload
    )

    assert response.status_code==401


# test get shifts without token
def test_get_shifts_without_token():

    response=client.get(
        "/shifts"
    )

    assert response.status_code==401


# test update shift without token
def test_update_shift_without_token():

    payload={
        "shift_name":"New Shift"
    }

    response=client.put(
        "/shifts/1",
        json=payload
    )

    assert response.status_code==401


# test invalid token
def test_shift_invalid_token():

    response=client.get(
        "/shifts",
        headers={
            "Authorization":"Bearer invalidtoken"
        }
    )

    assert response.status_code==401