#!/bin/bash
# Replace only the review agent, reader and relay. Leave the gateway and pipe untouched.
set -euo pipefail
cd "$(dirname "$0")"
test "$(id -u)" = 0
base=/var/lib/sc-hub-links/feeds
launcher=/usr/local/sbin/sc-hub-agent
backup=/root/sc-hub-before-html-v4
image=sc-hub-runner:html-v4
services=(sc-hub-feed-reader sc-hub-feed-relay)
rollback() {
    trap - ERR
    for name in "${services[@]}"; do
        if docker inspect "$name.pre-v4" >/dev/null 2>&1; then
            if [[ $(docker inspect -f '{{.Config.Image}}' "$name" 2>/dev/null || true) == "$image" ]]; then
                docker stop "$name"
                docker rename "$name" "$name.stopped-v4"
            fi
            docker rename "$name.pre-v4" "$name"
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
sed 's/sc-hub-runner:feed-transport$/sc-hub-runner:html-v3/' launch-feed.sh | cmp "$launcher" -
for name in "${services[@]}"; do
    test "$(docker inspect -f '{{.Config.Image}}' "$name")" = sc-hub-runner:feed-transport
    if docker inspect "$name.pre-v4" >/dev/null 2>&1; then exit 1; fi
done
stage=$(mktemp -d /root/sc-hub-html.XXXXXXXX)
install -m644 agent_v2.py feed_transport.py url_review.py "$stage/"
install -m755 upgrade-html-v4.sh "$stage/"
cd "$stage"
printf '%s\n' 'FROM sc-hub-runner:html-v3' 'COPY agent_v2.py feed_transport.py url_review.py /app/' 'USER 65532:65532' > Dockerfile
docker build --pull=false --network none -t "$image" .
docker run --rm --pull never --network none --read-only --cap-drop ALL "$image" python -B -c 'import agent_v2, feed_transport, protego; assert agent_v2.isolated()'
sed 's/sc-hub-runner:html-v3$/sc-hub-runner:html-v4/' "$launcher" > launch
grep -q 'sc-hub-runner:html-v4$' launch
sh -n launch
mkdir -m700 "$backup"
cp -p "$launcher" "$backup/launcher"
cp -p upgrade-html-v4.sh "$backup/"
trap rollback ERR
for name in "${services[@]}"; do
    docker rename "$name" "$name.pre-v4"
    docker stop "$name.pre-v4"
done
common=(--pull never --restart unless-stopped --user 65532:65532 --read-only
 --cap-drop ALL --security-opt no-new-privileges --memory 192m --cpus 0.5
 --pids-limit 48 --log-driver none --label sc-hub.transport=feeds)
docker run -d "${common[@]}" --name sc-hub-feed-reader --network none \
    -v "$base/gateway:/gateway:ro" -v "$base/catalogue:/catalogue" -v "$base/control:/control" \
    "$image" python -B feed_transport.py reader
docker run -d "${common[@]}" --name sc-hub-feed-relay --network host \
    -v "$base/links:/links" -v "$base/control:/control:ro" "$image" python -B feed_transport.py relay
docker run --rm --pull never --network none --read-only --cap-drop ALL \
    -v "$base/links:/links:ro" -v "$base/catalogue:/catalogue:ro" "$image" python -B -c '
import agent_v2 as a, time, json
for i in range(15):
    try:
        if json.loads(a.local("/health",channel=a.READER))["url_review"] and "models" in json.loads(a.local("/api/tags")):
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
echo HTML_V4_READY
