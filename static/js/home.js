document.addEventListener("DOMContentLoaded", async () => {

    const grid = document.getElementById("featuredMenu");
    const status = document.getElementById("featuredStatus");

    

    const preferred = [
        "Cappuccino",
        "Royal Burger",
        "Blueberry Cheesecake"
    ];

    const money = value => new Intl.NumberFormat("en-IN", {
        style: "currency",
        currency: "INR"
    }).format(Number(value));

    function createCard(item) {

        const card = document.createElement("article");
        card.className = "featured-card";

        const imageBox = document.createElement("div");
        imageBox.className = "featured-image";
        imageBox.textContent = "\u2615";

        if (
            item.image &&
            /^\/static\/images\/menu\/[a-z0-9-]+\.webp$/.test(item.image)
        ) {

            const image = document.createElement("img");

            image.src = item.image;
            image.alt = item.name;
            image.loading = "lazy";
            image.decoding = "async";

            image.addEventListener("error", () => {
                imageBox.textContent = "\u2615";
            });

            imageBox.replaceChildren(image);
        }

        const content = document.createElement("div");
        content.className = "featured-content";

        const title = document.createElement("h3");
        title.textContent = item.name;

        const description = document.createElement("p");
        description.textContent = item.description || "";

        const price = document.createElement("div");
        price.className = "featured-price";
        price.textContent = money(item.price);

        content.append(title, description, price);

        card.append(imageBox, content);

        return card;
    }

    try {

        status.textContent = "Loading featured dishes...";

        const items = await apiRequest("/api/menu");

        const featured = preferred
            .map(name => items.find(item => item.name === name))
            .filter(Boolean);

        for (const item of items) {

            if (featured.length >= 3) break;

            if (!featured.some(existing => existing.id === item.id)) {
                featured.push(item);
            }
        }

        grid.replaceChildren();

        featured.forEach(item => {
            grid.appendChild(createCard(item));
        });

        status.textContent = featured.length
            ? ""
            : "Our menu is currently being updated.";

    } catch (error) {

        status.textContent =
            "Featured dishes are temporarily unavailable.";

        console.error(error);
    }
});

