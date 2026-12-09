from google.cloud import firestore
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
    db.collection(USERS).document(username).set({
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


def delete_review(review_id, username):
    try:
        ref = db.collection(REVIEWS).document(review_id)
        snapshot = ref.get()
        if not snapshot.exists:
            return "not_found"
        if snapshot.to_dict().get("username") != username:
            return "forbidden"
        ref.delete()
        return "ok"
    except Exception:
        return "error"

# TODO: get all reviews for a show
def get_reviews(show_id):
  docs = db.collection(REVIEWS).where("show_id", "==", show_id).stream()
  reviews = []
  for doc in docs:
    review = doc.to_dict()
    review ["id"] = doc.id
    reviews.append(review)
  return reviews
    

# TODO: get one review by ID
def get_REVIEW(show_id):
  doc = db.collection(REVIEWS).document(review_id).get()
      if not doc.exists:
        return None
    review = doc.to_dict()
    review["id"] = doc.id
    return review


# TODO: update a review
def update_review(review_id, username, rating, text):
    try:
        ref = db.collection(REVIEWS).document(review_id)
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
