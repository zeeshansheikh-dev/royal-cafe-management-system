from flask import Flask, jsonify
from flask_login import login_required, current_user
from flask_wtf.csrf import CSRFError
from sqlalchemy import text, event
from config import Config
from extensions import db, login_manager, csrf
from models import User
from routes.auth import auth_bp
from routes.menu import menu_bp
from routes.orders import orders_bp
from routes.reservations import reservations_bp
from routes.feedback import feedback_bp
from routes.admin import admin_bp
from routes.pages import pages_bp


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)

    if test_config is not None:
        app.config.update(test_config)

    if not app.config["SECRET_KEY"]:
        raise RuntimeError("SECRET_KEY must be configured")

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(menu_bp)
    app.register_blueprint(orders_bp)
    app.register_blueprint(reservations_bp)
    app.register_blueprint(feedback_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(pages_bp)

    @login_manager.user_loader
    def load_user(user_id):
        try:
            return db.session.get(User, int(user_id))
        except (ValueError, TypeError):
            return None

    @login_manager.unauthorized_handler
    def unauthorized():
        return jsonify({
            "error": "Authentication required"
        }), 401

    @app.errorhandler(CSRFError)
    def handle_csrf_error(error):
        return jsonify({
            "error": "Invalid or missing CSRF token"
        }), 400

    @app.get("/api/info")
    def home():
        return jsonify({
            "application": "Royal Cafe Management System",
            "version": "1.0.0-dev",
            "status": "running"
        })

    @app.get("/api/health")
    def health():
        try:
            db.session.execute(text("SELECT 1"))
            return jsonify({
                "status": "UP",
                "service": "Royal Cafe Backend",
                "database": "connected"
            })
        except Exception:
            app.logger.exception("Database health check failed")
            return jsonify({
                "status": "DOWN",
                "database": "unavailable"
            }), 503

    @app.get("/api/admin/check")
    @login_required
    def admin_check():
        if current_user.role != "admin":
            return jsonify({"error": "Access denied"}), 403

        return jsonify({"message": "Admin access granted"})

    with app.app_context():
        @event.listens_for(db.engine, "connect")
        def enable_foreign_keys(connection, record):
            cursor = connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

        db.create_all()

    return app


_default_app = None


def __getattr__(name):
    global _default_app

    if name == "app":
        if _default_app is None:
            _default_app = create_app()

        return _default_app

    raise AttributeError(name)

if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000)






