import json
import logging
import urllib.error
import urllib.request
from flask import Flask, render_template, request, redirect, session, jsonify
from werkzeug.security import check_password_hash, generate_password_hash
import db

app = Flask(__name__)
app.secret_key = "dev-secret-key"

def hide_static_logs():
    class StaticFilter(logging.Filter):
        def filter(self, record):
            return "/static/" not in record.getMessage()

    logging.getLogger("werkzeug").addFilter(StaticFilter())

hide_static_logs()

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

def show_missing(show_id):
    url = "https://api.tvmaze.com/shows/%d" % show_id
    try:
        with urllib.request.urlopen(url, timeout=10):
            return False
    except urllib.error.HTTPError as error:
        return error.code == 404
    except Exception:
        return False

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

def read_json_review():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return None, None, "Send a JSON object with 'rating' and 'text'"

    rating = data.get("rating")
    text = data.get("text")

    if rating is None or not str(rating).isdigit() or not 1 <= int(rating) <= 5:
        return None, None, "Invalid rating (must be 1-5)"

    if not isinstance(text, str) or not text.strip():
        return None, None, "Missing or empty text"

    return int(rating), text.strip(), None

def find_review(show_id, review_id):
    """Return the review of this show, or None if the show has no such review."""
    for doc in db.get_reviews(show_id):
        if str(doc["id"]) == str(review_id):
            return doc
    return None

def show_error(show_id):
    """Return the right error answer when a show cannot be used, else None."""
    if get_show(show_id):
        return None
    if show_missing(show_id):
        return jsonify({"error": "Show not found in external API"}), 404  # 404 Not Found
    return jsonify({"error": "The TVMaze service is not available. Try again later."}), 503  # 503 Service Unavailable

@app.route("/api/shows/<int:show_id>/reviews", methods=["GET"])
def api_get_reviews(show_id):
    """READ: Get all reviews for a specific show."""
    error_page = show_error(show_id)
    if error_page:
        return error_page

    reviews = [review_view(doc) for doc in db.get_reviews(show_id)]
    return jsonify(reviews), 200  # 200 OK

@app.route("/api/shows/<int:show_id>/reviews/<review_id>", methods=["GET"])
def api_get_review(show_id, review_id):
    """READ: Get a specific review."""
    doc = find_review(show_id, review_id)
    if not doc:
        return jsonify({"error": "Review not found"}), 404  # 404 Not Found
    return jsonify(review_view(doc)), 200  # 200 OK

@app.route("/api/shows/<int:show_id>/reviews", methods=["POST"])
def api_add_review(show_id):
    """CREATE: Add a new review."""
    username = current_user()
    if not username:
        return jsonify({"error": "Authentication required"}), 401  # 401 Unauthorized

    rating, text, error = read_json_review()
    if error:
        return jsonify({"error": error}), 400  # 400 Bad Request

    # The review must point at a real show.
    error_page = show_error(show_id)
    if error_page:
        return error_page

    # Check if user already has a review for this show
    mine = [doc for doc in db.get_reviews(show_id) if doc.get("username") == username]
    if mine:
        return jsonify({"error": "You have already reviewed this show. Use PUT to update."}), 409  # 409 Conflict

    db.add_review(show_id, username, rating, text)

    created_doc = next(
        (doc for doc in db.get_reviews(show_id) if doc.get("username") == username), None
    )
    if not created_doc:
        return jsonify({"error": "Could not save review to database"}), 500  # 500 Internal Server Error

    response = jsonify(review_view(created_doc))
    response.status_code = 201  # 201 Created
    response.headers["Location"] = "/api/shows/%d/reviews/%s" % (show_id, created_doc["id"])
    return response

@app.route("/api/shows/<int:show_id>/reviews/<review_id>", methods=["PUT"])
def api_update_review(show_id, review_id):
    """UPDATE: Modify an existing review."""
    username = current_user()
    if not username:
        return jsonify({"error": "Authentication required"}), 401  # 401 Unauthorized

    rating, text, error = read_json_review()
    if error:
        return jsonify({"error": error}), 400  # 400 Bad Request

    # The review must belong to the show in the URL.
    doc = find_review(show_id, review_id)
    if not doc:
        return jsonify({"error": "Review not found"}), 404  # 404 Not Found
    if doc.get("username") != username:
        return jsonify({"error": "You can only update your own review"}), 403  # 403 Forbidden

    result = db.update_review(doc["id"], username, rating, text)

    if result == "not_found":
        return jsonify({"error": "Review not found"}), 404  # 404 Not Found
    if result == "forbidden":
        return jsonify({"error": "You can only update your own review"}), 403  # 403 Forbidden
    if result != "ok":
        return jsonify({"error": "Database error while updating"}), 500  # 500 Internal Server Error

    return jsonify(review_view(find_review(show_id, review_id))), 200  # 200 OK

@app.route("/api/shows/<int:show_id>/reviews/<review_id>", methods=["DELETE"])
def api_delete_review(show_id, review_id):
    """DELETE: Remove a review."""
    username = current_user()
    if not username:
        return jsonify({"error": "Authentication required"}), 401  # 401 Unauthorized

    # The review must belong to the show in the URL.
    doc = find_review(show_id, review_id)
    if not doc:
        return jsonify({"error": "Review not found"}), 404  # 404 Not Found
    if doc.get("username") != username:
        return jsonify({"error": "You can only delete your own review"}), 403  # 403 Forbidden

    result = db.delete_review(doc["id"], username)

    if result == "not_found":
        return jsonify({"error": "Review not found"}), 404  # 404 Not Found
    if result == "forbidden":
        return jsonify({"error": "You can only delete your own review"}), 403  # 403 Forbidden
    if result != "ok":
        return jsonify({"error": "Database error while deleting"}), 500  # 500 Internal Server Error

    return jsonify({"message": "Review deleted successfully"}), 200  # 200 OK


#JSON Error
@app.errorhandler(404)
def handle_not_found(error):
    if request.path.startswith("/api"):
        return jsonify({"error": "Not found"}), 404  # 404 Not Found
    return "Page not found. <a href='/shows'>Back to search</a>", 404

@app.errorhandler(405)
def handle_bad_method(error):
    if request.path.startswith("/api"):
        return jsonify({"error": "Method not allowed"}), 405  # 405 Method Not Allowed
    return "Method not allowed.", 405

@app.errorhandler(500)
def handle_server_error(error):
    if request.path.startswith("/api"):
        return jsonify({"error": "Internal server error"}), 500  # 500 Internal Server Error
    return "Something went wrong. Try again.", 500


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
