from datetime import datetime, timedelta, timezone

import pytest
from conftest import api_request


def reservation_data():

    ist = timezone(timedelta(hours=5, minutes=30))
    tomorrow = datetime.now(ist) + timedelta(days=1)

    return {
        "date": tomorrow.strftime("%Y-%m-%d"),
        "time": "18:00",
        "guests": 4,
        "special_request": "Window seating"
    }


def create_reservation(client):
    response = api_request(
        client,
        "POST",
        "/api/reservations",
        reservation_data()
    )

    assert response.status_code in (200, 201)

    reservations = client.get(
        "/api/reservations"
    ).get_json()

    return reservations[0]


def test_create_reservation(customer_client):
    reservation = create_reservation(customer_client)

    assert reservation["guests"] == 4
    assert reservation["status"] == "pending"


def test_past_reservation(customer_client):
    data = reservation_data()
    data["date"] = "2020-01-01"

    response = api_request(
        customer_client, "POST", "/api/reservations", data
    )
    assert response.status_code == 400


@pytest.mark.parametrize("guests", [0, -1, 13, "4"])
def test_invalid_guest_count(customer_client, guests):
    data = reservation_data()
    data["guests"] = guests

    response = api_request(
        customer_client, "POST", "/api/reservations", data
    )
    assert response.status_code == 400


def test_invalid_reservation_time(customer_client):
    data = reservation_data()
    data["time"] = "99:99"

    response = api_request(
        customer_client, "POST", "/api/reservations", data
    )
    assert response.status_code == 400


def test_customer_cancel_reservation(customer_client):
    reservation = create_reservation(customer_client)

    response = api_request(
        customer_client,
        "PATCH",
        f"/api/reservations/{reservation['id']}/status",
        {"status": "cancelled"}
    )

    assert response.status_code == 200


def test_admin_reservation_workflow(customer_client, admin_client):
    reservation = create_reservation(customer_client)
    reservation_id = reservation["id"]

    for status in ["confirmed", "completed"]:

        response = api_request(
            admin_client,
            "PATCH",
            f"/api/reservations/{reservation_id}/status",
            {"status": status}
        )

        assert response.status_code == 200

    reservations = customer_client.get(
        "/api/reservations"
    ).get_json()

    assert reservations[0]["status"] == "completed"


def test_customer_cannot_view_all_reservations(customer_client):
    response = customer_client.get("/api/reservations/admin/all")
    assert response.status_code == 403


def test_admin_can_view_all_reservations(admin_client):
    response = admin_client.get("/api/reservations/admin/all")
    assert response.status_code == 200
