#!/usr/bin/env python3
"""
Simple script to generate password hash for the default admin user.
Run this to get the correct password hash format.
"""

from werkzeug.security import generate_password_hash

# Generate password hash for 'admin123'
password = 'admin123'
password_hash = generate_password_hash(password)

print(f"Password: {password}")
print(f"Hash: {password_hash}")

# Create the SQL command to insert the user
sql_command = f"""
INSERT OR IGNORE INTO user (id, username, email, password_hash, created_at) 
VALUES (1, 'admin', 'admin@example.com', '{password_hash}', datetime('now'));
"""

print("\nSQL Command:")
print(sql_command)

# Write to a file for easy use
with open('insert_admin_user.sql', 'w') as f:
    f.write(sql_command)

print("\nSQL command saved to 'insert_admin_user.sql'")