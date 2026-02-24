"""
Trust Score Service
-------------------
Purpose:
- Compute a trust score for a user based on contribution quality
- Simple, explainable, deterministic
- No ML, no external dependencies

Factors used:
1. Number of reviews written
2. Average rating consistency
3. Review approval ratio (optional)
"""

def calculate_trust_score(user_id, average_rating):
    if average_rating is None:
        return 0.0

    if 1.0 <= average_rating <= 5.0:
        return round((average_rating / 5) * 5, 1)

    return 0.0

    """
    Parameters
    ----------
    total_reviews : int
        Total number of reviews written by the user
    average_rating : float
        User's average rating across all reviews (1.0 to 5.0)
    approved_reviews : int, optional
        Number of reviews approved by admin (if moderation exists)

    Returns
    -------
    float
        Trust score between 0.0 and 5.0
    """

    if total_reviews <= 0:
        return 0.0

    score = 0.0

    # ---------------------------
    # Factor 1: Review Count
    # ---------------------------
    # Max contribution: 2.0
    score += min(2.0, total_reviews * 0.2)

    # ---------------------------
    # Factor 2: Rating Consistency
    # ---------------------------
    # Max contribution: 2.0
    if 1.0 <= average_rating <= 5.0:
        score += (average_rating / 5.0) * 2.0

    # ---------------------------
    # Factor 3: Approval Ratio
    # ---------------------------
    # Max contribution: 1.0
    if approved_reviews is not None and approved_reviews > 0:
        approval_ratio = approved_reviews / max(total_reviews, 1)
        score += min(1.0, approval_ratio)

    # ---------------------------
    # Final Clamp
    # ---------------------------
    return round(min(score, 5.0), 2)