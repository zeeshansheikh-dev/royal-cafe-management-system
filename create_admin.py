from getpass import getpass
from app import app
from extensions import db
from models import User


with app.app_context():
    email = input("Admin email: ").strip().lower()

    if not email or "@" not in email or len(email) > 150:
        print("Invalid email address.")
        raise SystemExit(1)

    if User.query.filter_by(email=email).first():
        print("Email already registered.")
        raise SystemExit(1)

    password = getpass("Admin password: ")
    confirm = getpass("Confirm password: ")

    if password != confirm:
        print("Passwords do not match.")
        raise SystemExit(1)

    if not 12 <= len(password) <= 128:
        print("Password must contain 12 to 128 characters.")
        raise SystemExit(1)

    admin = User(
        name="Royal Cafe Administrator",
        email=email,
        phone="0000000000",
        role="admin"
    )

    admin.set_password(password)

    db.session.add(admin)
    db.session.commit()

    print("Administrator created successfully.")
