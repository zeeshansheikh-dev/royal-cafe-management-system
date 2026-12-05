import sqlite3
from contextlib import closing

import flask
import flask_login
import flask_sqlalchemy
import flask_wtf


def test_required_dependencies():
    assert flask.Flask is not None
    assert flask_login.LoginManager is not None
    assert flask_sqlalchemy.SQLAlchemy is not None
    assert flask_wtf.CSRFProtect is not None


def test_sqlite_in_memory_database():
    with closing(sqlite3.connect(":memory:")) as connection:
        result = connection.execute("SELECT 1").fetchone()
        assert result == (1,)
