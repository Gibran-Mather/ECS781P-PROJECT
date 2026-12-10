# Dockerfile for the Flask TV review app.
# Uses a slim Python image and runs the app with Gunicorn.

FROM python:3.11-slim

# Set working directory inside the container
WORKDIR /app

# Install dependencies first (cached layer)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . .

# Expose the internal port Gunicorn listens on
EXPOSE 5000

# Run Gunicorn with the production config file
CMD ["gunicorn", "-c", "gunicorn_config.py", "app:app"]