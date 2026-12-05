from datetime import datetime, timedelta, timezone
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from extensions import db
from models import Reservation
from routes.menu import admin_required

reservations_bp = Blueprint(
    "reservations", __name__,
    url_prefix="/api/reservations"
)

IST = timezone(timedelta(hours=5, minutes=30))


def serialize(reservation):
    return {
        "id": reservation.id,
        "user_id": reservation.user_id,
        "name": reservation.user.name,
        "date": reservation.reservation_date.isoformat(),
        "time": reservation.reservation_time.strftime("%H:%M"),
        "guests": reservation.guests,
        "special_request": reservation.special_request,
        "status": reservation.status
    }


@reservations_bp.post("")
@login_required
def create_reservation():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request"}), 400

    try:
        booking = datetime.strptime(
            f"{data['date']} {data['time']}",
            "%Y-%m-%d %H:%M"
        ).replace(tzinfo=IST)
    except (KeyError, ValueError, TypeError):
        return jsonify({"error": "Invalid date or time"}), 400

    if booking <= datetime.now(IST):
        return jsonify({
            "error": "Reservation must be in the future"
        }), 400

    guests = data.get("guests")

    if type(guests) is not int or not 1 <= guests <= 12:
        return jsonify({
            "error": "Guest count must be between 1 and 12"
        }), 400

    special_request = data.get("special_request", "")

    if not isinstance(special_request, str) or len(special_request) > 500:
        return jsonify({"error": "Invalid special request"}), 400

    reservation = Reservation(
        user_id=current_user.id,
        reservation_date=booking.date(),
        reservation_time=booking.time(),
        guests=guests,
        special_request=special_request.strip(),
        status="pending"
    )

    db.session.add(reservation)
    db.session.commit()

    return jsonify({
        "message": "Reservation submitted successfully",
        "reservation": serialize(reservation)
    }), 201


@reservations_bp.get("")
@login_required
def get_reservations():
    reservations = Reservation.query.filter_by(
        user_id=current_user.id
    ).order_by(Reservation.id.desc()).all()

    return jsonify([serialize(r) for r in reservations])


@reservations_bp.get("/admin/all")
@admin_required
def admin_reservations():
    reservations = Reservation.query.order_by(
        Reservation.id.desc()
    ).all()

    return jsonify([serialize(r) for r in reservations])


@reservations_bp.patch("/<int:reservation_id>/status")
@login_required
def update_status(reservation_id):
    reservation = db.session.get(
        Reservation, reservation_id
    )

    if not reservation:
        return jsonify({"error": "Reservation not found"}), 404

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request"}), 400

    status = data.get("status")

    if current_user.role != "admin":
        if reservation.user_id != current_user.id:
            return jsonify({"error": "Access denied"}), 403

        if status != "cancelled":
            return jsonify({"error": "Access denied"}), 403

    transitions = {
        "pending": ["confirmed", "cancelled"],
        "confirmed": ["completed", "cancelled"],
        "completed": [],
        "cancelled": []
    }

    if status not in transitions.get(reservation.status, []):
        return jsonify({
            "error": "Invalid status transition"
        }), 400

    reservation.status = status
    db.session.commit()

    return jsonify({
        "message": "Reservation status updated",
        "reservation": serialize(reservation)
    })
