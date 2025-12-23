# Database Schema Fix Guide

## Problem
Your Flask application is showing this error:
```
sqlalchemy.exc.OperationalError: (sqlite3.OperationalError) no such column: spam_history.user_id
```

This happens because the `spam_history` table in your database is missing the `user_id` column that your Flask model expects.

## Current Database Schema
The current `spam_history` table has:
- id
- message  
- prediction
- confidence
- timestamp

But it's missing:
- **user_id** (required for user-specific data)

## Solution Options

### Option 1: Quick Fix with SQLite (Recommended)

1. **Add the missing column:**
   ```bash
   sqlite3 instance/spam_filter.db "ALTER TABLE spam_history ADD COLUMN user_id INTEGER;"
   ```

2. **Create user table if it doesn't exist:**
   ```bash
   sqlite3 instance/spam_filter.db "CREATE TABLE IF NOT EXISTS user (id INTEGER NOT NULL, username VARCHAR(80) NOT NULL, email VARCHAR(120) NOT NULL, password_hash VARCHAR(120) NOT NULL, created_at DATETIME NOT NULL, PRIMARY KEY (id), UNIQUE (username), UNIQUE (email));"
   ```

3. **Create a default admin user:**
   First run: `python3 create_user_hash.py`
   This will generate an SQL file with the correct password hash.
   
   Then run: `sqlite3 instance/spam_filter.db < insert_admin_user.sql`

4. **Update existing records to use the default user:**
   ```bash
   sqlite3 instance/spam_filter.db "UPDATE spam_history SET user_id = 1 WHERE user_id IS NULL;"
   ```

### Option 2: Using the SQL Script

Run the provided SQL script:
```bash
sqlite3 instance/spam_filter.db < fix_database.sql
```

### Option 3: Complete Database Recreation

If you don't mind losing existing data:

1. **Stop your Flask application**

2. **Backup the current database:**
   ```bash
   cp instance/spam_filter.db instance/spam_filter_backup.db
   ```

3. **Delete the current database:**
   ```bash
   rm instance/spam_filter.db
   ```

4. **Start your Flask application** - it will recreate the database with the correct schema

## Default User Credentials
After fixing the database, you can log in with:
- **Username:** admin
- **Password:** admin123

**⚠️ Important:** Change this password immediately after logging in!

## Verification

After applying the fix, verify it worked:

1. **Check the new schema:**
   ```bash
   sqlite3 instance/spam_filter.db ".schema spam_history"
   ```

2. **Check if user table exists:**
   ```bash
   sqlite3 instance/spam_filter.db ".schema user"
   ```

3. **Check data integrity:**
   ```bash
   sqlite3 instance/spam_filter.db "SELECT COUNT(*) FROM spam_history WHERE user_id IS NOT NULL;"
   ```

## Why This Happened

This issue occurs when:
1. The database was created before the `user_id` field was added to the model
2. Database migrations weren't run after model changes
3. The application was started with an incomplete database schema

## Prevention

To prevent this in the future:
1. Always run `db.create_all()` after model changes in development
2. Use proper database migrations in production (consider Flask-Migrate)
3. Version control your database schema changes

## Troubleshooting

If you still get errors after the fix:
1. Make sure all existing spam_history records have a user_id value
2. Restart your Flask application
3. Check that the user table has at least one user record
4. Verify the foreign key relationship is working

## Files Created

- `fix_database.sql` - SQL script to fix the schema
- `create_user_hash.py` - Python script to generate admin user password hash
- `insert_admin_user.sql` - Generated SQL to insert the admin user (created when you run create_user_hash.py)