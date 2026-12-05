import re
from flask import Blueprint, request, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from flask_wtf.csrf import generate_csrf
from sqlalchemy.exc import IntegrityError
from extensions import db
from models import User

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.get("/csrf")
def csrf_token():
    return jsonify({"csrf_token": generate_csrf()})


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request"}), 400

    fields = ["name", "email", "phone", "password"]

    if not all(isinstance(data.get(f), str) for f in fields):
        return jsonify({"error": "All fields are required"}), 400

    name = data["name"].strip()
    email = data["email"].strip().lower()
    phone = data["phone"].strip()
    password = data["password"]

    if not name or len(name) > 100:
        return jsonify({"error": "Invalid name"}), 400

    if len(email) > 150 or not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+", email
    ):
        return jsonify({"error": "Invalid email address"}), 400

    if not re.fullmatch(r"[0-9]{10}", phone):
        return jsonify({"error": "Invalid phone number"}), 400

    if not 8 <= len(password) <= 128:
        return jsonify({
            "error": "Password must contain 8 to 128 characters"
        }), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Email already registered"}), 409

    user = User(
        name=name,
        email=email,
        phone=phone,
        role="customer"
    )

    user.set_password(password)

    try:
        db.session.add(user)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Registration conflict"}), 409

    return jsonify({
        "message": "Registration successful",
        "user_id": user.id
    }), 201


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request"}), 400

    email = data.get("email")
    password = data.get("password")

    if not isinstance(email, str) or not isinstance(password, str):
        return jsonify({"error": "Invalid credentials"}), 400

    if len(password) > 128:
        return jsonify({"error": "Invalid credentials"}), 401

    user = User.query.filter_by(
        email=email.strip().lower()
    ).first()

    if not user or not user.check_password(password):
        return jsonify({"error": "Invalid email or password"}), 401

    login_user(user, remember=data.get("remember") is True)

    return jsonify({
        "message": "Login successful",
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role
        }
    })


@auth_bp.post("/logout")
@login_required
def logout():
    logout_user()
    return jsonify({"message": "Logout successful"})


@auth_bp.get("/me")
@login_required
def profile():
    return jsonify({
        "id": current_user.id,
        "name": current_user.name,
        "email": current_user.email,
        "role": current_user.role
    })
