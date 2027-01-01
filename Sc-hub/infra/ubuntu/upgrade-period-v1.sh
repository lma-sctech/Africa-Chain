#!/bin/sh
set -eu
cd "$(dirname "$0")"
launcher=/usr/local/sbin/sc-hub-agent
backup=/root/sc-hub-before-period-v1
image=sc-hub-runner:period-v1
test "$(id -u)" = 0
test ! -e "$backup"
sed 's/sc-hub-runner:feed-transport$/sc-hub-runner:html-v4/' launch-feed.sh | cmp "$launcher" -
docker image inspect sc-hub-runner:html-v4 >/dev/null
if docker image inspect "$image" >/dev/null 2>&1; then exit 1; fi
stage=$(mktemp -d /root/sc-hub-html.XXXXXXXX)
install -m 0644 feeds.py catalogue.py "$stage/"
cd "$stage"
printf '%s\n' 'FROM sc-hub-runner:html-v4' 'COPY feeds.py catalogue.py /app/' 'USER 65532:65532' > Dockerfile
docker build --pull=false --network none -t "$image" .
docker run --rm -i --pull never --network none --read-only --cap-drop ALL --security-opt no-new-privileges "$image" python -B - <<'PY'
import feeds, agent_v2, catalogue
from zoneinfo import ZoneInfo
from inspect import signature
assert agent_v2.isolated()
assert ZoneInfo("Africa/Casablanca")
assert "stats" in signature(feeds.parse_feed).parameters
assert "review_target" in signature(catalogue.collect).parameters
PY
sed 's/sc-hub-runner:html-v4$/sc-hub-runner:period-v1/' "$launcher" > launch
grep -q 'sc-hub-runner:period-v1$' launch
sh -n launch
cp -p "$launcher" "$backup"
install -m 0755 launch "$launcher.next"
mv "$launcher.next" "$launcher"
echo PERIOD_V1_READY
