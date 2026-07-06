CREATE DATABASE IF NOT EXISTS bats_db DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE bats_db;

SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS operation_logs;
DROP TABLE IF EXISTS alerts;
DROP TABLE IF EXISTS training_qualities;
DROP TABLE IF EXISTS match_stats;
DROP TABLE IF EXISTS technical_stats;
DROP TABLE IF EXISTS matches;
DROP TABLE IF EXISTS fatigue_statuses;
DROP TABLE IF EXISTS physical_records;
DROP TABLE IF EXISTS physical_import_batches;
DROP TABLE IF EXISTS player_technical_levels;
DROP TABLE IF EXISTS technical_levels;
DROP TABLE IF EXISTS technical_items;
DROP TABLE IF EXISTS training_records;
DROP TABLE IF EXISTS training_plans;
DROP TABLE IF EXISTS training_cycles;
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS players;
DROP TABLE IF EXISTS teams;
SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE teams (
  id INT PRIMARY KEY AUTO_INCREMENT,
  name VARCHAR(80) NOT NULL UNIQUE,
  city VARCHAR(80),
  level VARCHAR(40) DEFAULT '校园',
  coach_name VARCHAR(80),
  status VARCHAR(20) DEFAULT '正常',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  remark VARCHAR(255)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE players (
  id INT PRIMARY KEY AUTO_INCREMENT,
  team_id INT NOT NULL,
  name VARCHAR(80) NOT NULL,
  number VARCHAR(20) NOT NULL,
  position VARCHAR(20) NOT NULL,
  height_cm INT,
  weight_kg DECIMAL(5,1),
  status VARCHAR(20) DEFAULT '正常',
  avatar VARCHAR(255),
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  remark VARCHAR(255),
  INDEX idx_players_team (team_id),
  INDEX idx_players_number (number),
  INDEX idx_players_status (status),
  CONSTRAINT fk_players_team FOREIGN KEY (team_id) REFERENCES teams(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE users (
  id INT PRIMARY KEY AUTO_INCREMENT,
  username VARCHAR(80) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  name VARCHAR(80) NOT NULL,
  role VARCHAR(20) NOT NULL,
  team_id INT,
  player_id INT,
  is_active TINYINT(1) DEFAULT 1,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  remark VARCHAR(255),
  INDEX idx_users_username (username),
  INDEX idx_users_role (role),
  CONSTRAINT fk_users_team FOREIGN KEY (team_id) REFERENCES teams(id),
  CONSTRAINT fk_users_player FOREIGN KEY (player_id) REFERENCES players(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE training_cycles (
  id INT PRIMARY KEY AUTO_INCREMENT,
  team_id INT NOT NULL,
  name VARCHAR(120) NOT NULL,
  cycle_type VARCHAR(30) NOT NULL,
  start_date DATE NOT NULL,
  end_date DATE NOT NULL,
  target VARCHAR(255),
  status VARCHAR(20) DEFAULT '进行中',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  remark VARCHAR(255),
  INDEX idx_cycles_team (team_id),
  CONSTRAINT fk_cycles_team FOREIGN KEY (team_id) REFERENCES teams(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE training_plans (
  id INT PRIMARY KEY AUTO_INCREMENT,
  team_id INT NOT NULL,
  cycle_id INT,
  title VARCHAR(120) NOT NULL,
  plan_date DATE NOT NULL,
  training_type VARCHAR(40) NOT NULL,
  duration_minutes INT DEFAULT 90,
  intensity VARCHAR(20) DEFAULT '中',
  target VARCHAR(255),
  content TEXT,
  target_player_ids VARCHAR(255),
  completion_status VARCHAR(20) DEFAULT '未开始',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  remark VARCHAR(255),
  INDEX idx_plans_team (team_id),
  INDEX idx_plans_cycle (cycle_id),
  INDEX idx_plans_date (plan_date),
  CONSTRAINT fk_plans_team FOREIGN KEY (team_id) REFERENCES teams(id),
  CONSTRAINT fk_plans_cycle FOREIGN KEY (cycle_id) REFERENCES training_cycles(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE training_records (
  id INT PRIMARY KEY AUTO_INCREMENT,
  plan_id INT,
  team_id INT NOT NULL,
  record_date DATE NOT NULL,
  attendance_count INT DEFAULT 0,
  expected_count INT DEFAULT 0,
  completion_rate DECIMAL(5,1) DEFAULT 0,
  tactical_success_rate DECIMAL(5,1) DEFAULT 0,
  coach_score DECIMAL(4,1) DEFAULT 0,
  summary TEXT,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  remark VARCHAR(255),
  INDEX idx_records_plan (plan_id),
  INDEX idx_records_team (team_id),
  INDEX idx_records_date (record_date),
  CONSTRAINT fk_records_plan FOREIGN KEY (plan_id) REFERENCES training_plans(id),
  CONSTRAINT fk_records_team FOREIGN KEY (team_id) REFERENCES teams(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE technical_items (
  id INT PRIMARY KEY AUTO_INCREMENT,
  name VARCHAR(80) NOT NULL UNIQUE,
  category VARCHAR(40) NOT NULL,
  description VARCHAR(255),
  status VARCHAR(20) DEFAULT '启用',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  remark VARCHAR(255)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE technical_levels (
  id INT PRIMARY KEY AUTO_INCREMENT,
  item_id INT NOT NULL,
  level INT NOT NULL,
  name VARCHAR(80) NOT NULL,
  target VARCHAR(255),
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  remark VARCHAR(255),
  INDEX idx_levels_item (item_id),
  CONSTRAINT fk_levels_item FOREIGN KEY (item_id) REFERENCES technical_items(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE player_technical_levels (
  id INT PRIMARY KEY AUTO_INCREMENT,
  player_id INT NOT NULL,
  item_id INT NOT NULL,
  level_id INT NOT NULL,
  assigned_by INT,
  assigned_date DATE,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  remark VARCHAR(255),
  INDEX idx_player_levels_player (player_id),
  INDEX idx_player_levels_item (item_id),
  CONSTRAINT fk_player_levels_player FOREIGN KEY (player_id) REFERENCES players(id),
  CONSTRAINT fk_player_levels_item FOREIGN KEY (item_id) REFERENCES technical_items(id),
  CONSTRAINT fk_player_levels_level FOREIGN KEY (level_id) REFERENCES technical_levels(id),
  CONSTRAINT fk_player_levels_user FOREIGN KEY (assigned_by) REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE physical_import_batches (
  id INT PRIMARY KEY AUTO_INCREMENT,
  batch_no VARCHAR(60) NOT NULL UNIQUE,
  file_name VARCHAR(160),
  imported_by INT,
  total_count INT DEFAULT 0,
  success_count INT DEFAULT 0,
  failed_count INT DEFAULT 0,
  status VARCHAR(20) DEFAULT '已导入',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  remark VARCHAR(255),
  CONSTRAINT fk_import_batches_user FOREIGN KEY (imported_by) REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE physical_records (
  id INT PRIMARY KEY AUTO_INCREMENT,
  batch_id INT,
  player_id INT NOT NULL,
  record_date DATE NOT NULL,
  duration_minutes INT NOT NULL,
  rpe DECIMAL(4,1) NOT NULL,
  training_load DECIMAL(8,1) NOT NULL,
  heart_rate INT,
  sleep_hours DECIMAL(4,1),
  pain_score DECIMAL(4,1) DEFAULT 0,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  remark VARCHAR(255),
  INDEX idx_physical_batch (batch_id),
  INDEX idx_physical_player (player_id),
  INDEX idx_physical_date (record_date),
  INDEX idx_physical_load (training_load),
  CONSTRAINT fk_physical_batch FOREIGN KEY (batch_id) REFERENCES physical_import_batches(id),
  CONSTRAINT fk_physical_player FOREIGN KEY (player_id) REFERENCES players(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE fatigue_statuses (
  id INT PRIMARY KEY AUTO_INCREMENT,
  player_id INT NOT NULL,
  physical_record_id INT,
  status_date DATE NOT NULL,
  level VARCHAR(20) NOT NULL,
  risk_score DECIMAL(5,1) DEFAULT 0,
  source VARCHAR(20) DEFAULT '自动',
  advice VARCHAR(255),
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  remark VARCHAR(255),
  INDEX idx_fatigue_player (player_id),
  INDEX idx_fatigue_record (physical_record_id),
  INDEX idx_fatigue_date (status_date),
  INDEX idx_fatigue_level (level),
  CONSTRAINT fk_fatigue_player FOREIGN KEY (player_id) REFERENCES players(id),
  CONSTRAINT fk_fatigue_physical FOREIGN KEY (physical_record_id) REFERENCES physical_records(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE matches (
  id INT PRIMARY KEY AUTO_INCREMENT,
  team_id INT NOT NULL,
  opponent VARCHAR(100) NOT NULL,
  match_date DATE NOT NULL,
  match_type VARCHAR(40) DEFAULT '友谊赛',
  location VARCHAR(120),
  team_score INT DEFAULT 0,
  opponent_score INT DEFAULT 0,
  result VARCHAR(20),
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  remark VARCHAR(255),
  INDEX idx_matches_team (team_id),
  INDEX idx_matches_date (match_date),
  CONSTRAINT fk_matches_team FOREIGN KEY (team_id) REFERENCES teams(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE technical_stats (
  id INT PRIMARY KEY AUTO_INCREMENT,
  player_id INT NOT NULL,
  training_record_id INT,
  match_id INT,
  stat_date DATE NOT NULL,
  shots_made INT DEFAULT 0,
  shots_attempted INT DEFAULT 0,
  threes_made INT DEFAULT 0,
  threes_attempted INT DEFAULT 0,
  free_throws_made INT DEFAULT 0,
  free_throws_attempted INT DEFAULT 0,
  passes_success INT DEFAULT 0,
  passes_total INT DEFAULT 0,
  rebounds INT DEFAULT 0,
  steals INT DEFAULT 0,
  blocks INT DEFAULT 0,
  turnovers INT DEFAULT 0,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  remark VARCHAR(255),
  INDEX idx_technical_player (player_id),
  INDEX idx_technical_training (training_record_id),
  INDEX idx_technical_match (match_id),
  INDEX idx_technical_date (stat_date),
  CONSTRAINT fk_technical_player FOREIGN KEY (player_id) REFERENCES players(id),
  CONSTRAINT fk_technical_training FOREIGN KEY (training_record_id) REFERENCES training_records(id),
  CONSTRAINT fk_technical_match FOREIGN KEY (match_id) REFERENCES matches(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE match_stats (
  id INT PRIMARY KEY AUTO_INCREMENT,
  match_id INT NOT NULL,
  player_id INT NOT NULL,
  points INT DEFAULT 0,
  rebounds INT DEFAULT 0,
  assists INT DEFAULT 0,
  steals INT DEFAULT 0,
  blocks INT DEFAULT 0,
  turnovers INT DEFAULT 0,
  minutes DECIMAL(5,1) DEFAULT 0,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  remark VARCHAR(255),
  INDEX idx_match_stats_match (match_id),
  INDEX idx_match_stats_player (player_id),
  CONSTRAINT fk_match_stats_match FOREIGN KEY (match_id) REFERENCES matches(id),
  CONSTRAINT fk_match_stats_player FOREIGN KEY (player_id) REFERENCES players(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE training_qualities (
  id INT PRIMARY KEY AUTO_INCREMENT,
  training_record_id INT NOT NULL UNIQUE,
  attendance_rate DECIMAL(5,1) DEFAULT 0,
  completion_rate DECIMAL(5,1) DEFAULT 0,
  technical_rate DECIMAL(5,1) DEFAULT 0,
  physical_reasonable_rate DECIMAL(5,1) DEFAULT 0,
  tactical_success_rate DECIMAL(5,1) DEFAULT 0,
  coach_score DECIMAL(4,1) DEFAULT 0,
  quality_score DECIMAL(5,1) DEFAULT 0,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  remark VARCHAR(255),
  INDEX idx_quality_score (quality_score),
  CONSTRAINT fk_quality_training FOREIGN KEY (training_record_id) REFERENCES training_records(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE alerts (
  id INT PRIMARY KEY AUTO_INCREMENT,
  player_id INT,
  alert_type VARCHAR(40) NOT NULL,
  level VARCHAR(20) NOT NULL,
  message VARCHAR(255) NOT NULL,
  status VARCHAR(20) DEFAULT '未处理',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  remark VARCHAR(255),
  INDEX idx_alert_player (player_id),
  INDEX idx_alert_type (alert_type),
  CONSTRAINT fk_alert_player FOREIGN KEY (player_id) REFERENCES players(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE operation_logs (
  id INT PRIMARY KEY AUTO_INCREMENT,
  user_id INT,
  action VARCHAR(60) NOT NULL,
  resource VARCHAR(80) NOT NULL,
  resource_id VARCHAR(40),
  detail VARCHAR(255),
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_logs_user FOREIGN KEY (user_id) REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

