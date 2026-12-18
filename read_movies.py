import sqlite3

def main():
    # 1. open connection to movies.db in current folder
    conn = sqlite3.connect("movies.db")
    cur = conn.cursor()

    # 2. execute a SELECT
    cur.execute("SELECT * FROM movies;")
    rows = cur.fetchall()

    # 3. print rows
    for row in rows:
        print(row)

    # 4. close connection
    conn.close()

if __name__ == "__main__":
    main()