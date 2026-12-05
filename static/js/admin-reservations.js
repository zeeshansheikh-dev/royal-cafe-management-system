document.addEventListener("DOMContentLoaded", () => {

    const container =
        document.getElementById("adminReservationsList");

    const statistics =
        document.getElementById("reservationStatistics");

    const status =
        document.getElementById("reservationManagementStatus");

    const search =
        document.getElementById("reservationSearch");

    const filter =
        document.getElementById("reservationFilter");

    const refresh =
        document.getElementById("refreshReservations");

    let reservations = [];

    const transitions = {
        pending: ["confirmed", "cancelled"],
        confirmed: ["completed", "cancelled"],
        completed: [],
        cancelled: []
    };

    function showStatus(message, success) {
        status.textContent = message;
        status.style.color = success ? "#86efac" : "#ff7777";
    }

    function paragraph(parent, text) {
        const p = document.createElement("p");
        p.textContent = text;
        parent.appendChild(p);
    }

    function renderStatistics() {

        statistics.replaceChildren();

        const states = [
            "pending",
            "confirmed",
            "completed",
            "cancelled"
        ];

        states.forEach(state => {

            const card = document.createElement("article");
            card.className = "stat-card";

            const label = document.createElement("p");
            label.textContent =
                state.charAt(0).toUpperCase() + state.slice(1);

            const count = document.createElement("h2");

            count.textContent = reservations.filter(
                item => item.status === state
            ).length;

            card.append(label, count);
            statistics.appendChild(card);
        });
    }

    function renderReservations() {

        container.replaceChildren();

        const query = search.value.trim().toLowerCase();

        const filtered = reservations.filter(item => {

            const matchesSearch =
                !query ||
                String(item.id).includes(query.replace(/^#/, "")) ||
                String(item.name || "").toLowerCase().includes(query);

            const matchesStatus =
                filter.value === "all" ||
                item.status === filter.value;

            return matchesSearch && matchesStatus;
        });

        if (!filtered.length) {
            container.textContent = "No matching reservations found.";
            return;
        }

        filtered.forEach(item => {

            const card = document.createElement("article");
            card.className = "order-card";

            const header = document.createElement("div");
            header.className = "order-card-header";

            const title = document.createElement("h3");
            title.textContent = "Reservation #" + item.id;

            const badge = document.createElement("span");
            badge.className = "status status-" + item.status;
            badge.textContent = item.status;

            header.append(title, badge);
            card.appendChild(header);

            paragraph(card, "Customer: " + item.name);
            paragraph(card, "Customer ID: " + item.user_id);
            paragraph(card, "Reservation Date: " + item.date);
            paragraph(card, "Reservation Time: " + item.time);
            paragraph(card, "Number of Guests: " + item.guests);

            paragraph(
                card,
                "Special Request: " +
                (item.special_request || "None")
            );

            const allowed = transitions[item.status] || [];

            if (allowed.length) {

                const controls = document.createElement("div");
                controls.className = "order-controls";

                allowed.forEach(nextStatus => {

                    const button = document.createElement("button");

                    button.className =
                        nextStatus === "cancelled"
                        ? "delete-button"
                        : "gold-button";

                    const labels = {
                        confirmed: "Confirm Reservation",
                        completed: "Complete Reservation",
                        cancelled: "Cancel Reservation"
                    };

                    button.textContent = labels[nextStatus];

                    button.addEventListener("click", async () => {

                        if (nextStatus === "cancelled" &&
                            !confirm("Cancel this reservation?")) {
                            return;
                        }

                        const buttons =
                            controls.querySelectorAll("button");

                        buttons.forEach(b => b.disabled = true);

                        try {

                            await apiRequest(
                                "/api/reservations/" +
                                item.id + "/status",
                                "PATCH",
                                {status: nextStatus}
                            );

                            showStatus(
                                "Reservation #" + item.id +
                                " updated successfully.",
                                true
                            );

                            await loadReservations();

                            document.getElementById(
                                "refreshButton"
                            ).click();

                        } catch (error) {

                            showStatus(error.message, false);

                        } finally {

                            buttons.forEach(b => b.disabled = false);
                        }
                    });

                    controls.appendChild(button);
                });

                card.appendChild(controls);

            } else {

                paragraph(card, "No further status changes allowed.");
            }

            container.appendChild(card);
        });
    }

    async function loadReservations() {

        refresh.disabled = true;

        try {

            reservations = await apiRequest(
                "/api/reservations/admin/all"
            );

            renderStatistics();
            renderReservations();

        } catch (error) {

            showStatus(error.message, false);

        } finally {

            refresh.disabled = false;
        }
    }

    search.addEventListener("input", renderReservations);
    filter.addEventListener("change", renderReservations);
    refresh.addEventListener("click", loadReservations);

    loadReservations();
});
