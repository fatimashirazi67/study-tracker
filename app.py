from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secret"

# DATABASE SETUP
def init_db():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS sessions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        subject TEXT,
        duration INTEGER,
        date TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

# HOME → LOGIN
@app.route("/")
def home():
    return redirect("/login")

# REGISTER
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        conn.commit()
        conn.close()

        return redirect("/login")

    return render_template("register.html")

# LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = c.fetchone()
        conn.close()

        if user:
            session["user_id"] = user[0]
            return redirect("/dashboard")

    return render_template("login.html")

# DASHBOARD
@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect("/login")

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("SELECT * FROM sessions WHERE user_id=?", (session["user_id"],))
    sessions_data = c.fetchall()

    # TOTAL HOURS
    c.execute("SELECT SUM(duration) FROM sessions WHERE user_id=?", (session["user_id"],))
    total_hours = c.fetchone()[0]
    if total_hours is None:
        total_hours = 0

    # SUBJECT BREAKDOWN
    c.execute("""
        SELECT subject, SUM(duration)
        FROM sessions
        WHERE user_id=?
        GROUP BY subject
    """, (session["user_id"],))
    subject_data = c.fetchall()

    conn.close()

    return render_template(
        "dashboard.html",
        sessions=sessions_data,
        total_hours=total_hours,
        subject_data=subject_data
    )

# ADD SESSION
@app.route("/add", methods=["POST"])
def add():
    subject = request.form["subject"]
    duration = request.form["duration"]
    date = request.form["date"]

    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("INSERT INTO sessions (user_id, subject, duration, date) VALUES (?, ?, ?, ?)",
              (session["user_id"], subject, duration, date))
    conn.commit()
    conn.close()

    return redirect("/dashboard")

# LOGOUT
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")
@app.route("/delete/<int:id>")
def delete(id):
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("DELETE FROM sessions WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/dashboard")
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    if request.method == "POST":
        subject = request.form["subject"]
        duration = request.form["duration"]
        date = request.form["date"]

        c.execute("""
        UPDATE sessions 
        SET subject=?, duration=?, date=? 
        WHERE id=?
        """, (subject, duration, date, id))

        conn.commit()
        conn.close()
        return redirect("/dashboard")

    c.execute("SELECT * FROM sessions WHERE user_id=? ORDER BY date DESC", (session["user_id"],))
    session_data = c.fetchone()
    conn.close()

    return f"""
    <h2>Edit Session</h2>
    <form method='POST'>
        <input name='subject' value='{session_data[2]}'>
        <input name='duration' value='{session_data[3]}'>
        <input name='date' value='{session_data[4]}'>
        <button type='submit'>Update</button>
    </form>
    """

if __name__ == "__main__":
    app.run(debug=True)