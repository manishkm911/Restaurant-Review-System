

document.addEventListener("DOMContentLoaded", () => {

    document.querySelectorAll(".restaurant-card").forEach(card => {

        const stars = card.querySelectorAll(".star");
        const ratingText = card.querySelector(".rating-text");
        const submitBtn = card.querySelector(".review-submit-btn");
        const commentInput = card.querySelector(".review-comment");
        const restaurantId = card.dataset.restaurantId;

        if (!stars.length || !restaurantId) return;

        let selectedRating = 0;

        /* -------------------------------
           STAR HOVER & CLICK
        -------------------------------- */
        stars.forEach((star, index) => {

            star.addEventListener("mouseenter", () => {
                highlightStars(stars, index + 1);
            });

            star.addEventListener("mouseleave", () => {
                highlightStars(stars, selectedRating);
            });

            star.addEventListener("click", () => {
                selectedRating = index + 1;
                highlightStars(stars, selectedRating);

                if (ratingText) {
                    ratingText.innerText =
                        `You rated ${selectedRating} star${selectedRating > 1 ? "s" : ""}`;
                }
            });
        });

        /* -------------------------------
           SUBMIT REVIEW
        -------------------------------- */
        if (submitBtn) {
            submitBtn.addEventListener("click", async () => {

                if (selectedRating === 0) {
                    alert("Please select a rating first.");
                    return;
                }

                submitBtn.disabled = true;
                submitBtn.innerText = "Submitting...";

                const payload = {
                    restaurant_id: restaurantId,
                    rating: selectedRating,
                    comment: commentInput ? commentInput.value.trim() : ""
                };

                try {
                    const response = await fetch("/api/review", {
                        method: "POST",
                        headers: {
                            "Content-Type": "application/json"
                        },
                        body: JSON.stringify(payload)
                    });

                    if (!response.ok) {
                        throw new Error("Request failed");
                    }

                    const result = await response.json();

                    if (result.status === "success") {
                        if (ratingText) {
                            ratingText.innerText = "Review submitted ✔";
                        }

                        if (commentInput) {
                            commentInput.value = "";
                        }
                    } else {
                        throw new Error("Backend error");
                    }

                } catch (err) {
                    alert("Could not submit review. Please try again.");
                } finally {
                    submitBtn.disabled = false;
                    submitBtn.innerText = "Submit Review";
                }
            });
        }

    });
});

/* =====================================
   STAR HIGHLIGHT HELPER
===================================== */
function highlightStars(stars, count) {
    stars.forEach((star, idx) => {
        if (idx < count) {
            star.classList.add("selected");
        } else {
            star.classList.remove("selected");
        }
    });
}

function deleteReview(restaurantId) {
    if (!confirm("Are you sure you want to delete this review?")) return;

    fetch("/api/review/delete", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            restaurant_id: restaurantId
        })
    })
    .then(res => res.json())
    .then(data => {
        if (data.status === "deleted") {
            alert("Review deleted");
            location.reload();
        } else {
            alert("Failed to delete review");
        }
    });
}