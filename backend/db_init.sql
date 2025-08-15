


CREATE DATABASE IF NOT EXISTS flight_ai_game;
USE flight_ai_game;

CREATE TABLE users (
  id CHAR(36) PRIMARY KEY,
  display_name VARCHAR(80) NOT NULL UNIQUE,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE images (
  id CHAR(36) PRIMARY KEY,
  level ENUM('easy','medium','hard') NOT NULL,
  file_path VARCHAR(255) NOT NULL,
  original_prompt TEXT NOT NULL,
  negative_prompt TEXT,
  generator_model VARCHAR(80),
  seed INT,
  meta JSON,
  active TINYINT(1) DEFAULT 1,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE level_sessions (
  id CHAR(36) PRIMARY KEY,
  user_id CHAR(36) NOT NULL,
  level ENUM('easy','medium','hard') NOT NULL,
  state ENUM('active','completed','abandoned') NOT NULL DEFAULT 'active',
  image_count TINYINT NOT NULL DEFAULT 3,
  total_score DECIMAL(6,2),
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  completed_at DATETIME,
  CONSTRAINT fk_user FOREIGN KEY (user_id) REFERENCES users(id),
  UNIQUE KEY uniq_user_level (user_id, level)
);

CREATE TABLE level_session_images (
  id CHAR(36) PRIMARY KEY,
  level_session_id CHAR(36) NOT NULL,
  image_id CHAR(36) NOT NULL,
  position TINYINT NOT NULL,
  user_prompt TEXT,
  score DECIMAL(5,2),
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_sess FOREIGN KEY (level_session_id) REFERENCES level_sessions(id) ON DELETE CASCADE,
  CONSTRAINT fk_img FOREIGN KEY (image_id) REFERENCES images(id),
  UNIQUE KEY uniq_sess_pos (level_session_id, position)
);

CREATE INDEX idx_images_level_active ON images (level, active);
