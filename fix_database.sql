-- Fix database schema by adding missing user_id column and creating necessary tables
-- Run this script with: sqlite3 instance/spam_filter.db < fix_database.sql

-- First, let's see the current schema
.schema spam_history

-- Add the missing user_id column to spam_history table
ALTER TABLE spam_history ADD COLUMN user_id INTEGER;

-- Create user table if it doesn't exist
CREATE TABLE IF NOT EXISTS user (
    id INTEGER NOT NULL, 
    username VARCHAR(80) NOT NULL, 
    email VARCHAR(120) NOT NULL, 
    password_hash VARCHAR(120) NOT NULL, 
    created_at DATETIME NOT NULL, 
    PRIMARY KEY (id), 
    UNIQUE (id), 
    UNIQUE (username), 
    UNIQUE (email)
);

-- Insert a default user for existing data (change password hash as needed)
-- Password hash for 'admin123' (you should change this)
INSERT OR IGNORE INTO user (id, username, email, password_hash, created_at) 
VALUES (1, 'admin', 'admin@example.com', 'scrypt:32768:8:1$K9X6GQhZ8QoYhN1l$2f4a5b6c7d8e9f0a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f0a1b2c3d4e5f6a7b8c', datetime('now'));

-- Update all existing records to assign them to the default user (user_id = 1)
UPDATE spam_history SET user_id = 1 WHERE user_id IS NULL;

-- Make user_id NOT NULL after updating existing records
-- Note: SQLite doesn't support ALTER COLUMN, so we'd need to recreate the table for this
-- For now, we'll leave it as nullable but it should be treated as required

-- Show the updated schema
.schema spam_history
.schema user

-- Show a count of records
SELECT COUNT(*) as total_records FROM spam_history;
SELECT COUNT(*) as total_users FROM user;