def test_guest_cannot_access_admin(client):

    response = client.get("/api/admin/check")

    assert response.status_code == 401


def test_customer_cannot_access_admin(customer_client):

    response = customer_client.get("/api/admin/check")

    assert response.status_code == 403


def test_admin_can_access_admin(admin_client):

    response = admin_client.get("/api/admin/check")

    assert response.status_code == 200


def test_customer_cannot_access_dashboard(customer_client):

    response = customer_client.get("/api/admin/dashboard")

    assert response.status_code == 403


def test_admin_can_access_dashboard(admin_client):

    response = admin_client.get("/api/admin/dashboard")

    assert response.status_code == 200


def test_guest_cannot_access_orders(client):

    response = client.get("/api/orders")

    assert response.status_code == 401
