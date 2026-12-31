import sqlite3

from flask import Flask, jsonify, render_template, request

app = Flask(__name__)


# Initialize database
def init_db():
    with sqlite3.connect("football_scouting.db") as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS players (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            position TEXT NOT NULL,
            age INTEGER NOT NULL,
            height REAL,
            weight REAL
        )
        """)


# Add player to database
@app.route("/add_player", methods=["POST"])
def add_player():
    data = request.json
    conn = sqlite3.connect("football_scouting.db")
    c = conn.cursor()
    c.execute(
        "INSERT INTO players (name, position, age, height, weight) VALUES (?, ?, ?, ?, ?)",
        (
            data["name"],
            data["position"],
            data["age"],
            data.get("height"),
            data.get("weight"),
        ),
    )
    conn.commit()
    conn.close()
    return jsonify({"status": "success", "message": "Player added!"})


# Search players
@app.route("/search", methods=["GET"])
def search_players():
    position = request.args.get("position")
    min_age = request.args.get("min_age")
    max_age = request.args.get("max_age")

    conn = sqlite3.connect("football_scouting.db")
    c = conn.cursor()

    query = "SELECT * FROM players"
    params = []

    if position:
        query += " WHERE position = ?"
        params.append(position)

    if min_age and max_age:
        query += " AND age BETWEEN ? AND ?"
        params.extend([int(min_age), int(max_age)])

    c.execute(query, tuple(params))
    players = c.fetchall()

    return jsonify(
        [dict(zip([col[0] for col in c.description], player)) for player in players]
    )


# Home page
@app.route("/")
def index():
    return render_template("index.html")


def new_func(__name__, app, init_db):
    if __name__ == "__main__":
        init_db()
        app.run(debug=True)


new_func(__name__, app, init_db)

app.run(debug=True, use_reloader=False)
