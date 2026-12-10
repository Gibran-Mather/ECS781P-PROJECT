#!/bin/bash
# End-to-end check of both load balancers. Run from anywhere with kubectl configured.

CERT="$(dirname "$0")/../nginx/ssl/cert.pem"
HOST=tv-review.local
N=40
fails=0

pass() { echo "PASS  $1"; }
fail() { echo "FAIL  $1"; fails=$((fails + 1)); }
code() { curl -s -o /dev/null -w '%{http_code}' --max-time 10 "$@"; }
lb_ip() { kubectl get svc "$@" -o jsonpath='{.status.loadBalancer.ingress[0].ip}' 2>/dev/null; }

kubectl rollout status deployment/tv-review-web --timeout=120s >/dev/null \
    && pass "app pods are ready" || { fail "app pods are not ready"; kubectl get pods -l app=tv-review; exit 1; }

endpoints=$(kubectl get endpoints tv-review-service -o jsonpath='{.subsets[*].addresses[*].ip}')
[ -n "$endpoints" ] && pass "service endpoints: $endpoints" || fail "service has no endpoints"

IP=$(lb_ip tv-review-service)
if [ -z "$IP" ]; then
    fail "tv-review-service has no external IP"
else
    marker="smoke-$(date +%s)"
    ok=0
    for _ in $(seq $N); do
        [ "$(code "http://$IP/shows?t=$marker")" = 200 ] && ok=$((ok + 1))
    done
    [ $ok -eq $N ] && pass "HTTP $IP: $ok/$N returned 200" || fail "HTTP $IP: only $ok/$N returned 200"

    # Count which pods served the marked requests, using the Gunicorn access logs.
    sleep 3
    serving=0
    for pod in $(kubectl get pods -l app=tv-review -o name); do
        hits=$(kubectl logs "$pod" --since=5m | grep -c "$marker")
        echo "      $pod served $hits"
        [ "$hits" -gt 0 ] && serving=$((serving + 1))
    done
    [ $serving -ge 2 ] && pass "traffic is balanced across $serving pods" || fail "only $serving pod served traffic"

    api=$(code "http://$IP/api/shows/1/reviews")
    [ "$api" = 200 ] && pass "Firestore read works" || fail "reviews API returned $api (check Workload Identity and logs)"
fi

ING=$(lb_ip -n ingress-nginx ingress-nginx-controller)
if [ -z "$ING" ]; then
    echo "SKIP  no ingress controller IP, HTTPS not tested"
elif [ ! -f "$CERT" ]; then
    fail "$CERT not found, cannot verify HTTPS"
else
    https=$(code --cacert "$CERT" --resolve "$HOST:443:$ING" "https://$HOST/shows")
    [ "$https" = 200 ] && pass "HTTPS $ING returns 200 with your certificate" \
        || fail "HTTPS $ING failed (status $https; 000 means connection or certificate error)"
fi

echo
[ $fails -eq 0 ] && echo "All checks passed." || echo "$fails check(s) failed."
exit $((fails > 0))