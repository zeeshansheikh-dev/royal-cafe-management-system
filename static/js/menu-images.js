document.addEventListener("DOMContentLoaded", async () => {

    const grid = document.getElementById("menuGrid");

    if (!grid) return;

    try {

        const items = await apiRequest("/api/menu");

        const imageMap = new Map(
            items.map(item => [item.name, item.image])
        );

        function updateImages() {

            grid.querySelectorAll(".menu-card").forEach(card => {

                const title = card.querySelector("h2, h3, h4");
                const imageBox = card.querySelector(".food-image");

                if (!title || !imageBox) return;

                if (imageBox.dataset.imageLoaded) return;

                const name = title.textContent.trim();
                const imagePath = imageMap.get(name);

                if (!imagePath) return;

                if (!/^\/static\/images\/menu\/[a-z0-9-]+\.webp$/.test(imagePath)) {
                    return;
                }

                const image = document.createElement("img");

                image.src = imagePath;
                image.alt = name;
                image.loading = "lazy";
                image.decoding = "async";

                const placeholder = imageBox.textContent;

                imageBox.dataset.imageLoaded = "true";

                image.addEventListener("error", () => {
                    imageBox.textContent = placeholder || name;
                });

                imageBox.replaceChildren(image);
            });
        }

        const observer = new MutationObserver(updateImages);

        observer.observe(grid, {
            childList: true,
            subtree: true
        });

        updateImages();

    } catch (error) {

        console.error("Menu image integration:", error);

    }
});
