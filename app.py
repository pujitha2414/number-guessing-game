from flask import Flask, render_template, request, session
import random
import sqlite3

app = Flask(__name__)
app.secret_key = "guessing_game_secret"

def init_db():
    conn = sqlite3.connect("game.db")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            attempts INTEGER
        )
    """)
    conn.commit()
    conn.close()

@app.route("/", methods=["GET", "POST"])
def home():
    if "number" not in session:
        session["number"] = random.randint(1, 100)
        session["attempts"] = 0

    message = ""

    if request.method == "POST":
        guess = int(request.form["guess"])
        session["attempts"] += 1

        if guess < session["number"]:
            message = "Too Low! Try Again."
        elif guess > session["number"]:
            message = "Too High! Try Again."
        else:
            message = f"Congratulations! You Won in {session['attempts']} attempts!"

            conn = sqlite3.connect("game.db")
            conn.execute(
                "INSERT INTO scores (attempts) VALUES (?)",
                (session["attempts"],)
            )
            conn.commit()
            conn.close()

    return render_template(
        "index.html",
        message=message,
        attempts=session["attempts"]
    )

@app.route("/restart")
def restart():
    session.clear()
    return render_template("index.html", message="", attempts=0)

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)
