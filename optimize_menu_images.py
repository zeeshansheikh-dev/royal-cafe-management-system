from pathlib import Path
import re

from PIL import Image, ImageOps

from app import app
from extensions import db
from models import MenuItem


BASE = Path(__file__).resolve().parent

SOURCE = BASE / "static" / "images" / "originals"
OUTPUT = BASE / "static" / "images" / "menu"

OUTPUT.mkdir(parents=True, exist_ok=True)


def slugify(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


with app.app_context():

    updated = 0
    missing = 0

    items = MenuItem.query.filter_by(
        is_available=True
    ).all()

    for item in items:

        filename = slugify(item.name)

        source = SOURCE / f"{filename}.jpg"
        destination = OUTPUT / f"{filename}.webp"

        if not source.exists():

            print(f"MISSING: {item.name}")

            missing += 1
            continue

        try:

            with Image.open(source) as image:

                image = ImageOps.exif_transpose(image)
                image = image.convert("RGB")

                image = ImageOps.fit(
                    image,
                    (800, 600),
                    method=Image.Resampling.LANCZOS
                )

                image.save(
                    destination,
                    "WEBP",
                    quality=82,
                    method=6
                )

            item.image = (
                f"/static/images/menu/{filename}.webp"
            )

            updated += 1

            size = destination.stat().st_size / 1024

            print(
                f"UPDATED: {item.name} ({size:.1f} KB)"
            )

        except Exception as error:

            print(f"ERROR: {item.name}: {error}")

    db.session.commit()

    print("\nIMAGE OPTIMIZATION COMPLETED")
    print(f"Updated: {updated}")
    print(f"Missing: {missing}")
