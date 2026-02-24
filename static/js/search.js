
document.addEventListener("DOMContentLoaded", () => {

    const searchInput = document.getElementById("search");
    if (!searchInput) return;

    const cards = document.querySelectorAll(".restaurant-card");

    searchInput.addEventListener("input", () => {
        const query = searchInput.value.trim().toLowerCase();

        cards.forEach(card => {

            // Collect searchable text from card
            const name =
                card.querySelector("h3")?.innerText.toLowerCase() || "";

            const category =
                card.querySelector(".category")?.innerText.toLowerCase() || "";

            const description =
                card.querySelector(".description")?.innerText.toLowerCase() || "";

            const address =
                card.querySelector(".restaurant-address")?.innerText.toLowerCase() || "";

            const combinedText =
                `${name} ${category} ${description} ${address}`;

            // Match logic
            if (combinedText.includes(query)) {
                card.style.display = "";
            } else {
                card.style.display = "none";
            }
        });
    });

});