import pytest

from app import create_app
from extensions import db
from models import User


@pytest.fixture
def app():

    application = create_app({
        "TESTING": True,
        "SECRET_KEY": "royal-cafe-test-key-only",
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "WTF_CSRF_ENABLED": True,
    })

    with application.app_context():

        assert db.engine.url.database == ":memory:"

        admin = User(
            name="Test Administrator",
            email="admin@example.com",
            phone="9000000001",
            role="admin"
        )

        admin.set_password("TestAdmin@123")

        customer = User(
            name="Test Customer",
            email="customer@example.com",
            phone="9000000002",
            role="customer"
        )

        customer.set_password("TestCustomer@123")

        db.session.add_all([admin, customer])
        db.session.commit()

    yield application

    with application.app_context():
        db.session.remove()
        db.drop_all()
        db.engine.dispose()


@pytest.fixture
def client(app):
    return app.test_client()


def api_request(client, method, path, data=None):

    headers = {
        "Accept": "application/json"
    }

    if method not in ("GET", "HEAD"):

        response = client.get("/api/auth/csrf")

        assert response.status_code == 200

        headers["X-CSRFToken"] = (
            response.get_json()["csrf_token"]
        )

    return client.open(
        path,
        method=method,
        json=data,
        headers=headers
    )


@pytest.fixture
def customer_client(app):

    client = app.test_client()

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

    return client


@pytest.fixture
def admin_client(app):

    client = app.test_client()

    response = api_request(
        client,
        "POST",
        "/api/auth/login",
        {
            "email": "admin@example.com",
            "password": "TestAdmin@123"
        }
    )

    assert response.status_code == 200

    return client

@pytest.fixture
def menu_item(app):

    from models import MenuItem
    from decimal import Decimal

    with app.app_context():

        item = MenuItem(
            name="Test Cappuccino",
            description="Freshly prepared coffee",
            category="coffee",
            price=Decimal("149.00"),
            is_available=True
        )

        db.session.add(item)
        db.session.commit()

        return item.id
