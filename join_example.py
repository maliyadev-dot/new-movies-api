import sqlite3

with sqlite3.connect("movies.db") as conn:
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    cur.execute("""
        SELECT m.title, m.year, m.rating, d.name AS director
        FROM movies AS m
        JOIN directors AS d ON m.director_id = d.id
        WHERE m.title = 'Parasite';
    """)

    row = cur.fetchone()
    print(row)
    print(dict(row))