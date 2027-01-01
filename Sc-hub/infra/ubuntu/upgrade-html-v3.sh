#!/bin/sh
set -eu
cd "$(dirname "$0")"
launcher=/usr/local/sbin/sc-hub-agent
backup=/root/sc-hub-before-html-v3
image=sc-hub-runner:html-v3
test "$(id -u)" = 0
test ! -e "$backup"
sed 's/sc-hub-runner:feed-transport$/sc-hub-runner:html-v2/' launch-feed.sh | cmp "$launcher" -
docker image inspect sc-hub-runner:html-v2 >/dev/null
if docker image inspect "$image" >/dev/null 2>&1; then exit 1; fi
stage=$(mktemp -d /root/sc-hub-html.XXXXXXXX)
install -m 0644 extraction.py catalogue.py html_review.py "$stage/"
cd "$stage"
printf '%s\n' 'FROM sc-hub-runner:html-v2' 'COPY extraction.py catalogue.py html_review.py /app/' 'USER 65532:65532' > Dockerfile
docker build --pull=false --network none -t "$image" .
docker run --rm -i --pull never --network none --read-only --cap-drop ALL --security-opt no-new-privileges "$image" python -B - <<'PY'
import html_review, agent_v2
from inspect import signature
assert agent_v2.isolated()
assert callable(html_review.replay)
assert 'review_target' in signature(html_review.collect).parameters
PY
sed 's/sc-hub-runner:html-v2$/sc-hub-runner:html-v3/' "$launcher" > launch
grep -q 'sc-hub-runner:html-v3$' launch
sh -n launch
cp -p "$launcher" "$backup"
install -m 0755 launch "$launcher.next"
mv "$launcher.next" "$launcher"
echo HTML_V3_READY
