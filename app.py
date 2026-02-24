from flask import Flask, render_template, request, redirect, session, jsonify, url_for
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
import os
from config import DB_CONFIG
import mysql.connector

def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)
from services.trust_score import calculate_trust_score
from config import (
    DB_CONFIG,
    SECRET_KEY,
    ADMIN_EMAIL,
    ADMIN_PASSWORD,
    UPLOAD_RESTAURANTS,
    UPLOAD_REVIEWS
)

app = Flask(__name__)
app.secret_key = SECRET_KEY

# Ensure upload folders exist
os.makedirs(UPLOAD_RESTAURANTS, exist_ok=True)
os.makedirs(UPLOAD_REVIEWS, exist_ok=True)


# ---------------- DATABASE ----------------
def get_db():
    return mysql.connector.connect(**DB_CONFIG)


# ---------------- ROOT ----------------
@app.route("/")
def root():
    return redirect("/login")


# ---------------- AUTH ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        db = get_db()
        cur = db.cursor(dictionary=True)

        # ---------------- ADMIN LOGIN ----------------
        if email == ADMIN_EMAIL and password == ADMIN_PASSWORD:
            session.clear()
            session["admin"] = True
            return redirect("/admin/dashboard")

        # ---------------- USER LOGIN ----------------
        cur.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cur.fetchone()

        if user and check_password_hash(user["password"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["name"]

            # ✅ Mark user logged in
            cur.execute(
                "UPDATE users SET is_logged_in = 1 WHERE id = %s",
                (user["id"],)
            )
            db.commit()

            return redirect("/home")

        # Invalid credentials
        return render_template(
            "auth/login.html",
            error="Invalid email or password"
        )

    return render_template("auth/login.html")
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = generate_password_hash(request.form["password"])

        db = get_db()
        cur = db.cursor()
        cur.execute(
            "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)",
            (name, email, password)
        )
        db.commit()

        return redirect("/login")

    return render_template("auth/register.html")


@app.route("/logout")
def logout():
    if "user_id" in session:
        db = get_db()
        cur = db.cursor()
        cur.execute(
            "UPDATE users SET is_logged_in = 0 WHERE id = %s",
            (session["user_id"],)
        )
        db.commit()

    session.clear()
    return redirect("/login")

# ---------------- USER ----------------
@app.route("/home")
def home():
    if "user_id" not in session:
        return redirect("/login")

    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("""
        SELECT
    r.id,
    r.name,
    r.description,
    r.category,
    r.address,
    r.image,
    ROUND(AVG(rv.rating), 1) AS avg_rating
FROM restaurants r
        LEFT JOIN reviews rv ON r.id = rv.restaurant_id
        GROUP BY r.id
    """)

    restaurants_raw = cur.fetchall()

    restaurants = []

    for r in restaurants_raw:
        image=r.get("image")

        restaurants.append({
    "id": r["id"],
    "name": r["name"],
    "description": r["description"],
    "category": r["category"],
    "address": r["address"],
    "image": r["image"],   
    "avg_rating": round(float(r["avg_rating"]), 1) if r["avg_rating"] else 0
})

    cur.close()
    db.close()

    return render_template(
        "user/home.html",
        restaurants=restaurants,
        username=session["username"]
    )

cursor=None
conn=None
@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect("/login")

    user_id = session["user_id"]
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Total reviews
    cursor.execute("""
        SELECT COUNT(*) AS count 
        FROM reviews 
        WHERE user_id = %s
    """, (user_id,))
    total_reviews = cursor.fetchone()["count"]

    # Favourites
    cursor.execute("""
        SELECT COUNT(*) AS count 
        FROM favourites 
        WHERE user_id = %s
    """, (user_id,))
    favourites_count = cursor.fetchone()["count"]

    # Average rating
    cursor.execute("""
        SELECT AVG(rating) AS avg 
        FROM reviews 
        WHERE user_id = %s
    """, (user_id,))
    avg_rating = cursor.fetchone()["avg"]
    avg_rating = round(float(avg_rating or 0), 1)

    # TRUST SCORE
    trust_score = round(avg_rating * total_reviews, 1)

    # Recent reviews
    cursor.execute("""
        SELECT r.name, rv.rating
        FROM reviews rv
        JOIN restaurants r ON r.id = rv.restaurant_id
        WHERE rv.user_id = %s
        ORDER BY rv.created_at DESC
        LIMIT 3
    """, (user_id,))
    recent_reviews = cursor.fetchall()

    # Recent favourites
    cursor.execute("""
        SELECT r.name
        FROM favourites f
        JOIN restaurants r ON r.id = f.restaurant_id
        WHERE f.user_id = %s
        ORDER BY f.created_at DESC
        LIMIT 3
    """, (user_id,))
    recent_favourites = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        "user/dashboard.html",
        total_reviews=total_reviews,
        favourites_count=favourites_count,
        avg_rating=avg_rating,
        trust_score=trust_score,   
        recent_reviews=recent_reviews,
        recent_favourites=recent_favourites,
        username=session.get("username")
    )
@app.route("/my-ratings")
def my_ratings():
    if "user_id" not in session:
        return redirect("/login")

    user_id = session["user_id"]
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
    SELECT
    r.id,                     
    r.rating,
    r.comment,
    r.created_at,
    res.name AS restaurant_name
FROM reviews r
JOIN restaurants res ON r.restaurant_id = res.id
WHERE r.user_id = %s
ORDER BY r.created_at DESC
""", (user_id,))

    reviews = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        "user/my_ratings.html",
        reviews=reviews
    )


@app.route("/favourites")
def favourites():
    if "user_id" not in session:
        return redirect("/login")

    user_id = session["user_id"]
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT r.*
        FROM favourites f
        JOIN restaurants r ON r.id = f.restaurant_id
        WHERE f.user_id = %s
        ORDER BY f.created_at DESC
    """, (user_id,))

    restaurants = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        "user/favourites.html",
        restaurants=restaurants
    )


# ---------------- API (AJAX) ----------------
@app.route("/api/review", methods=["POST"])
def add_review():

    if "user_id" not in session:
        return jsonify({"status": "unauthorized"}), 401

    data = request.json
    restaurant_id = data["restaurant_id"]
    rating = data["rating"]
    comment = data.get("comment", "")

    db = get_db()
    cur = db.cursor()
    cur.execute(
        """
        INSERT INTO reviews (user_id, restaurant_id, rating, comment)
VALUES (%s, %s, %s, %s)
ON DUPLICATE KEY UPDATE
    rating = VALUES(rating),
    comment = VALUES(comment),
    created_at = CURRENT_TIMESTAMP
        """,
        (session["user_id"], restaurant_id, rating, comment)
    )
    db.commit()

    return jsonify({"status": "success"})

@app.route("/api/review/delete", methods=["POST"])
def delete_review():
    if "user_id" not in session:
        return jsonify({"status": "unauthorized"}), 401

    data = request.get_json()
    review_id = data["review_id"]
    user_id = session["user_id"]

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM reviews WHERE id = %s AND user_id = %s",
        (review_id, user_id)
    )

    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({"status": "success"})


@app.route("/api/favourite", methods=["POST"])
def toggle_favourite():
    if "user_id" not in session:
        return jsonify({"status": "unauthorized"}), 401

    restaurant_id = request.json["restaurant_id"]
    user_id = session["user_id"]

    db = get_db()
    cur = db.cursor()
    cur.execute(
        "SELECT id FROM favourites WHERE user_id=%s AND restaurant_id=%s",
        (user_id, restaurant_id)
    )

    if cur.fetchone():
        cur.execute(
            "DELETE FROM favourites WHERE user_id=%s AND restaurant_id=%s",
            (user_id, restaurant_id)
        )
        db.commit()
        return jsonify({"status": "removed"})

    cur.execute(
        "INSERT INTO favourites (user_id, restaurant_id) VALUES (%s, %s)",
        (user_id, restaurant_id)
    )
    db.commit()
    return jsonify({"status": "added"})


# ---------------- ADMIN ----------------
@app.route("/admin/dashboard")
def admin_dashboard():
    if not session.get("admin"):
        return redirect("/login")
    
    db = get_db()
    cursor = db.cursor(dictionary=True)

    #total restaurants
    cursor.execute("SELECT COUNT(*) AS count FROM restaurants")
    total_restaurants=cursor.fetchone()["count"]

    # Total reviews
    cursor.execute("SELECT COUNT(*) AS total_reviews FROM reviews")
    total_reviews = cursor.fetchone()["total_reviews"]

    # Total users
    cursor.execute("SELECT COUNT(*) AS total_users FROM users")
    total_users = cursor.fetchone()["total_users"]

    # Average rating
    cursor.execute("SELECT AVG(rating) AS avg_rating FROM reviews")
    avg_rating = cursor.fetchone()["avg_rating"]
    avg_rating = round(float(avg_rating or 0), 1)

    cursor.close()

    return render_template(
        "admin/admin_dashboard.html",
        total_restaurants=total_restaurants,
        total_reviews=total_reviews,
        total_users=total_users,
        avg_rating=avg_rating
    )


@app.route("/admin/manage-restaurants")
def manage_restaurants():
    if not session.get("admin"):
        return redirect("/login")

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT 
            r.id,
            r.name,
            r.category,
            r.address,
            IFNULL(AVG(rv.rating), 0) AS avg_rating
        FROM restaurants r
        LEFT JOIN reviews rv ON r.id = rv.restaurant_id
        GROUP BY r.id
        ORDER BY r.id DESC
    """)

    restaurants = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        "admin/manage_restaurants.html",
        restaurants=restaurants
    )

@app.route("/admin/add-restaurant", methods=["POST"])
def add_restaurant():
    if not session.get("admin"):
        return redirect("/login")

    name = request.form["name"]
    category = request.form["category"]
    description = request.form["description"]
    address = request.form["address"]
    image = request.files.get("image")

    filename = None
    if image and image.filename != "":
        filename = secure_filename(image.filename)
        image.save(os.path.join("static/uploads/restaurants", filename))

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO restaurants
        (name, category, description, address, image)
        VALUES (%s, %s, %s, %s, %s)
    """, (name, category, description, address, filename))

    conn.commit()
    cursor.close()
    conn.close()

    return redirect("/admin/manage-restaurants")

@app.route("/admin/delete-restaurant", methods=["POST"])
def delete_restaurant():
    if not session.get("admin"):
        return jsonify({"status": "unauthorized"}), 403

    data = request.get_json()
    restaurant_id = data.get("restaurant_id")

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM restaurants WHERE id = %s", (restaurant_id,))
    conn.commit()

    cursor.close()
    conn.close()

    return jsonify({"status": "success"})


@app.route("/admin/edit-restaurant/<int:restaurant_id>")
def edit_restaurant_page(restaurant_id):
    if not session.get("admin"):
        return redirect("/login")

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM restaurants WHERE id = %s", (restaurant_id,))
    restaurant = cursor.fetchone()

    cursor.close()
    conn.close()

    return render_template(
        "admin/edit_restaurant.html",
        restaurant=restaurant
    )


from werkzeug.utils import secure_filename
import os
@app.route("/admin/update-restaurant", methods=["POST"])
def update_restaurant():
    if not session.get("admin"):
        return redirect("/login")

    rid = request.form["id"]
    name = request.form["name"]
    category = request.form["category"]
    address = request.form["address"]
    image = request.files.get("image")
    
    conn = get_db_connection()
    cursor = conn.cursor()

    filename = None


    if image and image.filename != "":
        filename = secure_filename(image.filename)
        upload_path = os.path.join("static/uploads/restaurants", filename)
        image.save(upload_path)

        cursor.execute("""
            UPDATE restaurants
            SET name=%s, category=%s, address=%s, image=%s
            WHERE id=%s
        """, (name, category, address, filename, rid))

    else:
        cursor.execute("""
            UPDATE restaurants
            SET name=%s, category=%s, address=%s
            WHERE id=%s
        """, (name, category, address, rid))

    conn.commit()
    cursor.close()
    conn.close()

    return redirect("/admin/manage-restaurants")


@app.route("/admin/manage-reviews")
def manage_reviews():
    if not session.get("admin"):
        return redirect("/login")

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT r.id, u.name, res.name AS restaurant,
               r.rating, r.comment, r.created_at
        FROM reviews r
        JOIN users u ON r.user_id = u.id
        JOIN restaurants res ON r.restaurant_id = res.id
        ORDER BY r.created_at DESC
    """)

    reviews = cursor.fetchall()
    conn.close()

    return render_template("admin/manage_reviews.html", reviews=reviews)


@app.route("/admin/delete-review", methods=["POST"])
def admin_delete_review():
    if not session.get("admin"):
        return jsonify({"status": "unauthorized"}), 403

    data = request.get_json()
    review_id = data.get("review_id")

    if not review_id:
        return jsonify({"status": "error", "message": "Missing review ID"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM reviews WHERE id = %s", (review_id,))
    conn.commit()

    cursor.close()
    conn.close()

    return jsonify({"status": "success"})


@app.route("/admin/analytics")
def admin_analytics():
    db = get_db()
    cur = db.cursor(dictionary=True)

    cur.execute("SELECT COUNT(*) AS active_users FROM users WHERE is_logged_in = 1")
    active_users = cur.fetchone()["active_users"]

    cur.execute("SELECT COUNT(*) AS total_users FROM users")
    total_users = cur.fetchone()["total_users"]

    cur.execute("SELECT COUNT(*) AS total_reviews FROM reviews")
    total_reviews = cur.fetchone()["total_reviews"]

    cur.execute("SELECT AVG(rating) AS avg_rating FROM reviews")
    avg_rating = cur.fetchone()["avg_rating"] or 0

    return render_template(
        "admin/analytics.html",
        active_users=active_users,
        total_users=total_users,
        total_reviews=total_reviews,
        avg_rating=round(avg_rating, 1)
    )


@app.route("/api/weekly-stats")
def weekly_stats():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT 
            DATE(created_at) AS day,
            COUNT(*) AS total
        FROM reviews
        WHERE created_at IS NOT NULL
        GROUP BY DATE(created_at)
        ORDER BY DATE(created_at) DESC
        LIMIT 7
    """)
    rows = cursor.fetchall()

    labels = []
    values = []

    for r in reversed(rows):
        labels.append(r["day"].strftime("%a"))
        values.append(r["total"])

    # Quick stats
    cursor.execute("SELECT COUNT(*) AS total FROM restaurants")
    total_restaurants = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM reviews")
    total_reviews = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(DISTINCT user_id) AS total FROM reviews")
    active_users = cursor.fetchone()["total"]

    cursor.execute("SELECT ROUND(AVG(rating),1) AS avg FROM reviews")
    avg_rating = cursor.fetchone()["avg"] or 0

    conn.close()

    return jsonify({
        "labels": labels,
        "values": values,
        "total_restaurants": total_restaurants,
        "total_reviews": total_reviews,
        "active_users": active_users,
        "avg_rating": avg_rating
    })
@app.route("/api/quick-stats")
def quick_stats():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT COUNT(*) AS total FROM restaurants")
    total_restaurants = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM reviews")
    total_reviews = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(DISTINCT user_id) AS total FROM reviews")
    active_users = cursor.fetchone()["total"]

    cursor.execute("SELECT ROUND(AVG(rating),1) AS avg FROM reviews")
    avg_rating = cursor.fetchone()["avg"] or 0

    return {
        "total_restaurants": total_restaurants,
        "total_reviews": total_reviews,
        "active_users": active_users,
        "avg_rating": avg_rating
    }



# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)

