"""
Recommender Service
-------------------
Purpose:
- Rank restaurants for a user based on simple, explainable signals
- No ML, no external dependencies
- Safe for academic evaluation and demos

Signals used:
1. User favourites
2. User past ratings
3. Global average rating
"""

def recommend_restaurants(
    user_id: int,
    restaurants: list,
    user_reviews: list = None,
    user_favourites: list = None,
    limit: int = 5
):
    """
    Parameters
    ----------
    user_id : int
        Logged-in user ID
    restaurants : list of dict
        Each dict must contain:
        { id, avg_rating, category }
    user_reviews : list of dict
        { restaurant_id, rating }
    user_favourites : list of int
        Restaurant IDs favourited by user
    limit : int
        Number of recommendations to return

    Returns
    -------
    List of restaurant dicts sorted by relevance
    """

    if not restaurants:
        return []

    user_reviews = user_reviews or []
    user_favourites = set(user_favourites or [])

    # Build quick lookup for user ratings
    review_lookup = {
        r["restaurant_id"]: r["rating"]
        for r in user_reviews
    }

    scored = []

    for restaurant in restaurants:
        score = 0.0
        rid = restaurant["id"]

        # ---------------------------
        # Signal 1: Favourite boost
        # ---------------------------
        if rid in user_favourites:
            score += 5.0

        # ---------------------------
        # Signal 2: User rating history
        # ---------------------------
        if rid in review_lookup:
            score += review_lookup[rid] * 2.0

        # ---------------------------
        # Signal 3: Global rating
        # ---------------------------
        try:
            score += float(restaurant.get("avg_rating", 0))
        except (TypeError, ValueError):
            pass

        scored.append((score, restaurant))

    # Sort by score (descending)
    scored.sort(key=lambda x: x[0], reverse=True)

    # Return only restaurant dicts
    return [r for _, r in scored[:limit]]