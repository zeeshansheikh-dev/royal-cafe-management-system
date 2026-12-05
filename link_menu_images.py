import re
from pathlib import Path
from app import app
from extensions import db
from models import MenuItem

BASE = Path(__file__).resolve().parent

with app.app_context():
    updated = 0
    missing = 0

    for item in MenuItem.query.filter_by(is_available=True).all():
        slug = re.sub(r"[^a-z0-9]+", "-", item.name.lower()).strip("-")
        filename = f"{slug}.webp"
        image = BASE / "static" / "images" / "menu" / filename

        if image.is_file():
            item.image = f"/static/images/menu/{filename}"
            updated += 1
        else:
            missing += 1

    db.session.commit()

    print(f"Images linked: {updated}")
    print(f"Images missing: {missing}")