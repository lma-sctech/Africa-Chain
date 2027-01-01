#!/bin/sh
set -eu
cd "$(dirname "$0")"
launcher=/usr/local/sbin/sc-hub-agent
backup=/root/sc-hub-before-html-v1
image=sc-hub-runner:html-v1
test "$(id -u)" = 0
test ! -e "$backup"
cmp "$launcher" launch-feed.sh
docker image inspect sc-hub-runner:feed-transport >/dev/null
if docker image inspect "$image" >/dev/null 2>&1; then exit 1; fi
stage=$(mktemp -d /root/sc-hub-html.XXXXXXXX)
install -m 0644 agent_v2.py html_review.py "$stage/"
cd "$stage"
printf '%s\n' 'FROM sc-hub-runner:feed-transport' 'COPY agent_v2.py html_review.py /app/' 'USER 65532:65532' > Dockerfile
docker build --pull=false --network none -t "$image" .
docker run --rm --pull never --network none --read-only --cap-drop ALL --security-opt no-new-privileges "$image" python -B -c 'import html_review, agent_v2; assert agent_v2.isolated()'
sed 's/sc-hub-runner:feed-transport$/sc-hub-runner:html-v1/' "$launcher" > launch
grep -q 'sc-hub-runner:html-v1$' launch
sh -n launch
cp -p "$launcher" "$backup"
install -m 0755 launch "$launcher.next"
mv "$launcher.next" "$launcher"
echo HTML_READY
