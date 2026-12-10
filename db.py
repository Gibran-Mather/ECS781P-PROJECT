from google.cloud import firestore
from google.oauth2 import service_account
import google.auth
import google.auth.transport
import os

USERS = "users"
REVIEWS = "reviews"

_client = None


def get_db():
    global _client
    if _client is None:
        # Use workload identity with the correct scopes for Firestore
        try:
            credentials, project = google.auth.default(
                scopes=["https://www.googleapis.com/auth/datastore"]
            )
            _client = firestore.Client(credentials=credentials, project=project)
        except Exception:
            _client = firestore.Client()
    return _client


def get_user(username):
    doc = get_db().collection(USERS).document(username).get()
    if not doc.exists:
        return None
    return doc.to_dict()

def add_user(username, password):
    try:
        get_db().collection(USERS).document(username).set({
            "username": username,
            "password": password,
        })
        return True
    except Exception:
        return False

def add_review(show_id, username, rating, text):
    ref = get_db().collection(REVIEWS).add({
        "show_id": show_id,
        "username": username,
        "rating": rating,
        "text": text,
    })[1]
    return ref.id


def delete_review(review_id, username):
    try:
        ref = get_db().collection(REVIEWS).document(review_id)
        snapshot = ref.get()
        if not snapshot.exists:
            return "not_found"
        if snapshot.to_dict().get("username") != username:
            return "forbidden"
        ref.delete()
        return "ok"
    except Exception:
        return "error"

def get_reviews(show_id):
    docs = (
        get_db()
        .collection(REVIEWS)
        .where(filter=firestore.FieldFilter("show_id", "==", show_id))
        .stream()
    )
    reviews = []
    for doc in docs:
        review = doc.to_dict()
        review["id"] = doc.id
        reviews.append(review)
    return reviews

def get_review(review_id):
    doc = get_db().collection(REVIEWS).document(review_id).get()
    if not doc.exists:
        return None
    review = doc.to_dict()
    review["id"] = doc.id
    return review


def update_review(review_id, username, rating, text):
    try:
        ref = get_db().collection(REVIEWS).document(review_id)
        snapshot = ref.get()
        if not snapshot.exists:
            return "not_found"
        if snapshot.to_dict().get("username") != username:
            return "forbidden"
        ref.update({
            "rating": rating,
            "text": text,
        })
        return "ok"
    except Exception:
        return "error"
