async function apiRequest(path, method = "GET", data = null) {
    const headers = {
        "Accept": "application/json"
    };

    if (!["GET", "HEAD"].includes(method)) {
        const csrfResponse = await fetch("/api/auth/csrf", {
            credentials: "same-origin"
        });

        if (!csrfResponse.ok) {
            throw new Error("Unable to initialize session");
        }

        const csrf = await csrfResponse.json();

        headers["X-CSRFToken"] = csrf.csrf_token;
        headers["Content-Type"] = "application/json";
    }

    const options = {
        method,
        headers,
        credentials: "same-origin"
    };

    if (data !== null) {
        options.body = JSON.stringify(data);
    }

    const response = await fetch(path, options);
    const result = await response.json();

    if (!response.ok) {
        throw new Error(result.error || "Request failed");
    }

    return result;
}
