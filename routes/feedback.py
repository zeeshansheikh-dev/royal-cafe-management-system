from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from extensions import db
from models import Feedback
from routes.menu import admin_required

feedback_bp = Blueprint(
    "feedback", __name__, url_prefix="/api/feedback"
)


def serialize(feedback):
    return {
        "id": feedback.id,
        "user_id": feedback.user_id,
        "name": feedback.user.name,
        "rating": feedback.rating,
        "message": feedback.message,
        "created_at": feedback.created_at.isoformat()
    }


@feedback_bp.post("")
@login_required
def create_feedback():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request"}), 400

    rating = data.get("rating")
    message = data.get("message")

    if type(rating) is not int or not 1 <= rating <= 5:
        return jsonify({
            "error": "Rating must be between 1 and 5"
        }), 400

    if not isinstance(message, str) or not 5 <= len(message.strip()) <= 1000:
        return jsonify({"error": "Invalid feedback message"}), 400

    feedback = Feedback(
        user_id=current_user.id,
        rating=rating,
        message=message.strip()
    )

    db.session.add(feedback)
    db.session.commit()

    return jsonify({
        "message": "Feedback submitted successfully",
        "feedback": serialize(feedback)
    }), 201


@feedback_bp.get("")
@login_required
def get_feedback():
    feedback = Feedback.query.filter_by(
        user_id=current_user.id
    ).order_by(Feedback.id.desc()).all()

    return jsonify([serialize(f) for f in feedback])


@feedback_bp.get("/admin/all")
@admin_required
def admin_feedback():
    feedback = Feedback.query.order_by(
        Feedback.id.desc()
    ).all()

    return jsonify([serialize(f) for f in feedback])
