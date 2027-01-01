#!/bin/bash
# Install only the SC-Hub feed transport. Never reload SSH or alter host routes.
set -euo pipefail
test "$(id -u)" = 0
cd "$(dirname "$0")"
launcher=/usr/local/sbin/sc-hub-agent
backup=/root/sc-hub-before-feed-transport
base=/var/lib/sc-hub-links/feeds
image=sc-hub-runner:feed-transport
if [[ ${1:-} == rollback ]]; then
    test -f "$backup/launcher"
    docker start sc-hub-local sc-hub-diagnostic >/dev/null
    install -m755 "$backup/launcher" "$launcher.previous"
    mv -f "$launcher.previous" "$launcher"
    for name in sc-hub-feed-relay sc-hub-feed-reader sc-hub-feed-pipe; do
        if [[ $(docker inspect -f '{{index .Config.Labels "sc-hub.transport"}}' "$name" 2>/dev/null || :) == feeds ]]; then
            docker rm -f "$name" >/dev/null
        fi
    done
    echo 'Previous launcher restored. Reconnect the application tunnel.'
    exit 0
fi
test ! -e "$backup/launcher"
test -f "$launcher"
grep -q -- '--network none' "$launcher"
test "$(docker network inspect -f '{{.Internal}}' tor-app)" = true
gateway=$(docker inspect -f '{{(index .NetworkSettings.Networks "tor-app").IPAddress}}' tor-gateway)
test -n "$gateway"
sha256sum -c feed.tar.sha256
docker load -i feed.tar
docker run --rm --pull never --network none --read-only --cap-drop ALL "$image" python -B -c 'import feed_transport as f; assert f.isolated()'
install -d -m700 "$backup"
cp -p "$launcher" "$backup/launcher"
install -d -m755 -o root -g root "$base"
for folder in links control catalogue gateway; do
    install -d -m700 -o 65532 -g 65532 "$base/$folder"
done
common=(--pull never --restart unless-stopped --user 65532:65532 --read-only
 --cap-drop ALL --security-opt no-new-privileges --memory 192m --cpus 0.5
 --pids-limit 48 --log-driver none --label sc-hub.transport=feeds)
docker run -d "${common[@]}" --name sc-hub-feed-pipe --network tor-app \
    -e "GATEWAY_IP=$gateway" -v "$base/gateway:/gateway" "$image" python -B feed_transport.py pipe
docker run -d "${common[@]}" --name sc-hub-feed-reader --network none \
    -v "$base/gateway:/gateway:ro" -v "$base/catalogue:/catalogue" -v "$base/control:/control" \
    "$image" python -B feed_transport.py reader
docker run -d "${common[@]}" --name sc-hub-feed-relay --network host \
    -v "$base/links:/links" -v "$base/control:/control:ro" "$image" python -B feed_transport.py relay
for attempt in {1..50}; do
    if [[ -S $base/gateway/connect.sock && -S $base/control/grant.sock && -S $base/links/local.sock && -S $base/catalogue/reader.sock ]]; then break; fi
    sleep .3
done
docker run --rm --pull never --network none --user 65532:65532 --read-only --cap-drop ALL \
    -v "$base/links:/links:ro" -v "$base/catalogue:/catalogue:ro" "$image" python -B -c '
import json,agent_v2 as a
from pathlib import Path
assert a.available() and not Path("/control").exists() and not Path("/gateway").exists()
assert json.loads(a.local("/health",channel=a.READER))["instance"]
try:
    a.read_page("no-grant", "/")
except OSError:
    pass
else:
    raise SystemExit("Missing grant accepted")
assert "models" in json.loads(a.local("/api/tags"))
print("PASS isolated reader, no grant denied, local relay")
'
install -m755 launch-feed.sh "$launcher.next"
sh -n "$launcher.next"
mv -f "$launcher.next" "$launcher"
echo 'Feed launcher ready. Reconnect SC-Hub tunnel.'
