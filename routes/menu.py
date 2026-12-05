from decimal import Decimal, InvalidOperation
from functools import wraps
from flask import Blueprint, request, jsonify
from flask_login import current_user, login_required
from extensions import db
from models import MenuItem

menu_bp = Blueprint("menu", __name__, url_prefix="/api/menu")


def admin_required(func):
    @wraps(func)
    @login_required
    def wrapper(*args, **kwargs):
        if current_user.role != "admin":
            return jsonify({"error": "Access denied"}), 403
        return func(*args, **kwargs)
    return wrapper


def serialize(item):
    return {
        "id": item.id,
        "name": item.name,
        "description": item.description,
        "category": item.category,
        "price": str(item.price),
        "image": item.image,
        "is_available": item.is_available,
        "is_special": item.is_special,
        "discount": str(item.discount)
    }


def validate(data):
    if not isinstance(data, dict):
        raise ValueError("Invalid request")

    name = data.get("name")
    category = data.get("category")

    if not isinstance(name, str) or not name.strip() or len(name) > 100:
        raise ValueError("Invalid item name")

    if not isinstance(category, str) or not category.strip() or len(category) > 50:
        raise ValueError("Invalid category")

    try:
        price = Decimal(str(data.get("price")))
        if not price.is_finite() or not 0 < price <= 99999999.99:
            raise ValueError("Invalid price")
        price = price.quantize(Decimal("0.01"))
        if price <= 0:
            raise ValueError("Invalid price")
    except (InvalidOperation, TypeError):
        raise ValueError("Invalid price")

    description = data.get("description", "")

    if not isinstance(description, str) or len(description) > 2000:
        raise ValueError("Invalid description")

    return {
        "name": name.strip(),
        "category": category.strip().lower(),
        "price": price,
        "description": description.strip()
    }


@menu_bp.get("")
def get_menu():
    query = MenuItem.query.filter_by(is_available=True)
    category = request.args.get("category")

    if category:
        query = query.filter_by(category=category.strip().lower())

    items = query.order_by(MenuItem.name).all()
    return jsonify([serialize(item) for item in items])


@menu_bp.get("/<int:item_id>")
def get_item(item_id):
    item = db.session.get(MenuItem, item_id)

    if not item or not item.is_available:
        return jsonify({"error": "Menu item not found"}), 404

    return jsonify(serialize(item))


@menu_bp.post("")
@admin_required
def create_item():
    try:
        data = validate(request.get_json(silent=True))
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    item = MenuItem(**data)
    db.session.add(item)
    db.session.commit()

    return jsonify(serialize(item)), 201


@menu_bp.put("/<int:item_id>")
@admin_required
def update_item(item_id):
    item = db.session.get(MenuItem, item_id)

    if not item:
        return jsonify({"error": "Menu item not found"}), 404

    try:
        data = validate(request.get_json(silent=True))
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    for key, value in data.items():
        setattr(item, key, value)

    db.session.commit()

    return jsonify(serialize(item))


@menu_bp.delete("/<int:item_id>")
@admin_required
def delete_item(item_id):
    item = db.session.get(MenuItem, item_id)

    if not item:
        return jsonify({"error": "Menu item not found"}), 404

    item.is_available = False
    db.session.commit()

    return jsonify({"message": "Menu item deactivated"})
