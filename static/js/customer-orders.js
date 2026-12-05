document.addEventListener("DOMContentLoaded", () => {

    const container =
        document.getElementById("customerOrdersList");

    const status =
        document.getElementById("customerOrdersStatus");

    const filter =
        document.getElementById("customerOrderFilter");

    const refresh =
        document.getElementById("refreshCustomerOrders");

    let orders = [];

    const stages = [
        ["pending", "Placed"],
        ["confirmed", "Confirmed"],
        ["preparing", "Preparing"],
        ["ready", "Ready"],
        ["out_for_delivery", "On the Way"],
        ["delivered", "Delivered"]
    ];

    const money = value => new Intl.NumberFormat("en-IN", {
        style: "currency",
        currency: "INR"
    }).format(Number(value));

    function paragraph(parent, text) {
        const p = document.createElement("p");
        p.textContent = text;
        parent.appendChild(p);
    }

    function formatDate(value) {

        if (!value) return "Unavailable";

        const date = new Date(value);

        if (Number.isNaN(date.getTime())) {
            return String(value);
        }

        return date.toLocaleString("en-IN", {
            day: "numeric",
            month: "short",
            year: "numeric",
            hour: "numeric",
            minute: "2-digit"
        });
    }

    function createTimeline(orderStatus) {

        const timeline = document.createElement("div");
        timeline.className = "order-timeline";

        const currentIndex = stages.findIndex(
            stage => stage[0] === orderStatus
        );

        stages.forEach((stage, index) => {

            const step = document.createElement("div");
            step.className = "timeline-step";

            if (index <= currentIndex) {
                step.classList.add("active");
            }

            if (index < currentIndex) {
                step.classList.add("finished");
            }

            const circle = document.createElement("div");
            circle.className = "timeline-circle";

            circle.textContent =
                index <= currentIndex
                ? "\u2713"
                : index + 1;

            const label = document.createElement("span");
            label.textContent = stage[1];

            step.append(circle, label);
            timeline.appendChild(step);
        });

        return timeline;
    }

    function renderOrders() {

        container.replaceChildren();

        const filtered = orders.filter(order => {

            if (filter.value === "all") {
                return true;
            }

            if (filter.value === "active") {
                return !["delivered", "cancelled"]
                    .includes(order.status);
            }

            return order.status === filter.value;
        });

        if (!filtered.length) {

            paragraph(container, "No matching orders found.");

            const link = document.createElement("a");
            link.href = "/menu";
            link.className = "gold-link";
            link.textContent = "Explore Our Menu";

            container.appendChild(link);
            return;
        }

        filtered.forEach(order => {

            const card = document.createElement("article");
            card.className = "customer-order-card";

            const header = document.createElement("div");
            header.className = "customer-order-header";

            const title = document.createElement("h2");
            title.textContent = "Order #" + order.id;

            const badge = document.createElement("span");

            badge.className =
                "order-badge " + order.status;

            badge.textContent =
                order.status.replaceAll("_", " ");

            header.append(title, badge);
            card.appendChild(header);

            paragraph(
                card,
                "Placed on: " + formatDate(order.created_at)
            );

            if (order.status === "cancelled") {

                const message = document.createElement("p");

                message.className = "cancelled-message";
                message.textContent = "This order was cancelled.";

                card.appendChild(message);

            } else {

                card.appendChild(
                    createTimeline(order.status)
                );
            }

            const items = document.createElement("div");
            items.className = "customer-order-items";

            order.items.forEach(item => {

                const row = document.createElement("div");
                row.className = "customer-order-item";

                const name = document.createElement("span");

                name.textContent =
                    item.quantity + " x " + item.name;

                const price = document.createElement("span");
                price.textContent = money(item.subtotal);

                row.append(name, price);
                items.appendChild(row);
            });

            card.appendChild(items);

            const total = document.createElement("div");
            total.className = "customer-order-total";

            const totalLabel = document.createElement("span");
            totalLabel.textContent = "Order Total";

            const totalValue = document.createElement("span");
            totalValue.textContent = money(order.total);

            total.append(totalLabel, totalValue);
            card.appendChild(total);

            paragraph(
                card,
                "Payment Method: " +
                (order.payment_method === "COD"
                    ? "Cash on Delivery"
                    : order.payment_method)
            );

            paragraph(
                card,
                "Payment Status: " + order.payment_status
            );

            paragraph(
                card,
                "Delivery Address: " + order.delivery_address
            );

            container.appendChild(card);
        });
    }

    async function loadOrders() {

        refresh.disabled = true;
        status.textContent = "Loading your orders...";

        try {

            orders = await apiRequest("/api/orders");

            renderOrders();

            status.textContent =
                "Last updated: " +
                new Date().toLocaleTimeString("en-IN");

            status.style.color = "#86efac";

        } catch (error) {

            status.textContent = error.message;
            status.style.color = "#ff7777";

        } finally {

            refresh.disabled = false;
        }
    }

    filter.addEventListener("change", renderOrders);
    refresh.addEventListener("click", loadOrders);

    loadOrders();
});
