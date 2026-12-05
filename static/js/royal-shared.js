document.addEventListener("DOMContentLoaded", () => {

    const toggle =
        document.getElementById("mobileNavToggle");

    const links =
        document.getElementById("royalNavLinks");

    const logout =
        document.getElementById("universalLogout");

    if (toggle && links) {

        toggle.addEventListener("click", () => {

            const opened = links.classList.toggle("open");

            toggle.setAttribute(
                "aria-expanded",
                String(opened)
            );
        });
    }

    function updateCartCount() {

        const count = document.getElementById("cartCount");

        if (!count) return;

        try {

            const cart = JSON.parse(
                localStorage.getItem("royal_cart_v2") || "[]"
            );

            const total = Array.isArray(cart)
                ? cart.reduce((sum, item) => {

                    const quantity = item?.quantity;

                    return sum + (
                        Number.isInteger(quantity) &&
                        quantity > 0 &&
                        quantity <= 20
                            ? quantity
                            : 0
                    );

                }, 0)
                : 0;

            count.textContent = total;

        } catch {

            count.textContent = "0";
        }
    }

    if (logout) {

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
    }

    document.querySelectorAll(
        ".royal-footer-year"
    ).forEach(element => {

        element.textContent = new Date().getFullYear();
    });

    updateCartCount();

    window.addEventListener("storage", updateCartCount);
    window.addEventListener("pageshow", updateCartCount);

    document.addEventListener("click", () => {
        setTimeout(updateCartCount, 0);
    });
});
