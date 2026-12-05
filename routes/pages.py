from flask import Blueprint, render_template, redirect, url_for, abort
from flask_login import current_user

pages_bp = Blueprint("pages", __name__)


@pages_bp.get("/")
def home():
    return render_template("index.html")


@pages_bp.get("/menu")
def menu():
    return render_template("menu.html")


@pages_bp.get("/about")
def about():
    return render_template("about.html")


@pages_bp.get("/contact")
def contact():
    return render_template("contact.html")


@pages_bp.get("/login")
def login():
    if current_user.is_authenticated:
        return redirect(url_for("pages.home"))

    return render_template("login.html")


@pages_bp.get("/signup")
def signup():
    if current_user.is_authenticated:
        return redirect(url_for("pages.home"))

    return render_template("signup.html")


@pages_bp.get("/cart")
def cart():
    return render_template("cart.html")


@pages_bp.get("/checkout")
def checkout():
    if not current_user.is_authenticated:
        return redirect(url_for("pages.login"))

    return render_template("checkout.html")


@pages_bp.get("/admin")
def admin():
    if not current_user.is_authenticated:
        return redirect(url_for("pages.login"))

    if current_user.role != "admin":
        abort(403)

    return render_template("admin.html")

@pages_bp.get("/reservations")
def reservations():
    if not current_user.is_authenticated:
        return redirect(url_for("pages.login"))

    return render_template("reservations.html")


@pages_bp.get("/feedback")
def feedback():
    if not current_user.is_authenticated:
        return redirect(url_for("pages.login"))

    return render_template("feedback.html")

@pages_bp.get("/orders")
def customer_orders():
    if not current_user.is_authenticated:
        return redirect(url_for("pages.login"))

    return render_template("orders.html")
