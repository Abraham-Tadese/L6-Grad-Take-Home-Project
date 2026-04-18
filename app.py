from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "123skib"


# create database + table
with sqlite3.connect("LoginGrad.db") as db:
    cur = db.cursor()
    cur.execute("""CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT,username TEXT,password TEXT)""")
    db.commit()


@app.route("/")
def index():
    return redirect("/login")


#LOGIN 
@app.route("/login", methods=["GET", "POST"])
def login():
    error = ""

    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        with sqlite3.connect("LoginGrad.db") as db:
            cur = db.cursor()
            record = cur.execute(
                "SELECT * FROM users WHERE username=? AND password=?",
                (username, password)
            ).fetchone()

        if record:
            session["user"] = username
            return redirect("/index")
        else:
            error = "Invalid username or password"

    return render_template("login.html", error=error)

# REGISTER
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        confirmPass = request.form.get("confirm-password")

        # submit box validation
        if not username or not password:
            error ="All fields required"
            return render_template("register.html", error=error)
        
        if password != confirmPass:
            error = "Passwords do not match"
            return render_template("register.html", error=error)

        
        with sqlite3.connect("LoginGrad.db") as db:
            cur = db.cursor()

            record = cur.execute("SELECT * FROM users WHERE username=?",(username,)).fetchone()

            if record == None:

                cur.execute("INSERT INTO users (username,password) VALUES (?,?)",(username, password))
                db.commit()
                session["user"] = username
                return redirect("/index")
            
            else:

                error = "Username already exists"
                return render_template("register.html", error=error)
            
    return render_template("register.html")


# INDEX 
@app.route("/index")
def home():
    if "user" not in session:
        return redirect("/login")

    return render_template("index.html", user=session["user"])

@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")

app.run(debug=True)