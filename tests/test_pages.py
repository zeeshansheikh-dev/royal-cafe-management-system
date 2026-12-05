import pytest


@pytest.mark.parametrize("path", [
    "/",
    "/menu",
    "/about",
    "/contact",
    "/login",
    "/signup",
    "/cart"
])
def test_public_pages(client, path):
    response = client.get(path)
    assert response.status_code == 200


@pytest.mark.parametrize("path", [
    "/checkout",
    "/orders",
    "/reservations",
    "/feedback",
    "/admin"
])
def test_guest_protected_pages(client, path):
    response = client.get(path)

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


@pytest.mark.parametrize("path", [
    "/checkout",
    "/orders",
    "/reservations",
    "/feedback"
])
def test_customer_protected_pages(customer_client, path):
    response = customer_client.get(path)
    assert response.status_code == 200


@pytest.mark.parametrize("path", [
    "/login",
    "/signup"
])
def test_authenticated_user_redirect(customer_client, path):
    response = customer_client.get(path)
    assert response.status_code == 302


def test_customer_cannot_access_admin_page(customer_client):
    response = customer_client.get("/admin")
    assert response.status_code == 403


def test_admin_dashboard_page(admin_client):
    response = admin_client.get("/admin")
    assert response.status_code == 200
