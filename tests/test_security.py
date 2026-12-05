import pytest

from conftest import api_request


@pytest.fixture
def second_customer(app):

    client = app.test_client()

    response = api_request(
        client,
        "POST",
        "/api/auth/register",
        {
            "name": "Second Test Customer",
            "email": "second@example.com",
            "phone": "9000000004",
            "password": "SecondCustomer@123"
        }
    )

    assert response.status_code in (200, 201)

    response = api_request(
        client,
        "POST",
        "/api/auth/login",
        {
            "email": "second@example.com",
            "password": "SecondCustomer@123"
        }
    )

    assert response.status_code == 200

    return client


def test_sql_injection_login(client):

    response = api_request(
        client,
        "POST",
        "/api/auth/login",
        {
            "email": "' OR 1=1 --",
            "password": "anything"
        }
    )

    assert response.status_code in (400, 401)
    assert client.get("/api/auth/me").status_code == 401


def test_invalid_csrf_token(client):

    response = client.post(
        "/api/auth/login",
        json={
            "email": "customer@example.com",
            "password": "TestCustomer@123"
        },
        headers={
            "X-CSRFToken": "invalid-token"
        }
    )

    assert response.status_code == 400


def test_customer_cannot_edit_menu(
    customer_client, menu_item
):

    response = api_request(
        customer_client,
        "PUT",
        f"/api/menu/{menu_item}",
        {
            "name": "Unauthorized Change",
            "category": "coffee",
            "price": "1.00"
        }
    )

    assert response.status_code == 403


def test_customer_cannot_delete_menu(
    customer_client, menu_item
):

    response = api_request(
        customer_client,
        "DELETE",
        f"/api/menu/{menu_item}"
    )

    assert response.status_code == 403


def test_cross_account_order_access(
    customer_client, second_customer, menu_item
):

    from test_orders import create_order

    order = create_order(customer_client, menu_item)

    response = second_customer.get(
        f"/api/orders/{order['id']}"
    )

    assert response.status_code in (403, 404)


def test_cross_account_order_history(
    customer_client, second_customer, menu_item
):

    from test_orders import create_order

    create_order(customer_client, menu_item)

    response = second_customer.get("/api/orders")

    assert response.status_code == 200
    assert response.get_json() == []


def test_cross_account_reservation_cancellation(
    customer_client, second_customer
):

    from test_reservations import create_reservation

    reservation = create_reservation(customer_client)

    response = api_request(
        second_customer,
        "PATCH",
        f"/api/reservations/{reservation['id']}/status",
        {"status": "cancelled"}
    )

    assert response.status_code in (403, 404)

    reservations = customer_client.get(
        "/api/reservations"
    ).get_json()

    assert reservations[0]["status"] == "pending"


def test_cross_account_reservation_history(
    customer_client, second_customer
):

    from test_reservations import create_reservation

    create_reservation(customer_client)

    response = second_customer.get("/api/reservations")

    assert response.status_code == 200
    assert response.get_json() == []


def test_cross_account_feedback_history(
    customer_client, second_customer
):

    response = api_request(
        customer_client,
        "POST",
        "/api/feedback",
        {
            "rating": 5,
            "message": "Private customer feedback"
        }
    )

    assert response.status_code in (200, 201)

    response = second_customer.get("/api/feedback")

    assert response.status_code == 200
    assert response.get_json() == []


def test_customer_cannot_confirm_reservation(
    customer_client
):

    from test_reservations import create_reservation

    reservation = create_reservation(customer_client)

    response = api_request(
        customer_client,
        "PATCH",
        f"/api/reservations/{reservation['id']}/status",
        {"status": "confirmed"}
    )

    assert response.status_code in (400, 403)


def test_password_hash_not_exposed(customer_client):

    response = customer_client.get("/api/auth/me")

    assert response.status_code == 200

    content = response.get_data(as_text=True).lower()

    assert "password_hash" not in content
    assert "testcustomer@123" not in content
