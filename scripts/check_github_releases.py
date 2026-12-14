#!/usr/bin/env python3
"""Compare ebuild versions with the latest stable GitHub Releases."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import quote, unquote, urlsplit
from urllib.request import Request, urlopen


DEFAULT_ROOT = Path(__file__).resolve().parents[1]
GITHUB_URL_RE = re.compile(
    r"https?://github\.com/([^/\s\"'<>]+)/([^/\s\"'<>?#]+)", re.IGNORECASE
)
GITHUB_REPO_RE = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")
VERSION_SUFFIX_RE = re.compile(
    r"(?:[-_.])(dev|alpha|beta|pre|rc|post|p)(\d*)$", re.IGNORECASE
)
GENTOO_REVISION_RE = re.compile(r"-r(\d+)$")


@dataclass(frozen=True)
class Package:
    name: str
    version: str
    ebuild: Path


@dataclass(frozen=True)
class Version:
    numbers: tuple[int, ...]
    suffix_rank: int
    suffix_number: int
    revision: int


@dataclass(frozen=True)
class ReleaseCheck:
    repo: str
    tag: str | None = None
    published_at: str | None = None
    url: str | None = None
    error: str | None = None
    has_release: bool = True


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


def assignment_value(text: str, name: str) -> str:
    """Return a quoted or bare ebuild variable value, or an empty string."""
    pattern = re.compile(
        rf"""(?ms)^{re.escape(name)}\s*=\s*"""
        r"""(?:"(?P<double>.*?)"|'(?P<single>.*?)'|(?P<bare>[^\n]+))"""
    )
    match = pattern.search(text)
    if match is None:
        return ""
    return next(
        value for value in match.groupdict().values() if value is not None
    )


def github_repositories(value: str, package_name: str) -> set[str]:
    repositories: set[str] = set()
    for owner, raw_repo in GITHUB_URL_RE.findall(value):
        repo = re.sub(r"\$\{PN\}", package_name, raw_repo, flags=re.IGNORECASE)
        repo = repo.removesuffix(".git").rstrip(".,)")
        candidate = f"{owner}/{repo}"
        if GITHUB_REPO_RE.fullmatch(candidate):
            repositories.add(candidate)
    return repositories


def metadata_repositories(metadata: str) -> set[str]:
    remote_ids = re.findall(
        r"""<remote-id\s+type=["']github["']\s*>([^<]+)</remote-id>""",
        metadata,
        re.IGNORECASE,
    )
    return {
        repo.strip()
        for repo in remote_ids
        if GITHUB_REPO_RE.fullmatch(repo.strip())
    }


def find_upstream_repository(
    ebuild_text: str, metadata_text: str, package_name: str
) -> tuple[str | None, str | None]:
    """Find one unambiguous upstream repository from ebuild metadata."""
    homepage_repos = github_repositories(
        assignment_value(ebuild_text, "HOMEPAGE"), package_name
    )
    source_repos = github_repositories(
        assignment_value(ebuild_text, "SRC_URI"), package_name
    )
    metadata_repos = metadata_repositories(metadata_text)

    candidates = (homepage_repos, source_repos, metadata_repos)
    for repos in candidates:
        if len(repos) == 1:
            return next(iter(repos)), None
        if len(repos) > 1:
            for other_repos in candidates:
                matches = repos & other_repos
                if len(matches) == 1:
                    return next(iter(matches)), None
            return (
                None,
                "multiple GitHub repositories found; choose the upstream "
                "manually",
            )

    return None, None


def parse_version(
    value: str, *, gentoo_version: bool = False
) -> Version | None:
    normalized = value.strip()
    if normalized[:1].lower() == "v":
        normalized = normalized[1:]

    revision = 0
    if gentoo_version:
        revision_match = GENTOO_REVISION_RE.search(normalized)
        if revision_match is not None:
            revision = int(revision_match.group(1))
            normalized = normalized[: revision_match.start()]

    suffix_rank = 0
    suffix_number = 0
    suffix_match = VERSION_SUFFIX_RE.search(normalized)
    if suffix_match is not None:
        suffix_ranks = {
            "dev": -5,
            "alpha": -4,
            "beta": -3,
            "pre": -2,
            "rc": -1,
            "post": 1,
            "p": 1,
        }
        suffix_rank = suffix_ranks[suffix_match.group(1).lower()]
        suffix_number = int(suffix_match.group(2) or 0)
        normalized = normalized[: suffix_match.start()]

    numbers = tuple(int(part) for part in re.findall(r"\d+", normalized))
    if not numbers:
        return None
    return Version(numbers, suffix_rank, suffix_number, revision)


def compare_versions(current: str, latest: str) -> int | None:
    """Return -1/0/1 for current vs latest, or None for opaque versions."""
    current_version = parse_version(current, gentoo_version=True)
    latest_version = parse_version(latest)
    if current_version is None or latest_version is None:
        return None

    width = max(len(current_version.numbers), len(latest_version.numbers))
    current_numbers = current_version.numbers + (0,) * (
        width - len(current_version.numbers)
    )
    latest_numbers = latest_version.numbers + (0,) * (
        width - len(latest_version.numbers)
    )
    current_order = (
        current_numbers,
        current_version.suffix_rank,
        current_version.suffix_number,
    )
    latest_order = (
        latest_numbers,
        latest_version.suffix_rank,
        latest_version.suffix_number,
    )
    return (current_order > latest_order) - (current_order < latest_order)


def version_sort_key(value: str) -> tuple[tuple[int, ...], int, int, int, str]:
    parsed = parse_version(value, gentoo_version=True)
    if parsed is None:
        return ((), 0, 0, 0, value)

    numbers = list(parsed.numbers)
    while len(numbers) > 1 and numbers[-1] == 0:
        numbers.pop()
    return (
        tuple(numbers),
        parsed.suffix_rank,
        parsed.suffix_number,
        parsed.revision,
        value,
    )


def discover_packages(
    root: Path,
) -> tuple[dict[str, list[Package]], list[str], dict[str, str]]:
    versions_by_repo_and_package: dict[tuple[str, str], list[Package]] = {}
    without_repository: set[str] = set()
    mapping_issues: dict[str, str] = {}

    for ebuild in sorted(root.rglob("*.ebuild")):
        package_name = ebuild.parent.name
        prefix = f"{package_name}-"
        if not ebuild.stem.startswith(prefix):
            continue
        version = ebuild.stem[len(prefix):]
        if version == "9999":
            continue

        metadata_path = ebuild.parent / "metadata.xml"
        metadata_text = (
            metadata_path.read_text(encoding="utf-8")
            if metadata_path.exists()
            else ""
        )
        repository, issue = find_upstream_repository(
            ebuild.read_text(encoding="utf-8", errors="replace"),
            metadata_text,
            package_name,
        )
        if issue is not None:
            mapping_issues[package_name] = issue
        if repository is None:
            without_repository.add(package_name)
            continue

        package = Package(package_name, version, ebuild)
        key = (repository, package_name)
        versions_by_repo_and_package.setdefault(key, []).append(package)

    packages_by_repo: dict[str, list[Package]] = {}
    for (repository, _), versions in versions_by_repo_and_package.items():
        latest_ebuild = max(
            versions,
            key=lambda package: version_sort_key(package.version),
        )
        packages_by_repo.setdefault(repository, []).append(latest_ebuild)

    for packages in packages_by_repo.values():
        packages.sort(key=lambda package: package.name)
    return (
        packages_by_repo,
        sorted(without_repository),
        mapping_issues,
    )


def fetch_latest_release(repo: str, timeout: float) -> ReleaseCheck:
    url = f"https://github.com/{repo}/releases/latest"
    request = Request(
        url,
        headers={
            "Accept": "text/html",
            "User-Agent": "elementary-overlay-release-check/1.0",
        },
    )

    try:
        with urlopen(request, timeout=timeout) as response:
            final_url = response.geturl()
            page = response.read(500_000).decode("utf-8", errors="replace")
    except HTTPError as error:
        return ReleaseCheck(
            repo=repo, error=f"HTTP {error.code}: {error.reason}"
        )
    except (TimeoutError, URLError) as error:
        return ReleaseCheck(repo=repo, error=f"network error: {error}")

    path = urlsplit(final_url).path.rstrip("/")
    if path == f"/{repo}/releases":
        return ReleaseCheck(repo=repo, has_release=False)

    marker = f"/{repo}/releases/tag/"
    if marker not in path:
        return ReleaseCheck(
            repo=repo,
            error=f"GitHub did not resolve to a release tag ({final_url})",
        )

    tag = unquote(path.split(marker, maxsplit=1)[1])
    date_parser = ReleaseDateParser()
    date_parser.feed(page)
    return ReleaseCheck(
        repo=repo,
        tag=tag,
        published_at=date_parser.published_at,
        url=final_url,
    )


def markdown_report(
    packages_by_repo: dict[str, list[Package]],
    checks: dict[str, ReleaseCheck],
    without_repository: list[str],
    mapping_issues: dict[str, str],
) -> tuple[str, bool]:
    updates: list[tuple[Package, ReleaseCheck]] = []
    incomparable: list[tuple[Package, ReleaseCheck]] = []
    failures: list[tuple[Package, ReleaseCheck]] = []
    no_release: list[tuple[Package, str]] = []
    checked_count = 0

    for repo, packages in packages_by_repo.items():
        check = checks[repo]
        if check.error is not None:
            failures.extend((package, check) for package in packages)
        elif not check.has_release:
            no_release.extend((package, repo) for package in packages)
        else:
            checked_count += 1
            for package in packages:
                comparison = compare_versions(package.version, check.tag or "")
                if comparison is None:
                    incomparable.append((package, check))
                elif comparison < 0:
                    updates.append((package, check))

    updates.sort(key=lambda row: row[0].name)
    incomparable.sort(key=lambda row: row[0].name)
    failures.sort(key=lambda row: row[0].name)
    no_release.sort(key=lambda row: row[0].name)

    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# GitHub release check",
        "",
        f"Generated: {now}",
        "",
        (
            f"Checked latest stable GitHub Releases for {checked_count} "
            f"upstream repositories found in "
            f"{sum(map(len, packages_by_repo.values()))} ebuild packages."
        ),
        "",
        (
            "Gentoo `-rN` revisions are ignored for version comparison. "
            "Live `9999` ebuilds are skipped."
        ),
        "",
        f"## Updates available ({len(updates)})",
        "",
    ]

    if updates:
        lines.extend(
            [
                "| Package | Current ebuild | Latest release | Published |",
                "|---|---:|---:|---|",
            ]
        )
        for package, check in updates:
            release_link = (
                f"[{check.tag}](https://github.com/{check.repo}/releases/tag/"
                f"{quote(check.tag or '', safe='')})"
            )
            published = (check.published_at or "date unavailable")[:10]
            lines.append(
                f"| `{package.name}` | `{package.version}` | "
                f"{release_link} | {published} |"
            )
    else:
        lines.append("No newer stable GitHub releases were found.")

    if incomparable:
        lines.extend(
            [
                "",
                f"## Version comparison needs review ({len(incomparable)})",
                "",
            ]
        )
        for package, check in incomparable:
            lines.append(
                f"- `{package.name}`: ebuild `{package.version}`, release "
                f"[{check.tag}](https://github.com/{check.repo}/releases) "
                "(version tag is not numeric enough to compare)."
            )

    if failures:
        lines.extend(["", f"## Could not check ({len(failures)})", ""])
        for package, check in failures:
            lines.append(
                f"- `{package.name}` (`{check.repo}`): {check.error}."
            )

    if no_release:
        lines.extend(
            ["", f"## No stable GitHub Release found ({len(no_release)})", ""]
        )
        for package, repo in no_release:
            lines.append(f"- `{package.name}` (`{repo}`).")

    if without_repository:
        lines.extend(
            [
                "",
                f"## No GitHub upstream detected ({len(without_repository)})",
                "",
                ", ".join(f"`{name}`" for name in without_repository) + ".",
            ]
        )

    if mapping_issues:
        lines.extend(
            [
                "",
                f"## Upstream mapping needs review ({len(mapping_issues)})",
                "",
            ]
        )
        for package, issue in sorted(mapping_issues.items()):
            lines.append(f"- `{package}`: {issue}.")

    has_errors = bool(failures or incomparable or mapping_issues)
    return "\n".join(lines) + "\n", has_errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Compare ebuild versions with the latest stable GitHub Releases."
        )
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=DEFAULT_ROOT,
        help=(
            "repository root containing category directories "
            "(default: script's parent)"
        ),
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="write the Markdown report to this file instead of stdout",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=20.0,
        help="per-request network timeout in seconds (default: 20)",
    )
    args = parser.parse_args(argv)

    root = args.root.resolve()
    if not root.is_dir():
        parser.error(f"not a directory: {root}")

    packages_by_repo, without_repository, mapping_issues = discover_packages(
        root
    )
    with ThreadPoolExecutor(max_workers=5) as executor:
        checks = dict(
            zip(
                packages_by_repo,
                executor.map(
                    lambda repo: fetch_latest_release(repo, args.timeout),
                    packages_by_repo,
                ),
            )
        )

    report, has_errors = markdown_report(
        packages_by_repo, checks, without_repository, mapping_issues
    )
    if args.output is None:
        sys.stdout.write(report)
    else:
        args.output.write_text(report, encoding="utf-8")
        print(f"Report written to {args.output}")
    return 1 if has_errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
