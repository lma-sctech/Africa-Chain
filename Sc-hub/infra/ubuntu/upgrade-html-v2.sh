#!/bin/sh
set -eu
cd "$(dirname "$0")"
launcher=/usr/local/sbin/sc-hub-agent
backup=/root/sc-hub-before-html-v2
image=sc-hub-runner:html-v2
test "$(id -u)" = 0
test ! -e "$backup"
sed 's/sc-hub-runner:feed-transport$/sc-hub-runner:html-v1/' launch-feed.sh | cmp "$launcher" -
docker image inspect sc-hub-runner:html-v1 >/dev/null
if docker image inspect "$image" >/dev/null 2>&1; then exit 1; fi
stage=$(mktemp -d /root/sc-hub-html.XXXXXXXX)
install -m 0644 extraction.py catalogue.py html_review.py "$stage/"
cd "$stage"
printf '%s\n' 'FROM sc-hub-runner:html-v1' 'COPY extraction.py catalogue.py html_review.py /app/' 'USER 65532:65532' > Dockerfile
docker build --pull=false --network none -t "$image" .
docker run --rm -i --pull never --network none --read-only --cap-drop ALL --security-opt no-new-privileges "$image" python -B - <<'PY'
import html_review, agent_v2
from extraction import published, article_in_scope
assert agent_v2.isolated()
for raw, expected in [
    ("24 November 2026 Brussels, Belgium", "2026-11-24"),
    ("28 juillet 2026", "2026-07-28"),
    ("18 December 2026", "2026-12-18"),
]:
    assert published(raw).isoformat() == expected
    print(expected)
assert article_in_scope(dict(path="/fr/media/newsroom/2026.aspx",article_root="/fr/media/newsroom/2026/"),
    "/fr/media/newsroom/2026/july/origin-determination-of-remanufactured-and-recycled-goods-wco-publishes-new-study.aspx")
PY
sed 's/sc-hub-runner:html-v1$/sc-hub-runner:html-v2/' "$launcher" > launch
grep -q 'sc-hub-runner:html-v2$' launch
sh -n launch
cp -p "$launcher" "$backup"
install -m 0755 launch "$launcher.next"
mv "$launcher.next" "$launcher"
echo HTML_V2_READY
