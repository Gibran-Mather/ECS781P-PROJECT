#!/bin/bash
# Generate a self-signed SSL certificate for local/demo HTTPS.
# Run this before starting Docker Compose.

set -e

CERT_DIR="$(dirname "$0")"
CERT_FILE="$CERT_DIR/cert.pem"
KEY_FILE="$CERT_DIR/key.pem"

# Skip if certificates already exist
if [ -f "$CERT_FILE" ] && [ -f "$KEY_FILE" ]; then
    echo "Certificates already exist. Skipping generation."
    exit 0
fi

echo "Generating self-signed certificate..."

openssl req -x509 -newkey rsa:2048 -nodes \
    -keyout "$KEY_FILE" \
    -out "$CERT_FILE" \
    -days 365 \
    -subj "/CN=tv-review.local/O=ECS781P Project/C=GB" \
    -addext "subjectAltName=DNS:tv-review.local,DNS:localhost"

echo "Done. Certificates created:"
echo "  $CERT_FILE"
echo "  $KEY_FILE"