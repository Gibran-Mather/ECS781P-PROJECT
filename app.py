from flask import Flask, render_template, request, jsonify

app = Flask(__name__)


# TEST USERNAME P/W
USERS = {
    "123": "123",
}

@app.route("/")
def login_page():
    return render_template("login.html")

@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""

    if not username or not password:
        return jsonify({"error": "Username and password are required"}), 400

    if USERS.get(username) == password:
        return jsonify({"message": "Logged in", "username": username}), 200

    return jsonify({"error": "Wrong username or password"}), 401

@app.route("/movies")
def movies_page():
    return render_template("index.html")

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
