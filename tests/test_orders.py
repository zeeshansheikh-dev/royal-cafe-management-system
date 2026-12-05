from decimal import Decimal

import pytest
from conftest import api_request


def order_data(menu_item):
    return {
        "items": [
            {
                "menu_item_id": menu_item,
                "quantity": 2
            }
        ],
        "delivery_address": "123 Fictional Test Street",
        "payment_method": "COD"
    }


def create_order(client, menu_item):
    response = api_request(
        client, "POST", "/api/orders", order_data(menu_item)
    )

    assert response.status_code in (200, 201)

    return response.get_json()["order"]


def test_create_order(customer_client, menu_item):
    order = create_order(customer_client, menu_item)

    assert Decimal(str(order["total"])) == Decimal("298.00")
    assert order["status"] == "pending"


def test_server_calculates_price(customer_client, menu_item):
    data = order_data(menu_item)

    data["total"] = 1
    data["items"][0]["unit_price"] = 1

    response = api_request(
        customer_client, "POST", "/api/orders", data
    )

    assert response.status_code in (200, 201)

    order = response.get_json()["order"]
    assert Decimal(str(order["total"])) == Decimal("298.00")


def test_empty_cart(customer_client, menu_item):
    data = order_data(menu_item)
    data["items"] = []

    response = api_request(
        customer_client, "POST", "/api/orders", data
    )
    assert response.status_code == 400


@pytest.mark.parametrize("quantity", [0, -1, 21, "2", True])
def test_invalid_quantity(customer_client, menu_item, quantity):
    data = order_data(menu_item)
    data["items"][0]["quantity"] = quantity

    response = api_request(
        customer_client, "POST", "/api/orders", data
    )
    assert response.status_code == 400


def test_invalid_payment_method(customer_client, menu_item):
    data = order_data(menu_item)
    data["payment_method"] = "INVALID"

    response = api_request(
        customer_client, "POST", "/api/orders", data
    )
    assert response.status_code == 400


def test_invalid_delivery_address(customer_client, menu_item):
    data = order_data(menu_item)
    data["delivery_address"] = "abc"

    response = api_request(
        customer_client, "POST", "/api/orders", data
    )
    assert response.status_code == 400


def test_order_history(customer_client, menu_item):
    order = create_order(customer_client, menu_item)

    response = customer_client.get("/api/orders")

    assert response.status_code == 200
    assert any(
        item["id"] == order["id"]
        for item in response.get_json()
    )


def test_customer_cannot_view_all_orders(customer_client):
    response = customer_client.get("/api/orders/admin/all")
    assert response.status_code == 403


def test_admin_can_view_all_orders(
    customer_client, admin_client, menu_item
):
    create_order(customer_client, menu_item)

    response = admin_client.get("/api/orders/admin/all")

    assert response.status_code == 200
    assert len(response.get_json()) == 1


def test_complete_order_workflow(
    customer_client, admin_client, menu_item
):
    order = create_order(customer_client, menu_item)
    order_id = order["id"]

    statuses = [
        "confirmed",
        "preparing",
        "ready",
        "out_for_delivery",
        "delivered"
    ]

    for status in statuses:

        response = api_request(
            admin_client,
            "PATCH",
            f"/api/orders/{order_id}/status",
            {"status": status}
        )

        assert response.status_code == 200

    response = customer_client.get("/api/orders")

    assert response.get_json()[0]["status"] == "delivered"


def test_invalid_order_transition(
    customer_client, admin_client, menu_item
):
    order = create_order(customer_client, menu_item)

    response = api_request(
        admin_client,
        "PATCH",
        f"/api/orders/{order['id']}/status",
        {"status": "delivered"}
    )

    assert response.status_code == 400


def test_customer_cannot_change_order_status(
    customer_client, menu_item
):
    order = create_order(customer_client, menu_item)

    response = api_request(
        customer_client,
        "PATCH",
        f"/api/orders/{order['id']}/status",
        {"status": "confirmed"}
    )

    assert response.status_code == 403
