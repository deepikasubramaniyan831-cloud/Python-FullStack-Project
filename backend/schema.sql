CREATE DATABASE IF NOT EXISTS mental_health CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE mental_health;

CREATE TABLE IF NOT EXISTS mood_logs (
  id INT AUTO_INCREMENT PRIMARY KEY,
  mood_key VARCHAR(32) NOT NULL,
  mood_score INT NOT NULL,
  notes TEXT,
  created_at DATETIME NOT NULL
);
