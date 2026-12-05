from extensions import db
from sqlalchemy import text


def test_application_info(client):

    response = client.get("/api/info")

    assert response.status_code == 200
    assert response.get_json()["status"] == "running"


def test_database_health(client):

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.get_json()["status"] == "UP"
    assert response.get_json()["database"] == "connected"


def test_database_isolation(app):

    with app.app_context():

        assert db.engine.url.database == ":memory:"


def test_foreign_keys_enabled(app):

    with app.app_context():

        result = db.session.execute(
            text("PRAGMA foreign_keys")
        ).scalar()

        assert result == 1


def test_homepage_loads(client):

    response = client.get("/")

    assert response.status_code == 200


def test_public_menu_loads(client):

    response = client.get("/menu")

    assert response.status_code == 200
