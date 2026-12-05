from decimal import Decimal
from flask import Blueprint, jsonify
from sqlalchemy import func
from extensions import db
from models import User, MenuItem, Order, Reservation, Feedback
from routes.menu import admin_required

admin_bp = Blueprint(
    "admin", __name__, url_prefix="/api/admin"
)


@admin_bp.get("/dashboard")
@admin_required
def dashboard():

    total_customers = User.query.filter_by(
        role="customer"
    ).count()

    total_menu_items = MenuItem.query.filter_by(
        is_available=True
    ).count()

    total_orders = Order.query.count()

    pending_orders = Order.query.filter_by(
        status="pending"
    ).count()

    delivered_orders = Order.query.filter_by(
        status="delivered"
    ).count()

    total_order_value = db.session.query(
        func.sum(Order.total)
    ).filter(
        Order.status != "cancelled"
    ).scalar() or Decimal("0.00")

    total_revenue = db.session.query(
        func.sum(Order.total)
    ).filter(
        Order.payment_status == "paid",
        Order.status != "cancelled"
    ).scalar() or Decimal("0.00")

    total_reservations = Reservation.query.count()

    pending_reservations = Reservation.query.filter_by(
        status="pending"
    ).count()

    confirmed_reservations = Reservation.query.filter_by(
        status="confirmed"
    ).count()

    total_feedback = Feedback.query.count()

    average_rating = db.session.query(
        func.avg(Feedback.rating)
    ).scalar() or 0

    recent_orders = Order.query.order_by(
        Order.id.desc()
    ).limit(5).all()

    recent_reservations = Reservation.query.order_by(
        Reservation.id.desc()
    ).limit(5).all()

    return jsonify({
        "statistics": {
            "total_customers": total_customers,
            "active_menu_items": total_menu_items,
            "total_orders": total_orders,
            "pending_orders": pending_orders,
            "delivered_orders": delivered_orders,
            "total_order_value": str(total_order_value),
            "total_revenue": str(total_revenue),
            "total_reservations": total_reservations,
            "pending_reservations": pending_reservations,
            "confirmed_reservations": confirmed_reservations,
            "total_feedback": total_feedback,
            "average_rating": round(float(average_rating), 2)
        },
        "recent_orders": [
            {
                "id": order.id,
                "customer": order.user.name,
                "total": str(order.total),
                "status": order.status,
                "payment_method": order.payment_method
            }
            for order in recent_orders
        ],
        "recent_reservations": [
            {
                "id": reservation.id,
                "customer": reservation.user.name,
                "date": reservation.reservation_date.isoformat(),
                "time": reservation.reservation_time.strftime("%H:%M"),
                "guests": reservation.guests,
                "status": reservation.status
            }
            for reservation in recent_reservations
        ]
    })
