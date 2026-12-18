import sqlite3

title = "' OR '1'='1"

conn = sqlite3.connect("movies.db")
cur = conn.cursor()

sql = f"SELECT * FROM movies WHERE title = '{title}'"
print("SQL being sent to SQLite:")
print(sql)

rows = cur.execute(sql).fetchall()

print("\nRows returned:")
for row in rows:
    print(row)

conn.close()