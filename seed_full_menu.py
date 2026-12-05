from decimal import Decimal

from app import app
from extensions import db
from models import MenuItem


MENU = [
    ("Espresso", "Strong and aromatic coffee shot", "coffee", 99),
    ("Cappuccino", "Rich espresso with steamed milk foam", "coffee", 149),
    ("Cafe Latte", "Smooth espresso blended with steamed milk", "coffee", 159),
    ("Mocha", "Espresso with chocolate and creamy milk", "coffee", 179),

    ("Green Tea", "Refreshing green tea with antioxidants", "tea", 79),
    ("Masala Chai", "Traditional Indian tea with aromatic spices", "tea", 69),
    ("Lemon Tea", "Refreshing tea with a touch of lemon", "tea", 89),
    ("Ginger Tea", "Fresh ginger infused aromatic tea", "tea", 89),

    ("Royal Burger", "Juicy patty with fresh vegetables", "burger", 299),
    ("Crispy Chicken Burger", "Crispy chicken with lettuce and creamy sauce", "burger", 249),
    ("Classic Veg Burger", "Vegetable patty with fresh salad and sauce", "burger", 179),
    ("Double Cheese Burger", "Double patty with melted cheese", "burger", 329),

    ("Grilled Cheese Sandwich", "Golden toasted bread with melted cheese", "sandwich", 149),
    ("Chicken Club Sandwich", "Layered chicken sandwich with fresh vegetables", "sandwich", 229),
    ("Paneer Sandwich", "Spiced paneer with grilled bread", "sandwich", 189),
    ("Veg Club Sandwich", "Fresh vegetables in a toasted club sandwich", "sandwich", 169),

    ("Chocolate Brownie", "Rich chocolate brownie served fresh", "dessert", 129),
    ("Chocolate Lava Cake", "Warm chocolate cake with a molten centre", "dessert", 169),
    ("Blueberry Cheesecake", "Creamy cheesecake with blueberry topping", "dessert", 219),
    ("Vanilla Ice Cream", "Classic creamy vanilla ice cream", "dessert", 99),

    ("Chocolate Milkshake", "Creamy chocolate blended milkshake", "milkshake", 179),
    ("Oreo Milkshake", "Thick milkshake blended with Oreo cookies", "milkshake", 199),
    ("Strawberry Milkshake", "Creamy strawberry flavoured milkshake", "milkshake", 179),
    ("Vanilla Milkshake", "Classic vanilla blended milkshake", "milkshake", 159),
]


with app.app_context():

    added = 0
    skipped = 0
    restored = 0

    for name, description, category, price in MENU:

        existing = MenuItem.query.filter_by(
            name=name
        ).order_by(
            MenuItem.is_available.desc(),
            MenuItem.id.asc()
        ).first()

        if existing:

            if not existing.is_available:

                existing.is_available = True
                existing.price = Decimal(str(price))
                existing.description = description
                existing.category = category

                restored += 1

                print(f"RESTORED: {name}")

            else:

                skipped += 1

                print(f"SKIPPED: {name}")

            continue

        item = MenuItem(
            name=name,
            description=description,
            category=category,
            price=Decimal(str(price)),
            is_available=True,
            is_special=False,
            discount=Decimal("0.00")
        )

        db.session.add(item)

        added += 1

        print(f"ADDED: {name}")

    db.session.commit()

    total = MenuItem.query.filter_by(
        is_available=True
    ).count()

    print("\nMENU SEED COMPLETED")
    print(f"Added: {added}")
    print(f"Restored: {restored}")
    print(f"Skipped: {skipped}")
    print(f"Total active items: {total}")
