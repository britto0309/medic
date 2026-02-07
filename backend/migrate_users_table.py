"""
Migration script to update users table:
- Make email column nullable
- Add phone column
"""
import sqlite3

conn = sqlite3.connect('medintel.db')
cursor = conn.cursor()

try:
    # Check if migration is needed
    cursor.execute('PRAGMA table_info(users)')
    columns = {row[1]: row for row in cursor.fetchall()}
    
    # Check if email is nullable
    email_col = columns.get('email')
    if email_col and email_col[3] == 1:  # NotNull = 1
        print("⚠️ Email column is NOT NULL, migration needed")
        
        # Backup existing users
        cursor.execute('SELECT id, email, hashed_password, name, created_at, is_active FROM users')
        existing_users = cursor.fetchall()
        print(f"📦 Backing up {len(existing_users)} existing users")
        
        # Drop and recreate users table
        cursor.execute('DROP TABLE users')
        print("🗑️ Dropped old users table")
        
        # Create new users table with nullable email and phone
        cursor.execute('''
            CREATE TABLE users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email VARCHAR UNIQUE,
                phone TEXT UNIQUE,
                hashed_password VARCHAR NOT NULL,
                name VARCHAR,
                created_at DATETIME,
                is_active BOOLEAN
            )
        ''')
        print("✅ Created new users table with nullable email and phone column")
        
        # Restore data
        for user in existing_users:
            cursor.execute('''
                INSERT INTO users (id, email, hashed_password, name, created_at, is_active)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', user)
        print(f"✅ Restored {len(existing_users)} users")
        
        conn.commit()
        print("✅ Migration completed successfully")
    else:
        print("✅ No migration needed - email is already nullable")
    
    # Show final schema
    cursor.execute('PRAGMA table_info(users)')
    print("\n📋 Final users table schema:")
    for row in cursor.fetchall():
        print(f"  {row[1]}: {row[2]}, NotNull={row[3]}")

except Exception as e:
    print(f"❌ Migration failed: {str(e)}")
    conn.rollback()
finally:
    conn.close()
