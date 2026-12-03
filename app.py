from flask import Flask, render_template, request, redirect

app = Flask(__name__)


# TEST USERNAME P/W
USERS = {
    "123": "123",
}

@app.route("/", methods=["GET", "POST"])
def login_page():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            return render_template("login.html", error="Enter your username and password.")

        if USERS.get(username) == password:
            return redirect("/movies")

        return render_template("login.html", error="Wrong username or password. Try again.")

    return render_template("login.html")

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            return render_template("signup.html", error="Enter a username and password.")

        if username in USERS:
            return render_template("signup.html", error="That username is already taken.")

        USERS[username] = password
        return redirect("/movies")

    return render_template("signup.html")

@app.route("/movies")
def movies_page():
    return render_template("index.html")

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
