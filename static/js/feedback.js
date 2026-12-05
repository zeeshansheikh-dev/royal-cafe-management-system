document.addEventListener("DOMContentLoaded", () => {

    const form = document.getElementById("feedbackForm");
    const stars = document.getElementById("ratingStars");
    const label = document.getElementById("ratingLabel");
    const status = document.getElementById("feedbackStatus");
    const history = document.getElementById("feedbackHistory");
    const submit = form.querySelector("button[type=submit]");

    let rating = 0;

    const labels = [
        "Select a rating",
        "Very Poor",
        "Poor",
        "Average",
        "Good",
        "Excellent"
    ];

    function renderStars() {
        stars.replaceChildren();

        for (let i = 1; i <= 5; i++) {
            const button = document.createElement("button");
            button.type = "button";
            button.textContent = "\u2605";
            button.setAttribute("aria-label", i + " stars");
            button.setAttribute("aria-pressed", String(i === rating));

            button.classList.toggle("selected", i <= rating);

            button.addEventListener("click", () => {
                rating = i;
                renderStars();
            });

            stars.appendChild(button);
        }

        label.textContent = labels[rating];
    }

    async function loadFeedback() {
        try {
            const items = await apiRequest("/api/feedback");

            history.replaceChildren();

            if (!items.length) {
                history.textContent = "No feedback submitted yet.";
                return;
            }

            items.forEach(item => {
                const card = document.createElement("article");
                card.className = "history-card";

                const score = document.createElement("h3");
                score.style.color = "#d4af37";
                score.textContent =
                    "\u2605".repeat(item.rating) +
                    "\u2606".repeat(5 - item.rating);

                const message = document.createElement("p");
                message.textContent = item.message;

                card.append(score, message);
                history.appendChild(card);
            });

        } catch (error) {
            history.textContent = error.message;
        }
    }

    form.addEventListener("submit", async event => {
        event.preventDefault();

        if (!rating) {
            status.textContent = "Please select a rating.";
            status.style.color = "#ff7777";
            return;
        }

        submit.disabled = true;

        try {
            await apiRequest("/api/feedback", "POST", {
                rating,
                message: document.getElementById("message").value.trim()
            });

            status.textContent = "Thank you for your feedback!";
            status.style.color = "#4ade80";

            form.reset();
            rating = 0;
            renderStars();

            await loadFeedback();

        } catch (error) {
            status.textContent = error.message;
            status.style.color = "#ff7777";
        } finally {
            submit.disabled = false;
        }
    });

    renderStars();
    loadFeedback();
});
