# ECS781P Cloud Computing Mini Project

**Module:** ECS781P Cloud Computing  
**Group Number:** Group 30 
**Submission Date:** 10 December 2026  

## Team Members
* Mukhtaar Aden Ismail - ec261116
* Mohamed Abdi Moalin Abdullahi - ec26943
* Muhammad Waleed Masood - ec261090
* Muhammad Faizan Tariq - ec261100 
(ADD OTHERS TOO)

## Project Overview
This application is a television programme review platform. It allows users to search for TV shows, view their details, and leave ratings and reviews. The app uses the public TVMaze API to fetch live show data and summaries. Users can create accounts, log in, and manage their reviews using a cloud-hosted Firestore database. 

## Core Requirements (Part 1)
1. **Dynamic REST API:** The application provides a full set of CRUD (Create, Read, Update, Delete) operations for user reviews. It returns appropriate HTTP status codes and handles form data securely.
2. **External API Integration:** Integrates with the TVMaze public API to fetch show details, images, and categories.
3. **Cloud Database Persistence:** Uses Google Cloud Firestore to store user accounts and data.
4. **Documentation:** This README file and code comments explain the project structure, features, and how to run it.

## Advanced Features (Part 2)
* **Task 2: Security and Access Management:** 
  * **Secure Traffic:** The application is configured to be served securely over HTTPS.
  * **Password Security:** User passwords are never stored in plain text. They are hashed using a cryptographic library before being saved to the database.
  * **Access Management:** The app uses Flask session tokens to manage user logins. Private features (like writing or editing reviews) are restricted to authenticated users.
  * **Database Protection:** The application checks ownership before allowing updates or deletions. Users can only edit or delete their own reviews; attempts to modify another user's review are blocked and return an error.

## Technology Stack
* **Backend:** Python, Flask
* **Database:** Google Cloud Firestore
* **External API:** TVMaze API

## Prerequisites
To run this project locally, you will need:
* Python 3.9 or higher
* `pip` (Python package manager)
* Google Cloud SDK (for local Firestore credentials)

## Local Setup and Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.qmul.ac.uk/ec26943/ECS781P-PROJECT.git
   cd ECS781P-PROJECT
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application:**
   ```bash
   python app.py
   ```
   The app will be available locally at `http://127.0.0.1:5000`.

## Application Routes

### User Authentication
* `GET /` and `POST /` - Login page. Authenticates the user and creates a session.
* `GET /signup` and `POST /signup` - Registration page. Creates a new user with a hashed password.
* `GET /logout` - Clears the session and logs the user out.

### Show and Review Management
* `GET /shows` - The main search page to find TV programmes.
* `GET /show/<show_id>` - Displays the show details fetched from TVMaze and lists all reviews.
* `POST /show/<show_id>/review` - Adds a new review or updates an existing one for the logged-in user.
* `POST /show/<show_id>/review/<review_id>/update` - Updates a specific review (restricted to the review owner).
* `POST /show/<show_id>/review/<review_id>/delete` - Deletes a specific review (restricted to the review owner).

## Video Presentation
The video demonstration can be found at the following link:

