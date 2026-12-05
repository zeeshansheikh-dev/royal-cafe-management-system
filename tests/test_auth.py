from conftest import api_request
from extensions import db
from models import User


def registration_data():

    return {
        "name": "New Test Customer",
        "email": "new@example.com",
        "phone": "9000000003",
        "password": "NewCustomer@123"
    }


def test_successful_registration(client, app):

    data = registration_data()

    response = api_request(
        client, "POST", "/api/auth/register", data
    )

    assert response.status_code in (200, 201)

    with app.app_context():

        user = User.query.filter_by(
            email=data["email"]
        ).first()

        assert user is not None
        assert user.role == "customer"
        assert user.password_hash != data["password"]
        assert user.check_password(data["password"])


def test_duplicate_email(client):

    data = registration_data()
    data["email"] = "customer@example.com"

    response = api_request(
        client, "POST", "/api/auth/register", data
    )

    assert response.status_code == 409


def test_invalid_email(client):

    data = registration_data()
    data["email"] = "invalid-email"

    response = api_request(
        client, "POST", "/api/auth/register", data
    )

    assert response.status_code == 400


def test_weak_password(client):

    data = registration_data()
    data["password"] = "123"

    response = api_request(
        client, "POST", "/api/auth/register", data
    )

    assert response.status_code == 400


def test_invalid_phone(client):

    data = registration_data()
    data["phone"] = "123"

    response = api_request(
        client, "POST", "/api/auth/register", data
    )

    assert response.status_code == 400


def test_missing_name(client):

    data = registration_data()
    data.pop("name")

    response = api_request(
        client, "POST", "/api/auth/register", data
    )

    assert response.status_code == 400


def test_registration_cannot_create_admin(client, app):

    data = registration_data()
    data["role"] = "admin"

    response = api_request(
        client, "POST", "/api/auth/register", data
    )

    assert response.status_code in (200, 201, 400, 403)

    with app.app_context():

        user = User.query.filter_by(
            email=data["email"]
        ).first()

        if user is not None:
            assert user.role == "customer"


def test_customer_login(client):

    response = api_request(
        client,
        "POST",
        "/api/auth/login",
        {
            "email": "customer@example.com",
            "password": "TestCustomer@123"
        }
    )

    assert response.status_code == 200


def test_invalid_password(client):

    response = api_request(
        client,
        "POST",
        "/api/auth/login",
        {
            "email": "customer@example.com",
            "password": "WrongPassword"
        }
    )

    assert response.status_code == 401


def test_unknown_user(client):

    response = api_request(
        client,
        "POST",
        "/api/auth/login",
        {
            "email": "unknown@example.com",
            "password": "WrongPassword"
        }
    )

    assert response.status_code == 401


def test_authenticated_user_profile(customer_client):

    response = customer_client.get("/api/auth/me")

    assert response.status_code == 200


def test_unauthenticated_user_profile(client):

    response = client.get("/api/auth/me")

    assert response.status_code == 401


def test_logout(customer_client):

    response = api_request(
        customer_client,
        "POST",
        "/api/auth/logout"
    )

    assert response.status_code == 200

    response = customer_client.get("/api/auth/me")

    assert response.status_code == 401


def test_missing_csrf_token(client):

    response = client.post(
        "/api/auth/register",
        json=registration_data()
    )

    assert response.status_code == 400
