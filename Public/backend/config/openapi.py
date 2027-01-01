from typing import Any


def exclude_wagtail_routes(
    endpoints: list[tuple[str, str, str, Any]],
) -> list[tuple[str, str, str, Any]]:
    return [endpoint for endpoint in endpoints if not endpoint[0].startswith(("/api/v2/", "/cms/"))]
