from __future__ import annotations

from html.parser import HTMLParser
from urllib.error import HTTPError, URLError
from urllib.parse import unquote, urlsplit
from urllib.request import Request, urlopen

from update_checker.common import Release, ReleaseCheck, Upstream, version_sort_key
from update_checker.providers.http import fetch_json


USER_AGENT = "elementary-overlay-release-check/1.0"


class ReleaseDateParser(HTMLParser):
    """Read the published timestamp from GitHub's release page."""

    def __init__(self) -> None:
        super().__init__()
        self.published_at: str | None = None

    def handle_starttag(
        self, tag: str, attrs: list[tuple[str, str | None]]
    ) -> None:
        if tag.lower() != "relative-time" or self.published_at is not None:
            return

        attributes = dict(attrs)
        self.published_at = attributes.get("datetime")


def fetch_latest_release(upstream: Upstream, timeout: float) -> ReleaseCheck:
    url = f"https://github.com/{upstream.project}/releases/latest"
    request = Request(
        url,
        headers={"Accept": "text/html", "User-Agent": USER_AGENT},
    )

    try:
        with urlopen(request, timeout=timeout) as response:
            final_url = response.geturl()
            page = response.read(500_000).decode("utf-8", errors="replace")
    except HTTPError as error:
        return ReleaseCheck(
            upstream, error=f"HTTP {error.code}: {error.reason}"
        )
    except (TimeoutError, URLError) as error:
        return ReleaseCheck(upstream, error=f"network error: {error}")

    path = urlsplit(final_url).path.rstrip("/")
    if path == f"/{upstream.project}/releases":
        return ReleaseCheck(upstream, has_release=False)

    marker = f"/{upstream.project}/releases/tag/"
    if marker not in path:
        return ReleaseCheck(
            upstream,
            error=f"GitHub did not resolve to a release tag ({final_url})",
        )

    tag = unquote(path.split(marker, maxsplit=1)[1])
    date_parser = ReleaseDateParser()
    date_parser.feed(page)
    return ReleaseCheck(
        upstream,
        tag=tag,
        published_at=date_parser.published_at,
        url=final_url,
    )


def fetch_release_history(
    upstream: Upstream, timeout: float
) -> ReleaseCheck:
    url = (
        f"https://api.github.com/repos/{upstream.project}/releases"
        "?per_page=100"
    )
    payload, error = fetch_json(url, timeout, USER_AGENT)
    if error is not None:
        return ReleaseCheck(upstream, error=error)
    if not isinstance(payload, list):
        return ReleaseCheck(
            upstream, error="unexpected GitHub releases API response"
        )

    releases: list[Release] = []
    for item in payload:
        if not isinstance(item, dict):
            return ReleaseCheck(
                upstream, error="unexpected GitHub release entry"
            )
        if item.get("draft") or item.get("prerelease"):
            continue

        tag = item.get("tag_name")
        if not isinstance(tag, str):
            return ReleaseCheck(
                upstream, error="GitHub release is missing its tag name"
            )
        releases.append(
            Release(
                upstream,
                tag,
                item.get("published_at")
                if isinstance(item.get("published_at"), str)
                else None,
                item.get("html_url")
                if isinstance(item.get("html_url"), str)
                else None,
            )
        )

    if not releases:
        return ReleaseCheck(upstream, has_release=False, match_major=True)

    latest = max(releases, key=lambda release: version_sort_key(release.tag))
    return ReleaseCheck(
        upstream,
        tag=latest.tag,
        published_at=latest.published_at,
        url=latest.url,
        releases=tuple(releases),
        match_major=True,
    )


def fetch(
    upstream: Upstream, timeout: float, *, match_major: bool
) -> ReleaseCheck:
    if match_major:
        return fetch_release_history(upstream, timeout)
    return fetch_latest_release(upstream, timeout)
