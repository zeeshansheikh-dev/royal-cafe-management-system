from decimal import Decimal
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from extensions import db
from models import Order, OrderItem, MenuItem
from routes.menu import admin_required

orders_bp = Blueprint(
    "orders", __name__, url_prefix="/api/orders"
)

TRANSITIONS = {
    "pending": ["confirmed", "cancelled"],
    "confirmed": ["preparing", "cancelled"],
    "preparing": ["ready", "cancelled"],
    "ready": ["out_for_delivery"],
    "out_for_delivery": ["delivered"],
    "delivered": [],
    "cancelled": []
}


def serialize_order(order):
    return {
        "id": order.id,
        "user_id": order.user_id,
        "total": str(order.total),
        "status": order.status,
        "payment_method": order.payment_method,
        "payment_status": order.payment_status,
        "delivery_address": order.delivery_address,
        "created_at": order.created_at.isoformat(),
        "items": [
            {
                "menu_item_id": item.menu_item_id,
                "name": item.menu_item.name,
                "quantity": item.quantity,
                "unit_price": str(item.unit_price),
                "subtotal": str(
                    item.unit_price * item.quantity
                )
            }
            for item in order.items
        ]
    }


@orders_bp.post("")
@login_required
def create_order():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request"}), 400

    items = data.get("items")
    address = data.get("delivery_address")
    payment = data.get("payment_method")

    if not isinstance(items, list) or not 1 <= len(items) <= 50:
        return jsonify({"error": "Invalid cart"}), 400

    if not isinstance(address, str) or not 10 <= len(address.strip()) <= 500:
        return jsonify({"error": "Invalid delivery address"}), 400

    if payment not in ("COD", "UPI"):
        return jsonify({"error": "Invalid payment method"}), 400

    quantities = {}

    for entry in items:
        if not isinstance(entry, dict):
            return jsonify({"error": "Invalid cart item"}), 400

        item_id = entry.get("menu_item_id")
        quantity = entry.get("quantity")

        if type(item_id) is not int or item_id <= 0:
            return jsonify({"error": "Invalid menu item ID"}), 400

        if type(quantity) is not int or not 1 <= quantity <= 20:
            return jsonify({"error": "Invalid quantity"}), 400

        quantities[item_id] = quantities.get(item_id, 0) + quantity

        if quantities[item_id] > 20:
            return jsonify({"error": "Quantity limit exceeded"}), 400

    total = Decimal("0.00")
    order_items = []

    for item_id, quantity in quantities.items():
        item = db.session.get(MenuItem, item_id)

        if not item or not item.is_available:
            return jsonify({
                "error": f"Menu item {item_id} is unavailable"
            }), 400

        unit_price = item.price

        total += unit_price * quantity

        order_items.append(
            OrderItem(
                menu_item_id=item.id,
                quantity=quantity,
                unit_price=unit_price
            )
        )

    if total > Decimal("99999999.99"):
        return jsonify({"error": "Order total exceeds limit"}), 400

    order = Order(
        user_id=current_user.id,
        total=total,
        status="pending",
        payment_method=payment,
        payment_status="pending",
        delivery_address=address.strip(),
        items=order_items
    )

    try:
        db.session.add(order)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return jsonify({
        "message": "Order placed successfully",
        "order": serialize_order(order)
    }), 201


@orders_bp.get("")
@login_required
def get_orders():
    orders = Order.query.filter_by(
        user_id=current_user.id
    ).order_by(Order.id.desc()).all()

    return jsonify([
        serialize_order(order) for order in orders
    ])


@orders_bp.get("/<int:order_id>")
@login_required
def get_order(order_id):
    order = db.session.get(Order, order_id)

    if not order:
        return jsonify({"error": "Order not found"}), 404

    if order.user_id != current_user.id and current_user.role != "admin":
        return jsonify({"error": "Access denied"}), 403

    return jsonify(serialize_order(order))


@orders_bp.get("/admin/all")
@admin_required
def admin_orders():
    orders = Order.query.order_by(Order.id.desc()).all()

    return jsonify([
        serialize_order(order) for order in orders
    ])


@orders_bp.patch("/<int:order_id>/status")
@admin_required
def update_status(order_id):
    order = db.session.get(Order, order_id)

    if not order:
        return jsonify({"error": "Order not found"}), 404

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request"}), 400

    new_status = data.get("status")

    if new_status not in TRANSITIONS.get(order.status, []):
        return jsonify({
            "error": "Invalid status transition",
            "current_status": order.status,
            "allowed": TRANSITIONS.get(order.status, [])
        }), 400

    order.status = new_status
    db.session.commit()

    return jsonify({
        "message": "Order status updated",
        "order": serialize_order(order)
    })
