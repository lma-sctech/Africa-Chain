#!/bin/bash
# Run as root from the dedicated acceptance directory. No changes to the live agent.
set -euo pipefail
export LC_ALL=C
cd "$(dirname "$0")"
test "$(id -u)" = 0
test "$(docker network inspect -f '{{.Internal}}' tor-app)" = true
test "$(docker inspect -f '{{.HostConfig.NetworkMode}}' sc-hub-runner)" = none
image=sc-hub-runner:catalogue-v2
gateway=$(docker inspect -f '{{(index .NetworkSettings.Networks "tor-app").IPAddress}}' tor-gateway)
test -n "$gateway"
work=$(mktemp -d /run/sc-hub-check.XXXXXXXX)
bus="sc-hub-check-${work##*.}"
reader=
capture=
cleanup() {
    if [[ -n $capture ]]; then kill -INT "$capture" 2>/dev/null || true; wait "$capture" || true; fi
    if [[ -n $reader ]]; then docker rm -f "$reader" >/dev/null; fi
    docker volume rm "$bus" >/dev/null
    rm -f "$work/counts"
    rmdir "$work"
}
docker volume create --driver local --opt type=tmpfs --opt device=tmpfs \
  --opt o=uid=65532,gid=65532,mode=0700,size=1m "$bus" >/dev/null
trap cleanup EXIT
common=(--pull never --read-only --user 65532:65532 --cap-drop ALL --pids-limit 32
 --security-opt no-new-privileges --memory 256m --log-driver none --tmpfs /tmp:rw,nosuid,nodev,size=16m
 -v "$PWD/reader.py:/app/reader.py:ro" -v "$PWD/reader_check.py:/app/reader_check.py:ro")
docker run --rm "${common[@]}" --network none -v "$PWD/feed_tls.py:/app/feed_tls.py:ro" \
 "$image" python -B feed_tls.py
reader=$(docker run -d "${common[@]}" --network tor-app --add-host "tor-gateway:$gateway" \
 -e "CHECK_GATEWAY=$gateway" -v "$bus:/catalogue" "$image" python -B reader_check.py serve)
pid=$(docker inspect -f '{{.State.Pid}}' "$reader")
test "$pid" -gt 1
# Count only DNS traffic of this test reader, never inspect any shared gateway traffic.
nsenter -t "$pid" -n tcpdump -n -i any -s 64 -w /dev/null 'port 53 or port 853' 2>"$work/counts" &
capture=$!
for n in {1..40}; do
    if grep -q 'listening on' "$work/counts" && docker exec "$reader" test -S /catalogue/reader.sock; then break; fi
    sleep .2
done
grep -q 'listening on' "$work/counts"
kill -0 "$capture"
check_reader() {
    docker run --rm "${common[@]}" --network none -v "$bus:/catalogue:ro" \
      "$image" python -B reader_check.py "$1"
}
check_reader online
check_reader dns_failure
docker network disconnect tor-app "$reader"
test "$(docker inspect -f '{{len .NetworkSettings.Networks}}' "$reader")" = 0
check_reader disconnected
for n in {1..30}; do
    if docker exec "$reader" test -f /catalogue/passed; then break; fi
    sleep .2
done
docker exec "$reader" test -f /catalogue/passed
kill -INT "$capture"
wait "$capture"
capture=
grep -qx '0 packets captured' "$work/counts"
grep -qx '0 packets received by filter' "$work/counts"
grep -qx '0 packets dropped by kernel' "$work/counts"
echo 'PASS: v2 socket, fixed HTTPS, DNS failure, reader network loss, no port 53/853 traffic in reader'
