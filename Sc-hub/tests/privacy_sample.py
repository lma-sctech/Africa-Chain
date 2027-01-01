"""Submit synthetic fragments only to the portal. Print no response bodies."""
import re
import sys
from check import call


try:
    marker = sys.argv[1]
    assert re.fullmatch("sample-[0-9a-f]{32}", marker)
    section = dict(name="Atlas", path="/test/", links="a", title="h1", date="time")
    for stamp, expected in (("2026-12-30", True), ("2026-02-30", False)):
        result = call("sources/simulate", {
            "section": section,
            "listing": f'<a href="/test/page">{marker}</a>',
            "detail": f"<h1>{marker}</h1><time>{stamp}</time>",
        })
        assert result["matched"] is expected and marker not in str(result)
finally:
    call("session", method="DELETE")
