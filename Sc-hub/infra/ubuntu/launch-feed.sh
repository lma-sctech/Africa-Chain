#!/bin/sh
set -eu
base=/var/lib/sc-hub-links/feeds
exec /usr/bin/docker run --rm -i --pull=never --name sc-hub-runner \
  --network none --user 65532:65532 --cap-drop ALL --security-opt no-new-privileges \
  --mount type=bind,src="$base/links",dst=/links,readonly \
  --mount type=bind,src="$base/catalogue",dst=/catalogue,readonly \
  --log-driver local --log-opt max-size=1m --log-opt max-file=2 \
  --read-only --tmpfs /tmp:rw,nosuid,nodev,size=128m,mode=1777 \
  --pids-limit 128 --memory 768m --init sc-hub-runner:feed-transport
