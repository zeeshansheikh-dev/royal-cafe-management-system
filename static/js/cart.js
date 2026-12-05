document.addEventListener("DOMContentLoaded", async () => {
    const key = "royal_cart_v2";
    const container = document.getElementById("cartItems");
    const status = document.getElementById("cartStatus");
    const checkout = document.getElementById("checkoutButton");

    let cart = [];
    let menu = [];

    const money = value => new Intl.NumberFormat("en-IN", {
        style: "currency",
        currency: "INR"
    }).format(value);

    try {
        const stored = JSON.parse(localStorage.getItem(key) || "[]");

        cart = Array.isArray(stored) ? stored.filter(item =>
            item &&
            Number.isInteger(item.menu_item_id) &&
            Number.isInteger(item.quantity) &&
            item.quantity >= 1 &&
            item.quantity <= 20
        ) : [];
    } catch {
        cart = [];
    }

    function save() {
        localStorage.setItem(key, JSON.stringify(cart));
        render();
    }

    function button(label, action, className = "") {
        const element = document.createElement("button");
        element.type = "button";
        element.textContent = label;
        element.className = className;
        element.addEventListener("click", action);
        return element;
    }

    function render() {
        container.replaceChildren();

        let total = 0;
        let unavailable = false;

        status.textContent = cart.length
            ? "Review your selected items"
            : "Your cart is empty";

        cart.forEach(entry => {
            const item = menu.find(
                food => food.id === entry.menu_item_id
            );

            const row = document.createElement("article");
            row.className = "cart-item";

            const details = document.createElement("div");

            const name = document.createElement("h3");
            name.textContent = item
                ? item.name
                : "Unavailable item";

            const price = document.createElement("p");
            price.textContent = item
                ? money(Number(item.price)) + " each"
                : "Please remove this item";

            details.append(name, price);

            const controls = document.createElement("div");
            controls.className = "quantity-controls";

            const quantity = document.createElement("span");
            quantity.textContent = entry.quantity;

            const minus = button("-", () => {
                if (entry.quantity > 1) {
                    entry.quantity--;
                    save();
                }
            });

            const plus = button("+", () => {
                if (entry.quantity < 20) {
                    entry.quantity++;
                    save();
                }
            });

            minus.disabled = entry.quantity <= 1;
            plus.disabled = entry.quantity >= 20 || !item;

            controls.append(minus, quantity, plus);

            const subtotal = document.createElement("strong");

            if (item) {
                const amount = Number(item.price) * entry.quantity;
                total += amount;
                subtotal.textContent = money(amount);
            } else {
                unavailable = true;
                subtotal.textContent = "Unavailable";
            }

            const remove = button("Remove", () => {
                cart = cart.filter(value => value !== entry);
                save();
            }, "remove-button");

            row.append(details, controls, subtotal, remove);
            container.appendChild(row);
        });

        document.getElementById("subtotal").textContent = money(total);
        document.getElementById("grandTotal").textContent = money(total);

        checkout.disabled = cart.length === 0 || unavailable;
    }

    checkout.addEventListener("click", () => {
        window.location.href = "/checkout";
    });

    try {
        menu = await apiRequest("/api/menu");
        render();
    } catch (error) {
        status.textContent = error.message;
    }
});
