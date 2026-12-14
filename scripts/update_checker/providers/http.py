from __future__ import annotations

import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def fetch_json(
    url: str, timeout: float, user_agent: str
) -> tuple[object | None, str | None]:
    request = Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": user_agent,
        },
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            return json.loads(response.read(2_000_000)), None
    except HTTPError as error:
        return None, f"HTTP {error.code}: {error.reason}"
    except (TimeoutError, URLError) as error:
        return None, f"network error: {error}"
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        return None, f"invalid JSON response: {error}"
