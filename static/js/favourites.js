

document.addEventListener("DOMContentLoaded", () => {

    document.body.addEventListener("click", async (event) => {

        const btn = event.target.closest(".favourite-btn");
        if (!btn) return;

        const restaurantId = btn.dataset.restaurantId;
        if (!restaurantId) return;

        // Optimistic UI toggle
        btn.classList.toggle("active");
        btn.innerText = btn.classList.contains("active")
            ? "★ Favourite"
            : "☆ Add to favourites";

        try {
            const response = await fetch("/api/favourite", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    restaurant_id: restaurantId
                })
            });

            if (!response.ok) {
                throw new Error("Request failed");
            }

            const result = await response.json();

            // Sync UI with backend response
            if (result.status === "added") {
                btn.classList.add("active");
                btn.innerText = "★ Favourite";
            } else if (result.status === "removed") {
                btn.classList.remove("active");
                btn.innerText = "☆ Add to favourites";
            }

        } catch (error) {
            // Revert UI on error
            btn.classList.toggle("active");
            btn.innerText = btn.classList.contains("active")
                ? "★ Favourite"
                : "☆ Add to favourites";

            alert("Could not update favourites. Please try again.");
        }
    });

});