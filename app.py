import sqlite3
from flask import Flask, g, jsonify, request

DATABASE = "movies.db"

app = Flask(__name__)

@app.get("/")
def hello():
    return jsonify({"message": "Movies API"})

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()

@app.get("/movies")
def list_movies():
    director_id = request.args.get("director_id")
    db = get_db()

    if director_id is None:
        rows = db.execute(
            "SELECT id, title, year FROM movies"
        ).fetchall()

        movies = []
        for row in rows:
            movies.append({
                "id": row["id"],
                "title": row["title"],
                "year": row["year"],
            })

        return jsonify(movies)

    # director_id IS present here
    director = db.execute(
        "SELECT id FROM directors WHERE id = ?",
        (director_id,)
    ).fetchone()

    if director is None:
        return jsonify({"error": "Director not found"}), 404

    rows = db.execute(
        "SELECT id, title, year FROM movies WHERE director_id = ?",
        (director_id,)
    ).fetchall()

    movies = []
    for row in rows:
        movies.append({
            "id": row["id"],
            "title": row["title"],
            "year": row["year"],
        })

    return jsonify(movies)
       
@app.get("/movies/<int:movie_id>")
def get_movie(movie_id):
    db = get_db()
    row = db.execute(
        "SELECT id, title, year FROM movies WHERE id = ?",
        (movie_id,)
    ).fetchone()

    if row is None:
        return jsonify({"error": "Movie not found"}), 404

    movie = {
        "id": row["id"],
        "title": row["title"],
        "year": row["year"],
    }
    return jsonify(movie)

@app.get("/movies/<int:movie_id>/full")
def get_movie_full(movie_id):
    db = get_db()
    row = db.execute(
        """
        SELECT
          m.id,
          m.title,
          m.year,
          d.name AS director_name
        FROM movies m
        JOIN directors d ON m.director_id = d.id
        WHERE m.id = ?
        """,
        (movie_id,)
    ).fetchone()

    if row is None:
        return jsonify({"error": "Movie not found"}), 404

    movie = {
        "id": row["id"],
        "title": row["title"],
        "year": row["year"],
        "director_name": row["director_name"],
    }
    return jsonify(movie)

@app.post("/movies")
def create_movie():
    data = request.get_json()

    # basic validation
    if not data:
        return jsonify({"error": "Request body must be JSON"}), 400

    required_fields = ["title", "year", "director_id"]
    for field in required_fields:
        if field not in data:
            return jsonify({"error": f"Missing required field: {field}"}), 400
    
    db = get_db()
    try:
        cursor = db.execute(
            """
            INSERT INTO movies (title, year, director_id)
            VALUES (?, ?, ?)
            """,
            (data["title"], data["year"], data["director_id"])
        )
        db.commit()
    except sqlite3.IntegrityError:
        # UNIQUE(title, year) or FOREIGN KEY(director_id) blew up
        return jsonify({
            "error": "Movie conflicts with existing data or invalid director_id"
        }), 409

    new_id = cursor.lastrowid

    created_movie = {
        "id": new_id,
        "title": data["title"],
        "year": data["year"],
        "director_id": data["director_id"],
    }
    return jsonify(created_movie), 201

@app.route("/movies/<int:movie_id>", methods=["PATCH"])
def update_movie(movie_id):
    data = request.get_json()
    new_title = data.get("title")

    conn = sqlite3.connect("movies.db")
    cur = conn.cursor()

    try:
        cur.execute(
            "UPDATE movies SET title = ? WHERE id = ?",
            (new_title, movie_id)
        )
        conn.commit()
    except sqlite3.OperationalError:
        conn.close()
        return {"error": "Invalid data for update"}, 400

    if cur.rowcount == 0:
        conn.close()
        return {"error": "movie not found"}, 404

    conn.close()
    return {}, 204

@app.route("/movies/<int:movie_id>", methods=["DELETE"])
def delete_movie(movie_id):
    conn = sqlite3.connect("movies.db")
    cur = conn.cursor()
    cur.execute(
        "DELETE FROM movies WHERE id = ?",
        (movie_id,)
    )
    conn.commit()

    if cur.rowcount == 0:
        conn.close()
        return {"error": "movie not found"}, 404

    conn.close()
    return "", 204

@app.route("/directors/<int:director_id>", methods=["DELETE"])
def delete_director(director_id):
    conn = sqlite3.connect("movies.db")
    cur = conn.cursor()

    # 1) Does director exist?
    director = cur.execute(
        "SELECT id FROM directors WHERE id = ?",
        (director_id,)
    ).fetchone()

    if director is None:
        conn.close()
        return {"error": "Director not found"}, 404

    # 2) Does director have movies?
    movies = cur.execute(
        "SELECT id FROM movies WHERE director_id = ?",
        (director_id,)
    ).fetchall()

    has_movies = bool(movies)

    # 3) If has movies → 409
    if has_movies:
        conn.close()
        return {"error": "Director has movies and cannot be deleted"}, 409

    # 4) If no movies → delete director
    cur.execute(
        "DELETE FROM directors WHERE id = ?",
        (director_id,)
    )
    conn.commit()
    conn.close()
    return "", 204

if __name__ == "__main__":
    app.run(debug=True)