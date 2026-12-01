-- FoodCalorieAI database schema
-- MySQL 8.0.34
-- Structure only. No user data.
-- Import into a newly created empty database.
-- No DROP TABLE or INSERT statements.

SET NAMES utf8mb4;

CREATE TABLE `users` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `full_name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `avatar_path` varchar(500) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `email` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `password_hash` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `role` enum('admin','user') COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'user',
  `is_active` tinyint(1) NOT NULL DEFAULT '1',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `email` (`email`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE `nutrition_data` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `food_name` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `vietnamese_name` varchar(150) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `calories_per_100g` decimal(10,2) NOT NULL,
  `protein_per_100g` decimal(10,2) NOT NULL,
  `carbs_per_100g` decimal(10,2) NOT NULL,
  `fat_per_100g` decimal(10,2) NOT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `food_name` (`food_name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE `analysis_history` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `user_id` bigint NOT NULL,
  `image_path` varchar(500) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `total_detected` int NOT NULL DEFAULT '0',
  `total_estimated_grams` decimal(10,2) DEFAULT NULL,
  `weight_source` enum('ai','manual') COLLATE utf8mb4_unicode_ci DEFAULT 'ai',
  `nutrition_status` varchar(60) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `total_calories` decimal(10,2) DEFAULT NULL,
  `total_protein` decimal(10,2) DEFAULT NULL,
  `total_carbs` decimal(10,2) DEFAULT NULL,
  `total_fat` decimal(10,2) DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `user_sequence` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_analysis_user_sequence` (`user_id`,`user_sequence`),
  CONSTRAINT `fk_analysis_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE `analysis_foods` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `analysis_id` bigint NOT NULL,
  `food_name` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `confidence` decimal(6,5) DEFAULT NULL,
  `estimated_grams` decimal(10,2) DEFAULT NULL,
  `calories` decimal(10,2) DEFAULT NULL,
  `protein` decimal(10,2) DEFAULT NULL,
  `carbs` decimal(10,2) DEFAULT NULL,
  `fat` decimal(10,2) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `fk_food_analysis` (`analysis_id`),
  CONSTRAINT `fk_food_analysis` FOREIGN KEY (`analysis_id`) REFERENCES `analysis_history` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE `analysis_sequence_counters` (
  `user_id` bigint NOT NULL,
  `last_sequence` bigint NOT NULL,
  PRIMARY KEY (`user_id`),
  CONSTRAINT `fk_analysis_counter_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE `nutrition_diary_entries` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `user_id` bigint NOT NULL,
  `meal_date` date NOT NULL,
  `meal_type` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `notes` text COLLATE utf8mb4_unicode_ci,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_diary_user_id` (`user_id`),
  KEY `idx_diary_meal_date` (`meal_date`),
  CONSTRAINT `fk_diary_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE `nutrition_diary_foods` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `diary_entry_id` bigint NOT NULL,
  `food_name` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `grams` decimal(10,2) NOT NULL,
  `calories` decimal(10,2) NOT NULL,
  `protein` decimal(10,2) NOT NULL,
  `carbs` decimal(10,2) NOT NULL,
  `fat` decimal(10,2) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_diary_food_entry` (`diary_entry_id`),
  CONSTRAINT `fk_diary_food_entry` FOREIGN KEY (`diary_entry_id`) REFERENCES `nutrition_diary_entries` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE `nutrition_goals` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `user_id` bigint NOT NULL,
  `daily_calories` decimal(10,2) NOT NULL DEFAULT '2000.00',
  `daily_protein` decimal(10,2) NOT NULL DEFAULT '100.00',
  `daily_carbs` decimal(10,2) NOT NULL DEFAULT '250.00',
  `daily_fat` decimal(10,2) NOT NULL DEFAULT '65.00',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_nutrition_goals_user` (`user_id`),
  CONSTRAINT `fk_nutrition_goals_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
  CONSTRAINT `chk_goal_calories` CHECK ((`daily_calories` > 0)),
  CONSTRAINT `chk_goal_carbs` CHECK ((`daily_carbs` > 0)),
  CONSTRAINT `chk_goal_fat` CHECK ((`daily_fat` > 0)),
  CONSTRAINT `chk_goal_protein` CHECK ((`daily_protein` > 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
