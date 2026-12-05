document.addEventListener("DOMContentLoaded", async () => {
    const key = "royal_cart_v2";
    const form = document.getElementById("checkoutForm");
    const button = document.getElementById("placeOrder");
    const status = document.getElementById("checkoutStatus");
    const container = document.getElementById("checkoutItems");

    let cart = [];

    const money = value => new Intl.NumberFormat("en-IN", {
        style: "currency",
        currency: "INR"
    }).format(value);

    try {
        cart = JSON.parse(localStorage.getItem(key) || "[]");

        if (!Array.isArray(cart) || !cart.length) {
            window.location.href = "/cart";
            return;
        }

        const menu = await apiRequest("/api/menu");
        let total = 0;

        for (const entry of cart) {
            const item = menu.find(
                food => food.id === entry.menu_item_id
            );

            if (!item ||
                !Number.isInteger(entry.quantity) ||
                entry.quantity < 1 ||
                entry.quantity > 20) {
                throw new Error("Invalid cart. Return to your cart.");
            }

            const subtotal = Number(item.price) * entry.quantity;
            total += subtotal;

            const row = document.createElement("div");
            row.className = "summary-row";

            const name = document.createElement("span");
            name.textContent = item.name + " x " + entry.quantity;

            const price = document.createElement("span");
            price.textContent = money(subtotal);

            row.append(name, price);
            container.appendChild(row);
        }

        document.getElementById("checkoutTotal").textContent = money(total);
        button.disabled = false;

    } catch (error) {
        status.textContent = error.message;
        return;
    }

    form.addEventListener("submit", async event => {
        event.preventDefault();
        button.disabled = true;
        button.textContent = "Placing order...";

        try {
            const result = await apiRequest(
                "/api/orders",
                "POST",
                {
                    items: cart,
                    delivery_address: document.getElementById("address").value.trim(),
                    payment_method: document.getElementById("payment").value
                }
            );

            localStorage.removeItem(key);

            form.hidden = true;

            status.style.color = "#4ade80";
            status.textContent =
                "Order #" + result.order.id +
                " placed successfully! Total: " +
                money(Number(result.order.total));

            const link = document.createElement("a");
            link.href = "/menu";
            link.className = "gold-link";
            link.textContent = "Continue Shopping";

            status.after(link);

        } catch (error) {
            status.style.color = "#ff7777";
            status.textContent = error.message;
            button.disabled = false;
            button.textContent = "Place Order";
        }
    });
});
