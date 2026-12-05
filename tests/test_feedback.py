import pytest
from conftest import api_request


def feedback_data():
    return {
        "rating": 5,
        "message": "Excellent food and customer service."
    }


def test_submit_feedback(customer_client):
    response = api_request(
        customer_client,
        "POST",
        "/api/feedback",
        feedback_data()
    )

    assert response.status_code in (200, 201)


@pytest.mark.parametrize("rating", [0, 6, -1, "5", True])
def test_invalid_rating(customer_client, rating):
    data = feedback_data()
    data["rating"] = rating

    response = api_request(
        customer_client, "POST", "/api/feedback", data
    )
    assert response.status_code == 400


def test_empty_feedback(customer_client):
    data = feedback_data()
    data["message"] = ""

    response = api_request(
        customer_client, "POST", "/api/feedback", data
    )
    assert response.status_code == 400


def test_feedback_history(customer_client):
    response = api_request(
        customer_client,
        "POST",
        "/api/feedback",
        feedback_data()
    )

    assert response.status_code in (200, 201)

    response = customer_client.get("/api/feedback")

    assert response.status_code == 200
    assert len(response.get_json()) == 1
    assert response.get_json()[0]["rating"] == 5


def test_customer_cannot_view_all_feedback(customer_client):
    response = customer_client.get("/api/feedback/admin/all")
    assert response.status_code == 403


def test_admin_can_view_all_feedback(admin_client):
    response = admin_client.get("/api/feedback/admin/all")
    assert response.status_code == 200


def test_guest_cannot_submit_feedback(client):
    response = api_request(
        client,
        "POST",
        "/api/feedback",
        feedback_data()
    )

    assert response.status_code == 401
