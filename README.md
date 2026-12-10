# ECS781P Cloud Computing Mini Project

**Module:** ECS781P Cloud Computing  
**Group Number:** Group 30 
**Submission Date:** 10 December 2026  

## Team Members
* Mukhtaar Aden Ismail - ec261116
* Mohamed Abdi Moalin Abdullahi - ec26943
* Muhammad Waleed Masood - ec261090
* Muhammad Faizan Tariq - ec261100 
* Gibran Anwar Mather - ec261056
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
  * **Secure Traffic:** The application is configured to be served securely over HTTPS via an Nginx reverse proxy with a self-signed certificate.
  * **Password Security:** User passwords are never stored in plain text. They are hashed using a cryptographic library before being saved to the database.
  * **Access Management:** The app uses Flask session tokens to manage user logins. Private features (like writing or editing reviews) are restricted to authenticated users.
  * **Database Role Policies:** A dedicated service account (`tv-review-app`) is used with the **Cloud Datastore User** role, granting only the minimum permissions needed to read and write Firestore data. This follows the principle of least privilege and isolates the database from other cloud resources.

## Technology Stack
* **Backend:** Python, Flask, Gunicorn
* **Database:** Google Cloud Firestore
* **External API:** TVMaze API
* **Containerisation:** Docker, Docker Compose
* **Reverse Proxy:** Nginx (HTTPS termination)

## Prerequisites
To run this project locally, you will need:
* Python 3.9 or higher
* `pip` (Python package manager)
* Docker and Docker Compose
* Google Cloud Firestore service account key

## Local Setup and Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.qmul.ac.uk/ec261116/ECS781P-PROJECT.git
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

## Docker Deployment (Ubuntu 22.04 GCP VM)

### 1. Install Docker and Docker Compose

The default Ubuntu packages do not include the Docker Compose plugin, so add Docker's official repository first:

```bash
# Install prerequisites
sudo apt update
sudo apt install -y ca-certificates curl

# Add Docker's official GPG key
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc

# Add the Docker repository
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu \
  $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Install Docker Engine and the Compose plugin
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# Start and enable the Docker daemon
sudo systemctl start docker
sudo systemctl enable docker
```

### 2. Add your user to the docker group

This avoids needing `sudo` for every Docker command:

```bash
sudo usermod -aG docker $USER
newgrp docker
```

### 3. Clone the repository

```bash
git clone https://github.qmul.ac.uk/ec261116/ECS781P-PROJECT.git
cd ECS781P-PROJECT
```

### 4. Set up the service account with role-based access

The app uses a dedicated service account with limited permissions instead of the VM's default one. This follows the principle of least privilege.

**Create the service account:**

1. Go to [IAM & Admin > Service Accounts](https://console.cloud.google.com/iam-admin/serviceaccounts) in the GCP Console
2. Click **+ CREATE SERVICE ACCOUNT**
3. Name it `tv-review-app`
4. Click **CREATE** (skip optional grants)

**Grant the minimum required role:**

1. Click on the `tv-review-app` service account
2. Go to the **PRINCIPAL ACCESS** tab
3. Click **+ GRANT ACCESS**
4. Set role to **Cloud Datastore User** (allows read/write to Firestore only)
5. Click **SAVE**

**Attach the service account to the VM:**

1. Go to **Compute Engine > VM instances**
2. Click on your instance name
3. Click **EDIT** at the top
4. Scroll to **Service accounts**
5. Select `tv-review-app` instead of the default
6. Set access to **Allow access to all Cloud APIs**
7. Click **SAVE**

The VM will need to be restarted for the change to take effect.

### 5. Create the environment file

Create a `.env` file in the project root with your Firestore project ID:

```
GOOGLE_CLOUD_PROJECT=your-gcp-project-id
```

The app authenticates via the `tv-review-app` service account attached to the VM. No service account JSON key file is needed.

### 6. Generate SSL certificates

Run the certificate generation script to create a self-signed certificate for HTTPS:

```bash
chmod +x nginx/ssl/generate-certs.sh
./nginx/ssl/generate-certs.sh
```

### 7. Build and start the containers

```bash
docker compose up -d --build
```

This starts two containers:
* **web**: The Flask app served by Gunicorn on port 5000
* **proxy**: Nginx reverse proxy handling HTTPS on ports 80 and 443

Both containers use host networking so the web container can reach the GCP metadata server for Firestore credentials.

### 8. Open firewall rules

Make sure ports 80 and 443 are open on your GCP VM:

```bash
# Via GCP Console: VPC network > Firewall rules
# Or via gcloud CLI:
gcloud compute firewall-rules create allow-http-https \
    --allow=tcp:80,tcp:443 \
    --target-tags=http-server
```

### 9. Access the application

Open your browser and navigate to:

```
https://<your-vm-external-ip>
```

Since the certificate is self-signed, your browser will show a security warning. Click "Advanced" and proceed to the site.

### Useful Docker commands

```bash
# View running containers
docker compose ps

# View logs
docker compose logs -f

# Stop all containers
docker compose down

# Rebuild after code changes
docker compose up -d --build
```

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

