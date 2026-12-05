document.addEventListener("DOMContentLoaded", () => {

    const container = document.getElementById("adminOrdersList");
    const status = document.getElementById("orderManagementStatus");
    const search = document.getElementById("orderSearch");
    const filter = document.getElementById("orderFilter");
    const refresh = document.getElementById("refreshOrders");

    let orders = [];

    const transitions = {
        pending: ["confirmed", "cancelled"],
        confirmed: ["preparing", "cancelled"],
        preparing: ["ready", "cancelled"],
        ready: ["out_for_delivery"],
        out_for_delivery: ["delivered"],
        delivered: [],
        cancelled: []
    };

    const money = value => new Intl.NumberFormat("en-IN", {
        style: "currency",
        currency: "INR"
    }).format(Number(value));

    const formatStatus = value =>
        String(value).replaceAll("_", " ");

    function showStatus(message, success) {
        status.textContent = message;
        status.style.color = success ? "#86efac" : "#ff7777";
    }

    function paragraph(parent, text) {
        const p = document.createElement("p");
        p.textContent = text;
        parent.appendChild(p);
    }

    function renderOrders() {

        container.replaceChildren();

        const query = search.value.trim().replace(/^#/, "");

        const filtered = orders.filter(order => {

            const matchesSearch =
                !query || String(order.id).includes(query);

            const matchesStatus =
                filter.value === "all" ||
                order.status === filter.value;

            return matchesSearch && matchesStatus;
        });

        if (!filtered.length) {
            container.textContent = "No matching orders found.";
            return;
        }

        filtered.forEach(order => {

            const card = document.createElement("article");
            card.className = "order-card";

            const header = document.createElement("div");
            header.className = "order-card-header";

            const title = document.createElement("h3");
            title.textContent = "Order #" + order.id;

            const badge = document.createElement("span");
            badge.className = "status status-" + order.status;
            badge.textContent = formatStatus(order.status);

            header.append(title, badge);
            card.appendChild(header);

            paragraph(card, "Customer ID: " + order.user_id);

            paragraph(card, "Delivery Address: " +
                order.delivery_address);

            paragraph(card, "Payment Method: " +
                order.payment_method);

            paragraph(card, "Payment Status: " +
                order.payment_status);

            paragraph(card, "Created: " + order.created_at);

            const items = document.createElement("div");
            items.className = "order-items";

            order.items.forEach(item => {

                const row = document.createElement("div");
                row.className = "order-item-row";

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
            total.className = "order-total";
            total.textContent = "Total: " + money(order.total);

            card.appendChild(total);

            const allowed = transitions[order.status] || [];

            if (allowed.length) {

                const controls = document.createElement("div");
                controls.className = "order-controls";

                const select = document.createElement("select");
                select.setAttribute("aria-label", "New order status");

                const placeholder = document.createElement("option");
                placeholder.value = "";
                placeholder.textContent = "Select new status";
                select.appendChild(placeholder);

                allowed.forEach(value => {

                    const option = document.createElement("option");
                    option.value = value;
                    option.textContent = formatStatus(value);

                    select.appendChild(option);
                });

                const button = document.createElement("button");
                button.className = "gold-button";
                button.textContent = "Update Status";

                button.addEventListener("click", async () => {

                    if (!select.value) {
                        showStatus("Select a new status first.", false);
                        return;
                    }

                    if (select.value === "cancelled" &&
                        !confirm("Cancel this order?")) {
                        return;
                    }

                    button.disabled = true;
                    select.disabled = true;

                    try {

                        await apiRequest(
                            "/api/orders/" + order.id + "/status",
                            "PATCH",
                            {status: select.value}
                        );

                        showStatus(
                            "Order #" + order.id +
                            " updated successfully.",
                            true
                        );

                        await loadOrders();

                        document.getElementById("refreshButton").click();

                    } catch (error) {

                        showStatus(error.message, false);

                    } finally {

                        button.disabled = false;
                        select.disabled = false;
                    }
                });

                controls.append(select, button);
                card.appendChild(controls);

            } else {

                paragraph(card, "No further status changes allowed.");
            }

            container.appendChild(card);
        });
    }

    async function loadOrders() {

        refresh.disabled = true;

        try {

            orders = await apiRequest("/api/orders/admin/all");

            renderOrders();

        } catch (error) {

            showStatus(error.message, false);

        } finally {

            refresh.disabled = false;
        }
    }

    search.addEventListener("input", renderOrders);
    filter.addEventListener("change", renderOrders);
    refresh.addEventListener("click", loadOrders);

    loadOrders();
});
