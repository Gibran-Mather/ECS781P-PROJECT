#!/bin/bash
# Generate load and check that the HPA adds pods.
# Usage: ./k8s/autoscale-test.sh [seconds] [concurrency]

DURATION=${1:-180}
CONCURRENCY=${2:-50}

IP=$(kubectl get svc tv-review-service -o jsonpath='{.status.loadBalancer.ingress[0].ip}')
[ -n "$IP" ] || { echo "FAIL  tv-review-service has no external IP"; exit 1; }

replicas() { kubectl get deployment tv-review-web -o jsonpath='{.status.readyReplicas}'; }

start=$(replicas)
peak=${start:-0}
echo "Starting with ${start:-0} ready pods. Sending load to http://$IP/shows for ${DURATION}s..."

end=$((SECONDS + DURATION))
for _ in $(seq "$CONCURRENCY"); do
    while [ $SECONDS -lt $end ]; do
        curl -s -o /dev/null --max-time 10 "http://$IP/shows"
    done &
done
trap 'kill $(jobs -p) 2>/dev/null' EXIT

while [ $SECONDS -lt $end ]; do
    sleep 15
    now=$(replicas)
    [ "${now:-0}" -gt "$peak" ] && peak=$now
    kubectl get hpa tv-review-hpa --no-headers
done
wait

echo
kubectl get pods -l app=tv-review
if [ "$peak" -gt "${start:-0}" ]; then
    echo "PASS  scaled from ${start:-0} to $peak ready pods"
else
    echo "FAIL  no scale-up seen (run: kubectl describe hpa tv-review-hpa)"
    exit 1
fi
