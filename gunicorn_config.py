# Gunicorn configuration for production deployment.
# Binds to all interfaces so Nginx can reach it inside the Docker network.

bind = "0.0.0.0:5000"
workers = 4
timeout = 120
accesslog = "-"
errorlog = "-"