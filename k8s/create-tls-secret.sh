#!/bin/bash
# Create a TLS secret for the Kubernetes ingress.
# Run this after generating the self-signed certificate.

set -e

CERT_DIR="$(dirname "$0")/../nginx/ssl"
CERT_FILE="$CERT_DIR/cert.pem"
KEY_FILE="$CERT_DIR/key.pem"

# Check if certificates exist
if [ ! -f "$CERT_FILE" ] || [ ! -f "$KEY_FILE" ]; then
    echo "Certificates not found. Run nginx/ssl/generate-certs.sh first."
    exit 1
fi

# Create the TLS secret in Kubernetes
kubectl create secret tls tv-review-tls \
    --cert="$CERT_FILE" \
    --key="$KEY_FILE" \
    --dry-run=client -o yaml | kubectl apply -f -

echo "TLS secret 'tv-review-tls' created successfully."