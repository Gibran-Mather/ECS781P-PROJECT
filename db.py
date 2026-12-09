from google.cloud import firestore
<<<<<<< HEAD

USERS = "users"
REVIEWS = "reviews"

_client = None


def get_db():
    global _client
    if _client is None:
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
=======
from google.api_core.exceptions import Conflict, NotFound

db = firestore.Client() #connect to  firestore database in our cloud


USERS = "users"
REVIEWS = "reviews"
# Functions that handle the user
def get_user(username):
  doc = db.collection(USERS).document(username).get()
  if not doc.exists:
        return None
  return doc.to_dict()

def add_user(username, password):
  try:
    db.collection(USERS).document(username).create({
        "username": username,
        "password": password,
    })
    return True
  except Conflict:
    return False

def add_review(show_id, username, rating, text):
   ref = db.collection(REVIEWS).add({
      "show_id": show_id,
      "username": username,
      "rating": rating,
      "text": text,
   })[1]
   return ref.id
>>>>>>> be69a452c10f0f708325862e5db48eb8d4966e73


def delete_review(review_id, username):
    try:
<<<<<<< HEAD
        ref = get_db().collection(REVIEWS).document(review_id)
=======
        ref = db.collection(REVIEWS).document(review_id)
>>>>>>> be69a452c10f0f708325862e5db48eb8d4966e73
        snapshot = ref.get()
        if not snapshot.exists:
            return "not_found"
        if snapshot.to_dict().get("username") != username:
            return "forbidden"
        ref.delete()
        return "ok"
    except Exception:
        return "error"

<<<<<<< HEAD

def get_reviews(show_id):
    docs = get_db().collection(REVIEWS).where("show_id", "==", show_id).stream()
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
=======
def get_reviews(show_id):
  docs = db.collection(REVIEWS).where("show_id", "==", show_id).stream()
  reviews = []
  for doc in docs:
    review = doc.to_dict()
    review ["id"] = doc.id
    reviews.append(review)
  return reviews
    

def get_review(review_id):
  doc = db.collection(REVIEWS).document(review_id).get()
  if not doc.exists:
        return None
  review = doc.to_dict()
  review["id"] = doc.id
  return review
>>>>>>> be69a452c10f0f708325862e5db48eb8d4966e73


def update_review(review_id, username, rating, text):
    try:
<<<<<<< HEAD
        ref = get_db().collection(REVIEWS).document(review_id)
=======
        ref = db.collection(REVIEWS).document(review_id)
>>>>>>> be69a452c10f0f708325862e5db48eb8d4966e73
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
