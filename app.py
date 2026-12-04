import json
import urllib.request

from flask import Flask, render_template, request, redirect, session

app = Flask(__name__)
app.secret_key = "dev-secret-key"


# TEST USERNAME P/W
USERS = {
    "123": "123",
}


REVIEWS = {}

def get_show(show_id):
    url = "https://api.tvmaze.com/shows/%d" % show_id
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            return json.load(response)
    except Exception:
        return None


def plain_summary(show):
    summary = show.get("summary") or ""
    text = ""
    inside_tag = False
    for letter in summary:
        if letter == "<":
            inside_tag = True
        elif letter == ">":
            inside_tag = False
        elif not inside_tag:
            text += letter
    return text.strip()


@app.route("/", methods=["GET", "POST"])
def login_page():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            return render_template("login.html", error="Enter your username and password.")

        if USERS.get(username) == password:
            session["username"] = username
            return redirect("/shows")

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
        session["username"] = username
        return redirect("/shows")

    return render_template("signup.html")


@app.route("/logout")
def logout():
    session.pop("username", None)
    return redirect("/")


@app.route("/shows")
def shows_page():
    return render_template("index.html", username=session.get("username"))


def render_show_page(show_id):
    show = get_show(show_id)
    if show is None:
        return "Show not found. <a href='/shows'>Back to search</a>", 404

    reviews = REVIEWS.get(show_id, [])
    average = None
    if reviews:
        average = round(sum(review["rating"] for review in reviews) / len(reviews), 1)

    premiered = show.get("premiered") or ""

    return render_template(
        "show.html",
        show=show,
        year=premiered[:4],
        summary=plain_summary(show),
        reviews=reviews,
        average=average,
        username=session.get("username"),
    )


@app.route("/show/<int:show_id>")
def show_page(show_id):
    return render_show_page(show_id)


@app.route("/show/<int:show_id>/review", methods=["POST"])
def add_review(show_id):
    username = session.get("username")
    if not username:
        return redirect("/")

    rating = request.form.get("rating", "")
    text = request.form.get("text", "").strip()

    if rating.isdigit() and 1 <= int(rating) <= 5 and text:
        REVIEWS.setdefault(show_id, []).append({
            "user": username,
            "rating": int(rating),
            "text": text,
        })

    return redirect("/show/%d" % show_id)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
