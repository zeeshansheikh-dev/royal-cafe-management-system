document.addEventListener("DOMContentLoaded", async () => {

    const grid = document.getElementById("menuGrid");
    const filters = document.getElementById("categoryFilters");
    const search = document.getElementById("menuSearch");
    const status = document.getElementById("menuStatus");

    let menuItems = [];
    let selectedCategory = "all";
    let toastTimer;

    const CART_KEY = "royal_cart_v2";

    function getCart() {
        try {
            const cart = JSON.parse(
                localStorage.getItem(CART_KEY) || "[]"
            );

            return Array.isArray(cart) ? cart.filter(item =>
                item &&
                Number.isInteger(item.menu_item_id) &&
                Number.isInteger(item.quantity) &&
                item.quantity > 0 &&
                item.quantity <= 20
            ) : [];

        } catch {
            return [];
        }
    }

    function updateCartCount() {
        const count = getCart().reduce(
            (total, item) => total + item.quantity, 0
        );

        document.getElementById("cartCount").textContent = count;
    }

    function showToast(message) {
        const toast = document.getElementById("toast");

        toast.textContent = message;
        toast.style.display = "block";

        clearTimeout(toastTimer);

        toastTimer = setTimeout(() => {
            toast.style.display = "none";
        }, 2500);
    }

    function addToCart(item) {
        const cart = getCart();

        const existing = cart.find(
            entry => entry.menu_item_id === item.id
        );

        if (existing) {
            if (existing.quantity >= 20) {
                showToast("Maximum quantity reached");
                return;
            }

            existing.quantity += 1;

        } else {
            if (cart.length >= 50) {
                showToast("Cart item limit reached");
                return;
            }

            cart.push({
                menu_item_id: item.id,
                quantity: 1
            });
        }

        try {
            localStorage.setItem(
                CART_KEY, JSON.stringify(cart)
            );

            updateCartCount();
            showToast(item.name + " added to cart");

        } catch {
            showToast("Unable to save cart");
        }
    }

    function foodIcon(category) {
        const icons = {
            coffee: "\u2615",
            tea: "\uD83C\uDF75",
            burger: "\uD83C\uDF54",
            sandwich: "\uD83E\uDD6A",
            dessert: "\uD83C\uDF70",
            salad: "\uD83E\uDD57"
        };

        return icons[category] || "\uD83C\uDF7D";
    }

    function renderFilters() {
        filters.replaceChildren();

        const categories = [
            "all",
            ...new Set(menuItems.map(item => item.category))
        ];

        categories.forEach(category => {
            const button = document.createElement("button");

            button.className = "filter-button";
            button.textContent = category;

            button.classList.toggle(
                "active",
                selectedCategory === category
            );

            button.addEventListener("click", () => {
                selectedCategory = category;
                renderFilters();
                renderMenu();
            });

            filters.appendChild(button);
        });
    }

    function renderMenu() {
        grid.replaceChildren();

        const query = search.value.trim().toLowerCase();

        const filtered = menuItems.filter(item => {
            const matchesCategory =
                selectedCategory === "all" ||
                item.category === selectedCategory;

            const matchesSearch =
                item.name.toLowerCase().includes(query) ||
                (item.description || "").toLowerCase().includes(query);

            return matchesCategory && matchesSearch;
        });

        status.textContent = filtered.length
            ? filtered.length + " items available"
            : "No menu items found";

        filtered.forEach(item => {
            const card = document.createElement("article");
            card.className = "menu-card";

            const image = document.createElement("div");
            image.className = "food-image";
            image.textContent = foodIcon(item.category);

            const name = document.createElement("h2");
            name.textContent = item.name;

            const description = document.createElement("p");
            description.textContent = item.description || "";

            const price = document.createElement("div");
            price.className = "menu-price";

            price.textContent = new Intl.NumberFormat(
                "en-IN",
                {
                    style: "currency",
                    currency: "INR"
                }
            ).format(Number(item.price));

            const button = document.createElement("button");
            button.className = "add-button";
            button.textContent = "+ Add to Cart";

            button.addEventListener("click", () => {
                addToCart(item);
            });

            card.append(
                image, name, description, price, button
            );

            grid.appendChild(card);
        });
    }

    search.addEventListener("input", renderMenu);

    updateCartCount();

    try {
        menuItems = await apiRequest("/api/menu");

        const requestedCategory =
            new URLSearchParams(location.search).get("category");

        if (menuItems.some(
            item => item.category === requestedCategory
        )) {
            selectedCategory = requestedCategory;
        }

        renderFilters();
        renderMenu();

    } catch (error) {
        status.textContent =
            "Unable to load menu: " + error.message;
    }
});
