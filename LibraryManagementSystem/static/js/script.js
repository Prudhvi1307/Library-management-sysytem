/* =============================================================
   script.js
   Client-side behaviour for the Library Management System:
   - Bootstrap form validation
   - Delete confirmation modal wiring
   - Live table search filtering
   - Toast notifications for flash messages
   ============================================================= */

(function () {
    "use strict";

    // ---------------------------------------------------------
    // 1. Bootstrap-style form validation
    // ---------------------------------------------------------
    const forms = document.querySelectorAll(".needs-validation");
    forms.forEach((form) => {
        form.addEventListener("submit", function (event) {
            let valid = form.checkValidity();

            // Extra custom rule: available copies cannot exceed quantity
            const quantityInput = form.querySelector("#quantityInput");
            const availableInput = form.querySelector("#availableInput");
            if (quantityInput && availableInput) {
                const qty = parseInt(quantityInput.value || "0", 10);
                const avail = parseInt(availableInput.value || "0", 10);
                if (avail > qty || qty < 0 || avail < 0) {
                    availableInput.setCustomValidity("invalid");
                    valid = false;
                } else {
                    availableInput.setCustomValidity("");
                }
            }

            // Extra rule for issue form: due date must not be before issue date
            const issueDate = form.querySelector("#issueDate");
            const dueDate = form.querySelector("#dueDate");
            if (issueDate && dueDate && issueDate.value && dueDate.value) {
                if (dueDate.value < issueDate.value) {
                    dueDate.setCustomValidity("invalid");
                    valid = false;
                } else {
                    dueDate.setCustomValidity("");
                }
            }

            if (!valid) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add("was-validated");
        });
    });

    // Live-clear custom validity as the user edits available/quantity fields
    document.querySelectorAll("#availableInput, #quantityInput").forEach((input) => {
        input.addEventListener("input", function () {
            const form = input.closest("form");
            const quantityInput = form.querySelector("#quantityInput");
            const availableInput = form.querySelector("#availableInput");
            if (quantityInput && availableInput) {
                const qty = parseInt(quantityInput.value || "0", 10);
                const avail = parseInt(availableInput.value || "0", 10);
                availableInput.setCustomValidity(avail > qty || avail < 0 || qty < 0 ? "invalid" : "");
            }
        });
    });

    // ---------------------------------------------------------
    // 2. Delete confirmation modal (Books table)
    // ---------------------------------------------------------
    const deleteModal = document.getElementById("deleteModal");
    if (deleteModal) {
        deleteModal.addEventListener("show.bs.modal", function (event) {
            const button = event.relatedTarget;
            const bookId = button.getAttribute("data-book-id");
            const bookTitle = button.getAttribute("data-book-title");

            const titleSpan = deleteModal.querySelector("#deleteBookTitle");
            const deleteForm = deleteModal.querySelector("#deleteForm");

            titleSpan.textContent = bookTitle;
            deleteForm.action = "/books/delete/" + bookId;
        });
    }

    // ---------------------------------------------------------
    // 3. Live table search filtering (Books page)
    // ---------------------------------------------------------
    const tableSearchInput = document.getElementById("tableSearchInput");
    const booksTable = document.getElementById("booksTable");
    if (tableSearchInput && booksTable) {
        tableSearchInput.addEventListener("keyup", function () {
            const filter = tableSearchInput.value.toLowerCase();
            const rows = booksTable.querySelectorAll("tbody tr");
            rows.forEach((row) => {
                const text = row.textContent.toLowerCase();
                row.style.display = text.includes(filter) ? "" : "none";
            });
        });
    }

    // ---------------------------------------------------------
    // 4. Toast notifications - mirror Bootstrap alerts as toasts
    // ---------------------------------------------------------
    function showToast(message, type) {
        const container = document.getElementById("toastContainer");
        if (!container) return;

        const toastEl = document.createElement("div");
        toastEl.className = `toast align-items-center text-bg-${type} border-0`;
        toastEl.setAttribute("role", "alert");
        toastEl.innerHTML = `
            <div class="d-flex">
                <div class="toast-body">${message}</div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
            </div>`;
        container.appendChild(toastEl);

        const toast = new bootstrap.Toast(toastEl, { delay: 4000 });
        toast.show();

        toastEl.addEventListener("hidden.bs.toast", () => toastEl.remove());
    }

    // Convert existing flash alerts into toasts as well (extra visibility)
    document.addEventListener("DOMContentLoaded", function () {
        document.querySelectorAll(".alert[role='alert']").forEach((alertEl) => {
            const type = ["success", "danger", "warning", "info"].find((t) =>
                alertEl.classList.contains(`alert-${t}`)
            );
            if (type) {
                showToast(alertEl.textContent.trim(), type === "danger" ? "danger" : type);
            }
        });
    });

    // ---------------------------------------------------------
    // 5. Confirm before submitting a "Return Book" action
    // ---------------------------------------------------------
    document.querySelectorAll(".return-form").forEach((form) => {
        form.addEventListener("submit", function (event) {
            const confirmed = window.confirm("Mark this book as returned?");
            if (!confirmed) {
                event.preventDefault();
            }
        });
    });
})();
