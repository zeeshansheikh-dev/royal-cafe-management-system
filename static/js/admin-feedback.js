document.addEventListener("DOMContentLoaded", () => {

    const container =
        document.getElementById("adminFeedbackList");

    const statistics =
        document.getElementById("feedbackStatistics");

    const distribution =
        document.getElementById("ratingDistribution");

    const status =
        document.getElementById("feedbackManagementStatus");

    const search =
        document.getElementById("feedbackSearch");

    const filter =
        document.getElementById("feedbackFilter");

    const refresh =
        document.getElementById("refreshFeedback");

    let feedback = [];

    function showStatus(message, success) {
        status.textContent = message;
        status.style.color = success ? "#86efac" : "#ff7777";
    }

    function addCard(label, value) {

        const card = document.createElement("article");
        card.className = "stat-card";

        const title = document.createElement("p");
        title.textContent = label;

        const number = document.createElement("h2");
        number.textContent = value;

        card.append(title, number);
        statistics.appendChild(card);
    }

    function renderStatistics() {

        statistics.replaceChildren();

        const total = feedback.length;

        const average = total
            ? feedback.reduce(
                (sum, item) => sum + Number(item.rating), 0
              ) / total
            : 0;

        const positive = feedback.filter(
            item => Number(item.rating) >= 4
        ).length;

        const negative = feedback.filter(
            item => Number(item.rating) <= 2
        ).length;

        addCard("Total Reviews", total);

        addCard(
            "Average Rating",
            total ? average.toFixed(1) + " / 5" : "N/A"
        );

        addCard(
            "Positive Reviews",
            total
                ? ((positive / total) * 100).toFixed(0) + "%"
                : "N/A"
        );

        addCard("Negative Reviews", negative);
    }

    function renderDistribution() {

        distribution.replaceChildren();

        for (let rating = 5; rating >= 1; rating--) {

            const count = feedback.filter(
                item => Number(item.rating) === rating
            ).length;

            const percentage = feedback.length
                ? (count / feedback.length) * 100
                : 0;

            const row = document.createElement("div");
            row.className = "rating-row";

            const label = document.createElement("span");
            label.className = "rating-label";
            label.textContent = rating + " \u2605";

            const track = document.createElement("div");
            track.className = "rating-track";

            const fill = document.createElement("div");
            fill.className = "rating-fill";
            fill.style.width = percentage + "%";

            const number = document.createElement("span");
            number.textContent = count;

            track.appendChild(fill);
            row.append(label, track, number);

            distribution.appendChild(row);
        }
    }

    function renderFeedback() {

        container.replaceChildren();

        const query = search.value.trim().toLowerCase();

        const filtered = feedback.filter(item => {

            const matchesSearch =
                !query ||
                String(item.name || "")
                    .toLowerCase().includes(query) ||
                String(item.message || "")
                    .toLowerCase().includes(query);

            const matchesRating =
                filter.value === "all" ||
                Number(item.rating) === Number(filter.value);

            return matchesSearch && matchesRating;
        });

        if (!filtered.length) {

            container.textContent =
                "No matching customer feedback found.";

            return;
        }

        filtered.forEach(item => {

            const card = document.createElement("article");
            card.className = "order-card";

            const header = document.createElement("div");
            header.className = "order-card-header";

            const name = document.createElement("h3");
            name.textContent = item.name || "Customer";

            const stars = document.createElement("span");
            stars.className = "review-stars";

            const rating = Math.max(
                0, Math.min(5, Number(item.rating) || 0)
            );

            stars.textContent =
                "\u2605".repeat(rating) +
                "\u2606".repeat(5 - rating);

            stars.setAttribute(
                "aria-label", rating + " out of 5 stars"
            );

            header.append(name, stars);

            const message = document.createElement("p");
            message.className = "review-message";
            message.textContent = item.message;

            const date = document.createElement("p");
            date.className = "review-date";

            date.textContent =
                "Submitted: " +
                String(item.created_at || "")
                    .replace("T", " ").slice(0, 19);

            card.append(header, message, date);
            container.appendChild(card);
        });
    }

    async function loadFeedback() {

        refresh.disabled = true;

        try {

            feedback = await apiRequest(
                "/api/feedback/admin/all"
            );

            renderStatistics();
            renderDistribution();
            renderFeedback();

            showStatus("Feedback loaded successfully.", true);

        } catch (error) {

            showStatus(error.message, false);

        } finally {

            refresh.disabled = false;
        }
    }

    search.addEventListener("input", renderFeedback);

    filter.addEventListener("change", renderFeedback);

    refresh.addEventListener("click", loadFeedback);

    loadFeedback();
});
