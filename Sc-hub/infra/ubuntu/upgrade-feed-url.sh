#!/bin/bash
# Replace only the review agent, reader. Leave the gateway and pipe untouched.
set -euo pipefail
cd "$(dirname "$0")"
test "$(id -u)" = 0
base=/var/lib/sc-hub-links/feeds
launcher=/usr/local/sbin/sc-hub-agent
backup=/root/sc-hub-before-feed-url-v1
image=sc-hub-runner:feed-url-v1
services=(sc-hub-feed-reader)
rollback() {
    trap - ERR
    for name in "${services[@]}"; do
        if docker inspect "$name.pre-feed-url" >/dev/null 2>&1; then
            if [[ $(docker inspect -f '{{.Config.Image}}' "$name" 2>/dev/null || true) == "$image" ]]; then
                docker stop "$name"
                docker rename "$name" "$name.stopped-feed-url"
            fi
            docker rename "$name.pre-feed-url" "$name"
            docker start "$name"
        fi
    done
    install -m755 "$backup/launcher" "$launcher"
}
if [[ ${1:-} == rollback ]]; then
    test -f "$backup/launcher"
    rollback
    exit
fi
test ! -e "$backup"
test -S "$base/gateway/connect.sock"
sed 's/sc-hub-runner:feed-transport$/sc-hub-runner:period-v1/' launch-feed.sh | cmp "$launcher" -
for name in "${services[@]}"; do
    test "$(docker inspect -f '{{.Config.Image}}' "$name")" = sc-hub-runner:html-v4
    if docker inspect "$name.pre-feed-url" >/dev/null 2>&1; then exit 1; fi
done
stage=$(mktemp -d /root/sc-hub-feed-url.XXXXXXXX)
install -m644 agent_v2.py feed_transport.py url_review.py "$stage/"
install -m755 upgrade-feed-url.sh "$stage/"
cd "$stage"
printf '%s\n' 'FROM sc-hub-runner:period-v1' 'COPY agent_v2.py feed_transport.py url_review.py /app/' 'USER 65532:65532' > Dockerfile
docker build --pull=false --network none -t "$image" .
docker run --rm --pull never --network none --read-only --cap-drop ALL "$image" python -B -c 'import agent_v2, feed_transport, protego; assert agent_v2.isolated()'
sed 's/sc-hub-runner:period-v1$/sc-hub-runner:feed-url-v1/' "$launcher" > launch
grep -q 'sc-hub-runner:feed-url-v1$' launch
sh -n launch
mkdir -m700 "$backup"
cp -p "$launcher" "$backup/launcher"
cp -p upgrade-feed-url.sh "$backup/"
trap rollback ERR
for name in "${services[@]}"; do
    docker rename "$name" "$name.pre-feed-url"
    docker stop "$name.pre-feed-url"
done
common=(--pull never --restart unless-stopped --user 65532:65532 --read-only
 --cap-drop ALL --security-opt no-new-privileges --memory 192m --cpus 0.5
 --pids-limit 48 --log-driver none --label sc-hub.transport=feeds)
docker run -d "${common[@]}" --name sc-hub-feed-reader --network none \
    -v "$base/gateway:/gateway:ro" -v "$base/catalogue:/catalogue" -v "$base/control:/control" \
    "$image" python -B feed_transport.py reader
docker run --rm --pull never --network none --read-only --cap-drop ALL \
    -v "$base/links:/links:ro" -v "$base/catalogue:/catalogue:ro" "$image" python -B -c '
import agent_v2 as a, time, json
for i in range(15):
    try:
        if json.loads(a.local("/health",channel=a.READER))["feed_url"] and "models" in json.loads(a.local("/api/tags")):
            break
    except OSError:
        pass
    time.sleep(1)
else:
    raise RuntimeError("Unavailable")
try:
    a.local("/review",b"{}",channel=a.READER)
except OSError:
    print("Unpermitted review denied")
else:
    raise RuntimeError("Missing grant accepted")
'
install -m755 launch "$launcher.next"
mv "$launcher.next" "$launcher"
trap - ERR
echo FEED_URL_V1_READY
