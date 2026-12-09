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

def delete_review(review_id):
    ref = db.collection(REVIEWS).document(review_id)
    if not ref.get().exists:
        return False
    ref.delete()
    return True

# TODO: get all reviews for a show

# TODO: get one review by ID

# TODO: update a reviwew
