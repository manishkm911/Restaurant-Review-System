import os

# ---------------- BASE PATH ----------------
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# ---------------- FLASK ----------------
SECRET_KEY = "supersecretkey_change_only_if_required"

# ---------------- MYSQL DATABASE ----------------
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Manishkm.14",
    "database": "restaurant_review_system",
    "auth_plugin": "mysql_native_password"
}

# ---------------- ADMIN CREDENTIALS ----------------
# (Hard-coded for project/demo purpose)
ADMIN_EMAIL = "admin@restaurant.com"
ADMIN_PASSWORD = "admin123"

# ---------------- FILE UPLOAD PATHS ----------------
UPLOAD_RESTAURANTS = os.path.join(
    BASE_DIR, "static", "uploads", "restaurants"
)

UPLOAD_REVIEWS = os.path.join(
    BASE_DIR, "static", "uploads", "reviews"
)

# ---------------- ALLOWED IMAGE SETTINGS ----------------
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}
MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB

# ---------------- ENSURE DIRECTORIES EXIST ----------------
os.makedirs(UPLOAD_RESTAURANTS, exist_ok=True)
os.makedirs(UPLOAD_REVIEWS, exist_ok=True)