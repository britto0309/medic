import sqlite3

conn = sqlite3.connect('medintel.db')
cursor = conn.cursor()
cursor.execute('PRAGMA table_info(users)')
print('Users table schema:')
for row in cursor.fetchall():
    print(f'  Column: {row[1]}, Type: {row[2]}, NotNull: {row[3]}, Default: {row[4]}, PK: {row[5]}')
conn.close()
