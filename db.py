from google.cloud import firestore

db = firestore.Client() #connect to  firestore databasee in our cloud

# Functions that handle the user
def get_user(username):
  doc = database.collection("users").document(username).set({
      if doc.exists:
        return doc.to_dict()
    return None
    })

def add_user(username, password):
  database.collection("users").document(username).set({
            "username": username,
        "password": password,
    })

# Need to add the functions that handle reviews
    

