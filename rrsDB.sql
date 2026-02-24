DROP DATABASE IF EXISTS restaurant_review_system;
CREATE DATABASE restaurant_review_system;
USE restaurant_review_system;

/*USERS TABLE*/
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    role ENUM('user','admin') DEFAULT 'user',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

/* USERS (ADMIN + SAMPLE USERS) */
INSERT INTO users (name, email, password, role) VALUES
('Admin', 'admin@restaurant.com', 'admin123', 'admin'),
('Manish', 'manish@test.com', 'dummy_hash', 'user'),
('Rahul', 'rahul@test.com', 'dummy_hash', 'user'),
('Anita', 'anita@test.com', 'dummy_hash', 'user');

/*RESTAURANTS TABLE*/
CREATE TABLE restaurants (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    category VARCHAR(50) NOT NULL,
    description TEXT NOT NULL,
    address TEXT NOT NULL,
    avg_rating DECIMAL(2,1) DEFAULT 0.0,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

/* 10 RESTAURANTS */
INSERT INTO restaurants (name, category, description, address) VALUES
('Spicy Hut', 'Non-Veg', 'Authentic spicy Indian cuisine', 'Bengaluru, Karnataka'),
('Urban Cafe', 'Cafe', 'Modern cafe with continental dishes', 'Indiranagar, Bengaluru'),
('Green Bowl', 'Veg', 'Healthy vegetarian meals', 'Jayanagar, Bengaluru'),
('Tandoori Flames', 'Non-Veg', 'North Indian tandoori specials', 'BTM Layout, Bengaluru'),
('Ocean Grill', 'Seafood', 'Fresh seafood and grills', 'Whitefield, Bengaluru'),
('Pizza Plaza', 'Fast Food', 'Wood-fired pizzas', 'Koramangala, Bengaluru'),
('Sushi Zen', 'Asian', 'Authentic Japanese sushi', 'MG Road, Bengaluru'),
('Burger Point', 'Fast Food', 'Juicy burgers and fries', 'HSR Layout, Bengaluru'),
('Royal Thali', 'Veg', 'Traditional Indian thalis', 'Malleshwaram, Bengaluru'),
('Midnight Biryani', 'Non-Veg', 'Late night biryani delivery', 'Electronic City, Bengaluru');

/*REVIEWS TABLE*/
CREATE TABLE reviews (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    restaurant_id INT NOT NULL,
    rating INT NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comment TEXT,
    is_approved BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (restaurant_id) REFERENCES restaurants(id) ON DELETE CASCADE
);

/* SAMPLE REVIEWS */
INSERT INTO reviews (user_id, restaurant_id, rating, comment) VALUES
(2, 1, 5, 'Amazing food and great service'),
(3, 1, 4, 'Very tasty but slightly spicy'),
(2, 2, 4, 'Nice ambience and coffee'),
(4, 3, 5, 'Healthy and delicious meals'),
(3, 4, 4, 'Loved the tandoori items'),
(2, 6, 5, 'Best pizza in town'),
(4, 7, 5, 'Authentic sushi experience');

/*REVIEW IMAGES TABLE*/
CREATE TABLE review_images (
    id INT AUTO_INCREMENT PRIMARY KEY,
    review_id INT NOT NULL,
    image_path VARCHAR(255) NOT NULL,
    FOREIGN KEY (review_id) REFERENCES reviews(id) ON DELETE CASCADE
);

/* FAVOURITES TABLE*/
CREATE TABLE favourites (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    restaurant_id INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (restaurant_id) REFERENCES restaurants(id) ON DELETE CASCADE,
    UNIQUE (user_id, restaurant_id)
);

/* SAMPLE FAVOURITES */
INSERT INTO favourites (user_id, restaurant_id) VALUES
(2, 1),
(2, 6),
(3, 3),
(4, 7);

/*UPDATE AVERAGE RATINGS*/
UPDATE restaurants r
SET avg_rating = (
    SELECT ROUND(AVG(rv.rating), 1)
    FROM reviews rv
    WHERE rv.restaurant_id = r.id
);

use restaurant_review_system;
alter table reviews
add constraint unique_user_restaurant
unique (user_id, restaurant_id);

use restaurant_review_system;
alter table users
add column is_active TINYINT DEFAULT 0;