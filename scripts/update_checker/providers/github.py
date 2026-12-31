from __future__ import annotations

import re
from html.parser import HTMLParser
from urllib.error import HTTPError, URLError
from urllib.parse import quote, unquote, urlsplit
from urllib.request import Request, urlopen
from xml.etree import ElementTree

from update_checker.common import Release, ReleaseCheck, Upstream, version_sort_key
from update_checker.meson import dependency_changes
from update_checker.providers.http import fetch_json


USER_AGENT = "elementary-overlay-release-check/1.0"


def fetch_default_branch_head(
    upstream: Upstream, timeout: float
) -> tuple[str | None, str | None]:
    feed_url = f"https://github.com/{upstream.project}/commits/HEAD.atom"
    request = Request(
        feed_url,
        headers={"Accept": "application/atom+xml", "User-Agent": USER_AGENT},
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            feed = ElementTree.fromstring(response.read(1_000_000))
    except HTTPError as error:
        return None, f"HTTP {error.code}: {error.reason}"
    except (TimeoutError, URLError) as error:
        return None, f"network error: {error}"
    except ElementTree.ParseError as error:
        return None, f"invalid GitHub commit feed: {error}"

    entry_id = feed.findtext(
        ".//{http://www.w3.org/2005/Atom}entry/"
        "{http://www.w3.org/2005/Atom}id"
    )
    match = re.search(r"(?:/|::)Commit/([0-9a-fA-F]{40})$", entry_id or "")
    if match is None:
        return None, "GitHub commit feed is missing a valid commit SHA"
    return match.group(1).lower(), None


def fetch_meson_dependency_changes(
    upstream: Upstream,
    base: str,
    head: str,
    timeout: float,
) -> tuple[str | None, tuple[str, ...] | None, str | None]:
    forward_diff, error = _fetch_comparison_diff(
        upstream, base, head, timeout
    )
    if error is not None:
        return None, None, error
    reverse_diff, error = _fetch_comparison_diff(
        upstream, head, base, timeout
    )
    if error is not None:
        return None, None, error

    forward_paths = _diff_paths(forward_diff)
    reverse_paths = _diff_paths(reverse_diff)
    if forward_paths and reverse_paths:
        relation = "diverged"
    elif forward_paths:
        relation = "ahead"
    else:
        relation = "not_ahead"
    if not forward_paths:
        return relation, (), None

    changed_meson_files = [
        (old_path, new_path)
        for old_path, new_path in forward_paths
        if old_path.endswith("meson.build") or new_path.endswith("meson.build")
    ]

    changes: list[str] = []
    for old_path, new_path in changed_meson_files:
        before, error = _fetch_meson_file(
            upstream, base, old_path, timeout
        )
        if error is not None:
            return None, None, error
        after, error = _fetch_meson_file(
            upstream, head, new_path, timeout
        )
        if error is not None:
            return None, None, error
        for change in dependency_changes(before, after):
            changes.append(f"{new_path}: {change}")
    return relation, tuple(changes), None


def _fetch_comparison_diff(
    upstream: Upstream, base: str, head: str, timeout: float
) -> tuple[str, str | None]:
    url = (
        f"https://github.com/{upstream.project}/compare/"
        f"{quote(base, safe='')}...{quote(head, safe='')}.diff"
    )
    request = Request(
        url,
        headers={"Accept": "text/plain", "User-Agent": USER_AGENT},
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            content = response.read(20_000_001)
    except HTTPError as error:
        return "", f"HTTP {error.code}: {error.reason}"
    except (TimeoutError, URLError) as error:
        return "", f"network error: {error}"
    if len(content) > 20_000_000:
        return "", "GitHub comparison diff exceeded the 20 MB limit"
    return content.decode("utf-8", errors="replace"), None


def _diff_paths(diff: str) -> list[tuple[str, str]]:
    paths: list[tuple[str, str]] = []
    for line in diff.splitlines():
        match = re.match(r"diff --git a/(.+) b/(.+)$", line)
        if match is not None:
            paths.append((match.group(1), match.group(2)))
    return paths


def _fetch_meson_file(
    upstream: Upstream, commit: str, path: str, timeout: float
) -> tuple[str, str | None]:
    encoded_path = quote(path, safe="/")
    url = (
        f"https://raw.githubusercontent.com/{upstream.project}/"
        f"{quote(commit, safe='')}/{encoded_path}"
    )
    request = Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urlopen(request, timeout=timeout) as response:
            return (
                response.read(2_000_000).decode("utf-8", errors="replace"),
                None,
            )
    except HTTPError as error:
        if error.code == 404:
            return "", None
        return "", f"HTTP {error.code}: {error.reason}"
    except (TimeoutError, URLError) as error:
        return "", f"network error: {error}"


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
