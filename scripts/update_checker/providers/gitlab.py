from __future__ import annotations

from urllib.parse import quote

from update_checker.common import (
    Release,
    ReleaseCheck,
    Upstream,
    parse_version,
    version_sort_key,
)
from update_checker.providers.http import fetch_json


USER_AGENT = "elementary-overlay-release-check/1.0"


def fetch(
    upstream: Upstream, timeout: float, *, match_major: bool
) -> ReleaseCheck:
    project_id = quote(upstream.project, safe="")
    url = (
        f"https://{upstream.host}/api/v4/projects/{project_id}/releases"
        "?per_page=100"
    )
    payload, error = fetch_json(url, timeout, USER_AGENT)
    if error is not None:
        return ReleaseCheck(upstream, error=error)
    if not isinstance(payload, list):
        return ReleaseCheck(
            upstream, error="unexpected GitLab releases API response"
        )

    releases: list[Release] = []
    for item in payload:
        if not isinstance(item, dict):
            return ReleaseCheck(
                upstream, error="unexpected GitLab release entry"
            )
        if item.get("upcoming_release"):
            continue

        tag = item.get("tag_name")
        if not isinstance(tag, str):
            return ReleaseCheck(
                upstream, error="GitLab release is missing its tag name"
            )
        version = parse_version(tag)
        if version is not None and version.suffix_rank < 0:
            continue

        published_at = item.get("released_at")
        if not isinstance(published_at, str):
            published_at = item.get("created_at")
        releases.append(
            Release(
                upstream,
                tag,
                published_at if isinstance(published_at, str) else None,
                item.get("web_url")
                if isinstance(item.get("web_url"), str)
                else None,
            )
        )

    if not releases:
        return ReleaseCheck(
            upstream, has_release=False, match_major=match_major
        )

    latest = max(releases, key=lambda release: version_sort_key(release.tag))
    return ReleaseCheck(
        upstream,
        tag=latest.tag,
        published_at=latest.published_at,
        url=latest.url,
        releases=tuple(releases),
        match_major=match_major,
    )
