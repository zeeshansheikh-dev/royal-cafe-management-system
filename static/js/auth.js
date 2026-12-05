document.addEventListener("DOMContentLoaded", () => {

    localStorage.removeItem("users");
    localStorage.removeItem("currentUser");
    sessionStorage.removeItem("currentUser");

    document.querySelectorAll(".toggle-password").forEach(icon => {
        icon.addEventListener("click", () => {
            const input = icon.previousElementSibling;
            const hidden = input.type === "password";

            input.type = hidden ? "text" : "password";
            icon.classList.toggle("fa-eye", !hidden);
            icon.classList.toggle("fa-eye-slash", hidden);
        });
    });

    function showError(form, message) {
        form.querySelector(".error")?.remove();

        const error = document.createElement("div");
        error.className = "error";
        error.setAttribute("role", "alert");
        error.textContent = message;
        error.style.color = "#ff6b6b";
        error.style.marginBottom = "12px";

        form.prepend(error);
    }

    const loginForm = document.getElementById("loginForm");

    if (loginForm) {
        loginForm.addEventListener("submit", async event => {
            event.preventDefault();

            const button = loginForm.querySelector("button[type=submit]");
            button.disabled = true;
            button.textContent = "Logging in...";

            try {
                const result = await apiRequest(
                    "/api/auth/login",
                    "POST",
                    {
                        email: document.getElementById("email").value.trim(),
                        password: document.getElementById("password").value,
                        remember: document.getElementById("remember").checked
                    }
                );

                window.location.href =
                    result.user.role === "admin" ? "/admin" : "/";

            } catch (error) {
                showError(loginForm, error.message);
            } finally {
                button.disabled = false;
                button.textContent = "Login";
            }
        });
    }

    const signupForm = document.getElementById("signupForm");

    if (signupForm) {
        signupForm.addEventListener("submit", async event => {
            event.preventDefault();

            const password = document.getElementById("password").value;
            const confirm = document.getElementById("confirmPassword").value;

            if (password !== confirm) {
                showError(signupForm, "Passwords do not match");
                return;
            }

            if (password.length < 8) {
                showError(signupForm, "Use at least 8 characters");
                return;
            }

            const button = signupForm.querySelector("button[type=submit]");
            button.disabled = true;
            button.textContent = "Creating account...";

            try {
                await apiRequest(
                    "/api/auth/register",
                    "POST",
                    {
                        name: document.getElementById("name").value.trim(),
                        email: document.getElementById("email").value.trim(),
                        phone: document.getElementById("phone").value.trim(),
                        password
                    }
                );

                window.location.href = "/login?registered=1";

            } catch (error) {
                showError(signupForm, error.message);
            } finally {
                button.disabled = false;
                button.textContent = "Sign Up";
            }
        });
    }

    if (loginForm && new URLSearchParams(location.search).has("registered")) {
        const message = document.createElement("p");
        message.textContent = "Account created successfully. Please log in.";
        message.style.color = "#4ade80";
        loginForm.prepend(message);
    }
});
