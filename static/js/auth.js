

document.addEventListener("DOMContentLoaded", () => {

    const authForms = document.querySelectorAll("form");

    authForms.forEach(form => {
        form.addEventListener("submit", event => {

            const submitBtn = form.querySelector("button");
            if (!submitBtn) return;

            // Prevent double submit
            if (submitBtn.dataset.submitted === "true") {
                event.preventDefault();
                return;
            }

            // Basic validation
            const inputs = form.querySelectorAll("input[required]");
            for (let input of inputs) {
                if (!input.value.trim()) {
                    event.preventDefault();
                    showError(form, "Please fill all required fields.");
                    return;
                }
            }

            // Mark as submitted
            submitBtn.dataset.submitted = "true";
            submitBtn.disabled = true;
            submitBtn.innerText = "Please wait...";
        });
    });

});

/* ERROR DISPLAY*/

function showError(form, message) {
    let errorBox = form.querySelector(".auth-error");

    if (!errorBox) {
        errorBox = document.createElement("div");
        errorBox.className = "auth-error";
        errorBox.style.marginBottom = "10px";
        errorBox.style.color = "#fca5a5";
        errorBox.style.fontSize = "14px";
        errorBox.style.textAlign = "center";
        form.prepend(errorBox);
    }

    errorBox.innerText = message;
}