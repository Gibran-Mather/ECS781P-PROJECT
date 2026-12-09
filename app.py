import json
import urllib.request

from flask import Flask, render_template, request, redirect, session
from werkzeug.security import check_password_hash, generate_password_hash

import db

app = Flask(__name__)
app.secret_key = "dev-secret-key"

def hash_password(password):
    return generate_password_hash(password)

def password_ok(stored, password):
    if not stored:
        return False
    if stored.startswith("scrypt:") or stored.startswith("pbkdf2:"):
        return check_password_hash(stored, password)
    return stored == password


def current_user():
    return session.get("username")


def review_view(doc):
    return {
        "id": doc["id"],
        "user": doc.get("username", ""),
        "rating": int(doc.get("rating", 0)),
        "text": doc.get("text", ""),
    }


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


# --- Login / signup / logout ----------------------------------------------

@app.route("/", methods=["GET", "POST"])
def login_page():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            return render_template("login.html", error="Enter your username and password.")

        account = db.get_user(username)
        if account and password_ok(account.get("password", ""), password):
            # Move an old plain-text password to a hash.
            if not account.get("password", "").startswith(("scrypt:", "pbkdf2:")):
                db.add_user(username, hash_password(password))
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

        if db.get_user(username):
            return render_template("signup.html", error="That username is already taken.")

        if not db.add_user(username, hash_password(password)):
            return render_template("signup.html", error="Could not create the account. Try again.")

        session["username"] = username
        return redirect("/shows")

    return render_template("signup.html")


@app.route("/logout")
def logout():
    session.pop("username", None)
    session.clear()
    return redirect("/")


@app.route("/shows")
def shows_page():
    return render_template("index.html", username=session.get("username"))


def render_show_page(show_id, error=None):
    show = get_show(show_id)
    if show is None:
        return "Show not found. <a href='/shows'>Back to search</a>", 404

    reviews = [review_view(doc) for doc in db.get_reviews(show_id)]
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
        username=current_user(),
        error=error,
    )


@app.route("/show/<int:show_id>")
def show_page(show_id):
    return render_show_page(show_id, error=request.args.get("error"))

def read_rating_and_text():
    rating = request.form.get("rating", "").strip()
    text = request.form.get("text", "").strip()
    if not rating.isdigit() or not 1 <= int(rating) <= 5 or not text:
        return None, None
    return int(rating), text


@app.route("/show/<int:show_id>/review", methods=["POST"])
def add_review(show_id):
    username = current_user()
    if not username:
        return redirect("/")

    rating, text = read_rating_and_text()
    if rating is None:
        return redirect("/show/%d" % show_id)

    # One review per user per show. A second post updates it.
    mine = [doc for doc in db.get_reviews(show_id) if doc.get("username") == username]
    if mine:
        db.update_review(mine[0]["id"], username, rating, text)
    else:
        db.add_review(show_id, username, rating, text)

    return redirect("/show/%d" % show_id)


@app.route("/show/<int:show_id>/review/<review_id>/update", methods=["POST"])
def update_review(show_id, review_id):
    username = current_user()
    if not username:
        return redirect("/")

    rating, text = read_rating_and_text()
    if rating is None:
        return redirect("/show/%d?error=Choose+a+rating+and+write+a+review." % show_id)

    result = db.update_review(review_id, username, rating, text)
    if result == "forbidden":
        return redirect("/show/%d?error=You+can+only+change+your+own+review." % show_id)
    if result == "not_found":
        return redirect("/show/%d?error=That+review+does+not+exist." % show_id)
    if result != "ok":
        return redirect("/show/%d?error=Could+not+save+the+review.+Try+again." % show_id)

    return redirect("/show/%d" % show_id)


@app.route("/show/<int:show_id>/review/<review_id>/delete", methods=["POST"])
def delete_review(show_id, review_id):
    username = current_user()
    if not username:
        return redirect("/")

    result = db.delete_review(review_id, username)
    if result == "forbidden":
        return redirect("/show/%d?error=You+can+only+delete+your+own+review." % show_id)
    if result == "not_found":
        return redirect("/show/%d?error=That+review+does+not+exist." % show_id)
    if result != "ok":
        return redirect("/show/%d?error=Could+not+delete+the+review.+Try+again." % show_id)

    return redirect("/show/%d" % show_id)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
