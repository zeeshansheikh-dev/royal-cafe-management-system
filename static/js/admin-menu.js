document.addEventListener("DOMContentLoaded", () => {

    const form = document.getElementById("menuForm");
    const table = document.getElementById("adminMenuTable");
    const status = document.getElementById("menuManagementStatus");
    const saveButton = document.getElementById("saveMenuItem");
    const cancelButton = document.getElementById("cancelEdit");

    let editingId = null;

    const money = value => new Intl.NumberFormat("en-IN", {
        style: "currency",
        currency: "INR"
    }).format(Number(value));

    function showStatus(message, success) {
        status.textContent = message;
        status.style.color = success ? "#86efac" : "#ff7777";
    }

    function resetForm() {
        form.reset();
        editingId = null;
        saveButton.textContent = "Add Menu Item";
        cancelButton.hidden = true;
    }

    function startEdit(item) {
        editingId = item.id;

        document.getElementById("itemName").value = item.name;
        document.getElementById("itemCategory").value = item.category;
        document.getElementById("itemPrice").value = item.price;

        document.getElementById("itemDescription").value =
            item.description || "";

        saveButton.textContent = "Update Menu Item";
        cancelButton.hidden = false;

        form.scrollIntoView({
            behavior: "smooth",
            block: "center"
        });

        document.getElementById("itemName").focus();
    }

    async function removeItem(item, button) {

        if (!confirm("Remove " + item.name + " from the menu?")) {
            return;
        }

        button.disabled = true;

        try {
            await apiRequest(
                "/api/menu/" + item.id,
                "DELETE"
            );

            if (editingId === item.id) {
                resetForm();
            }

            showStatus("Menu item removed successfully.", true);

            await loadMenu();

            document.getElementById("refreshButton").click();

        } catch (error) {
            showStatus(error.message, false);
            button.disabled = false;
        }
    }

    async function loadMenu() {

        try {
            const items = await apiRequest("/api/menu");

            table.replaceChildren();

            if (!items.length) {
                const row = document.createElement("tr");
                const cell = document.createElement("td");

                cell.colSpan = 5;
                cell.textContent = "No active menu items.";

                row.appendChild(cell);
                table.appendChild(row);

                return;
            }

            items.forEach(item => {

                const row = document.createElement("tr");

                [
                    "#" + item.id,
                    item.name,
                    item.category,
                    money(item.price)
                ].forEach(value => {
                    const cell = document.createElement("td");
                    cell.textContent = value;
                    row.appendChild(cell);
                });

                const actions = document.createElement("td");

                const edit = document.createElement("button");
                edit.type = "button";
                edit.className = "edit-button";
                edit.textContent = "Edit";

                edit.addEventListener("click", () => {
                    startEdit(item);
                });

                const remove = document.createElement("button");
                remove.type = "button";
                remove.className = "delete-button";
                remove.textContent = "Remove";

                remove.addEventListener("click", () => {
                    removeItem(item, remove);
                });

                actions.append(edit, remove);
                row.appendChild(actions);
                table.appendChild(row);
            });

        } catch (error) {
            showStatus(error.message, false);
        }
    }

    form.addEventListener("submit", async event => {

        event.preventDefault();

        const updating = editingId !== null;

        const data = {
            name: document.getElementById("itemName").value.trim(),
            category: document.getElementById("itemCategory").value.trim(),
            price: document.getElementById("itemPrice").value,
            description:
                document.getElementById("itemDescription").value.trim()
        };

        saveButton.disabled = true;
        cancelButton.disabled = true;

        try {

            await apiRequest(
                updating ? "/api/menu/" + editingId : "/api/menu",
                updating ? "PUT" : "POST",
                data
            );

            resetForm();

            showStatus(
                updating
                    ? "Menu item updated successfully."
                    : "Menu item added successfully.",
                true
            );

            await loadMenu();

            document.getElementById("refreshButton").click();

        } catch (error) {
            showStatus(error.message, false);
        } finally {
            saveButton.disabled = false;
            cancelButton.disabled = false;
        }
    });

    cancelButton.addEventListener("click", resetForm);

    loadMenu();
});
