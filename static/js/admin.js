document.addEventListener("DOMContentLoaded", async () => {

    const statistics = document.getElementById("statistics");
    const status = document.getElementById("dashboardStatus");
    const orders = document.getElementById("ordersTable");
    const reservations = document.getElementById("reservationsTable");
    const refresh = document.getElementById("refreshButton");
    const logout = document.getElementById("logoutButton");

    const money = value => new Intl.NumberFormat("en-IN", {
        style: "currency",
        currency: "INR"
    }).format(Number(value));

    function addCard(label, value) {
        const card = document.createElement("article");
        card.className = "stat-card";

        const name = document.createElement("p");
        name.textContent = label;

        const number = document.createElement("h2");
        number.textContent = value;

        card.append(name, number);
        statistics.appendChild(card);
    }

    function addRow(table, values) {
        const row = document.createElement("tr");

        values.forEach((value, index) => {
            const cell = document.createElement("td");

            if (index === values.length - 1) {
                const badge = document.createElement("span");

                badge.className = "status status-" + value;
                badge.textContent = value;

                cell.appendChild(badge);
            } else {
                cell.textContent = value;
            }

            row.appendChild(cell);
        });

        table.appendChild(row);
    }

    function emptyRow(table, message, columns) {
        const row = document.createElement("tr");
        const cell = document.createElement("td");

        cell.colSpan = columns;
        cell.textContent = message;

        row.appendChild(cell);
        table.appendChild(row);
    }

    async function loadDashboard() {
        refresh.disabled = true;
        status.textContent = "Loading dashboard...";
        status.style.color = "#bcbcbc";

        try {
            const data = await apiRequest("/api/admin/dashboard");
            const stats = data.statistics;

            statistics.replaceChildren();
            orders.replaceChildren();
            reservations.replaceChildren();

            addCard("Total Order Value", money(stats.total_order_value));
            addCard("Paid Revenue", money(stats.total_revenue));
            addCard("Total Orders", stats.total_orders);
            addCard("Pending Orders", stats.pending_orders);
            addCard("Delivered Orders", stats.delivered_orders);
            addCard("Customers", stats.total_customers);
            addCard("Active Menu Items", stats.active_menu_items);
            addCard("Total Reservations", stats.total_reservations);
            addCard("Pending Reservations", stats.pending_reservations);
            addCard("Confirmed Reservations", stats.confirmed_reservations);
            addCard("Customer Feedback", stats.total_feedback);
            addCard("Average Rating", Number(stats.average_rating).toFixed(1) + " / 5");

            data.recent_orders.forEach(order => {
                addRow(orders, [
                    "#" + order.id,
                    order.customer,
                    money(order.total),
                    order.payment_method,
                    order.status
                ]);
            });

            if (!data.recent_orders.length) {
                emptyRow(orders, "No orders yet.", 5);
            }

            data.recent_reservations.forEach(item => {
                addRow(reservations, [
                    "#" + item.id,
                    item.customer,
                    item.date,
                    item.time,
                    item.guests,
                    item.status
                ]);
            });

            if (!data.recent_reservations.length) {
                emptyRow(reservations, "No reservations yet.", 6);
            }

            status.textContent =
                "Last updated: " + new Date().toLocaleString();

            status.style.color = "#86efac";

        } catch (error) {
            status.textContent = error.message;
            status.style.color = "#ff7777";
        } finally {
            refresh.disabled = false;
        }
    }

    refresh.addEventListener("click", loadDashboard);

    logout.addEventListener("click", async () => {
        logout.disabled = true;

        try {
            await apiRequest("/api/auth/logout", "POST");
            window.location.href = "/login";
        } catch (error) {
            alert(error.message);
            logout.disabled = false;
        }
    });

    try {
        const user = await apiRequest("/api/auth/me");

        if (user.role !== "admin") {
            window.location.href = "/";
            return;
        }

        document.getElementById("welcomeMessage").textContent =
            "Welcome, " + user.name;

        await loadDashboard();

    } catch (error) {
        status.textContent = error.message;
        status.style.color = "#ff7777";
    }
});
