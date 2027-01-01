#!/bin/bash
# Start fixed local relays before enabling the isolated collector.
set -euo pipefail
base=/var/lib/sc-hub-links
install -d -m755 -o root -g root "$base"
common=(--pull never --restart unless-stopped --user 65532:65532 --read-only
 --cap-drop ALL --security-opt no-new-privileges --memory 80m --cpus 0.25
 --pids-limit 32 --log-driver local --log-opt max-size=1m --log-opt max-file=2)
for role in local diagnostic; do
    if [[ $role == local ]]; then
        net=host
        dir=links
        socket=local.sock
    else
        net=tor-app
        dir=checks
        socket=test.sock
        test "$(docker network inspect -f '{{.Internal}}' "$net")" = true
    fi
    install -d -m700 -o 65532 -g 65532 "$base/$dir"
    name=sc-hub-$role
    if docker container inspect "$name" >/dev/null 2>&1; then
        test "$(docker inspect -f '{{index .Config.Labels "sc-hub.role"}}' "$name")" = "$role"
        docker stop "$name" >/dev/null
        docker rm "$name" >/dev/null
    fi
    docker run -d "${common[@]}" --network "$net" --name "$name" --label sc-hub.role="$role" \
        -v "$base/$dir:/$dir" sc-hub-runner:catalogue-v2 python private_link.py "$role"
    for attempt in {1..30}; do
        if docker exec "$name" test -S "/$dir/$socket"; then
            break
        fi
        sleep 1
    done
    docker exec "$name" test -S "/$dir/$socket"
done
