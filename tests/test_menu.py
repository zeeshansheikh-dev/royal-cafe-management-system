import pytest
from conftest import api_request


def menu_data():
    return {
        "name": "Test Burger",
        "description": "Fresh burger",
        "category": "burger",
        "price": "199.00"
    }


def test_public_menu(client, menu_item):
    response = client.get("/api/menu")
    assert response.status_code == 200
    assert len(response.get_json()) == 1


def test_get_menu_item(client, menu_item):
    response = client.get(f"/api/menu/{menu_item}")
    assert response.status_code == 200
    assert response.get_json()["name"] == "Test Cappuccino"


def test_missing_menu_item(client):
    response = client.get("/api/menu/99999")
    assert response.status_code == 404


def test_category_filter(client, menu_item):
    response = client.get("/api/menu?category=coffee")
    assert len(response.get_json()) == 1

    response = client.get("/api/menu?category=burger")
    assert len(response.get_json()) == 0


def test_admin_create_menu_item(admin_client):
    response = api_request(
        admin_client, "POST", "/api/menu", menu_data()
    )
    assert response.status_code in (200, 201)

    items = admin_client.get("/api/menu").get_json()
    assert any(item["name"] == "Test Burger" for item in items)


def test_admin_update_menu_item(admin_client, menu_item):
    response = api_request(
        admin_client,
        "PUT",
        f"/api/menu/{menu_item}",
        menu_data()
    )
    assert response.status_code == 200

    item = admin_client.get(
        f"/api/menu/{menu_item}"
    ).get_json()

    assert item["name"] == "Test Burger"


def test_admin_delete_menu_item(admin_client, menu_item):
    response = api_request(
        admin_client,
        "DELETE",
        f"/api/menu/{menu_item}"
    )
    assert response.status_code in (200, 204)

    response = admin_client.get(f"/api/menu/{menu_item}")
    assert response.status_code == 404


@pytest.mark.parametrize("price", ["-10", "0", "abc", "NaN"])
def test_invalid_menu_price(admin_client, price):
    data = menu_data()
    data["price"] = price

    response = api_request(
        admin_client, "POST", "/api/menu", data
    )
    assert response.status_code == 400


def test_customer_cannot_create_menu_item(customer_client):
    response = api_request(
        customer_client, "POST", "/api/menu", menu_data()
    )
    assert response.status_code == 403


def test_guest_cannot_create_menu_item(client):
    response = api_request(
        client, "POST", "/api/menu", menu_data()
    )
    assert response.status_code == 401
