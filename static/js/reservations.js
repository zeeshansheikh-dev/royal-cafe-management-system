document.addEventListener("DOMContentLoaded", () => {

    const form = document.getElementById("reservationForm");
    const status = document.getElementById("reservationStatus");
    const history = document.getElementById("reservationHistory");
    const submit = form.querySelector("button[type=submit]");

    document.getElementById("date").min =
        new Intl.DateTimeFormat("en-CA", {
            timeZone: "Asia/Kolkata",
            year: "numeric",
            month: "2-digit",
            day: "2-digit"
        }).format(new Date());

    function showStatus(message, success) {
        status.textContent = message;
        status.style.color = success ? "#4ade80" : "#ff7777";
    }

    async function loadReservations() {
        try {
            const reservations = await apiRequest("/api/reservations");

            history.replaceChildren();

            if (!reservations.length) {
                history.textContent = "No reservations yet.";
                return;
            }

            reservations.forEach(item => {
                const card = document.createElement("article");
                card.className = "history-card";

                const title = document.createElement("h3");
                title.textContent = "Reservation #" + item.id;

                const details = document.createElement("p");
                details.textContent =
                    item.date + " | " + item.time +
                    " | " + item.guests + " guests";

                const state = document.createElement("p");
                state.className = "status-label";
                state.textContent = item.status;

                card.append(title, details, state);

                if (item.special_request) {
                    const request = document.createElement("p");
                    request.textContent = item.special_request;
                    card.appendChild(request);
                }

                if (["pending", "confirmed"].includes(item.status)) {
                    const cancel = document.createElement("button");
                    cancel.className = "remove-button";
                    cancel.textContent = "Cancel Reservation";

                    cancel.addEventListener("click", async () => {
                        if (!confirm("Cancel this reservation?")) return;

                        cancel.disabled = true;

                        try {
                            await apiRequest(
                                "/api/reservations/" + item.id + "/status",
                                "PATCH",
                                {status: "cancelled"}
                            );

                            await loadReservations();
                        } catch (error) {
                            showStatus(error.message, false);
                            cancel.disabled = false;
                        }
                    });

                    card.appendChild(cancel);
                }

                history.appendChild(card);
            });

        } catch (error) {
            history.textContent = error.message;
        }
    }

    form.addEventListener("submit", async event => {
        event.preventDefault();
        submit.disabled = true;

        try {
            await apiRequest("/api/reservations", "POST", {
                date: document.getElementById("date").value,
                time: document.getElementById("time").value,
                guests: Number(document.getElementById("guests").value),
                special_request:
                    document.getElementById("specialRequest").value
            });

            showStatus(
                "Reservation submitted! Awaiting confirmation.",
                true
            );

            form.reset();
            await loadReservations();

        } catch (error) {
            showStatus(error.message, false);
        } finally {
            submit.disabled = false;
        }
    });

    loadReservations();
});
