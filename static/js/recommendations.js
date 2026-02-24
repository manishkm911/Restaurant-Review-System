

document.addEventListener("DOMContentLoaded", () => {

    const cards = document.querySelectorAll(".restaurant-card");
    if (!cards.length) return;

    const scoredCards = [];

    cards.forEach(card => {
        let score = 0;

        /* -------------------------------
           SIGNAL 1: USER RATING
        -------------------------------- */
        const stars = card.querySelectorAll(".star.selected");
        score += stars.length * 2;

        /* -------------------------------
           SIGNAL 2: FAVOURITE
        -------------------------------- */
        const favBtn = card.querySelector(".favourite-btn");
        if (favBtn && favBtn.classList.contains("active")) {
            score += 5;
        }

        /* -------------------------------
           SIGNAL 3: AVERAGE RATING BADGE
        -------------------------------- */
        const avgBadge = card.querySelector(".avg-rating");
        if (avgBadge) {
            const avg = parseFloat(avgBadge.innerText);
            if (!isNaN(avg)) score += avg;
        }

        scoredCards.push({ card, score });
    });

    /* ---------------------------------
       SORT BY SCORE (DESC)
    --------------------------------- */
    scoredCards.sort((a, b) => b.score - a.score);

    /* ---------------------------------
       MARK TOP RECOMMENDATIONS
    --------------------------------- */
    scoredCards.slice(0, 3).forEach((item, index) => {
        item.card.classList.add("recommended");

        const badge = document.createElement("div");
        badge.className = "recommend-badge";
        badge.innerText =
            index === 0 ? "Recommended" : "Suggested";

        item.card.prepend(badge);
    });
});