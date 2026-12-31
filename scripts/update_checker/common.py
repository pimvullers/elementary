from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
import re
from urllib.parse import quote, unquote, urlsplit


DEFAULT_ROOT = Path(__file__).resolve().parents[2]
SOURCE_URL_RE = re.compile(r"https?://[^\s\"'<>]+", re.IGNORECASE)
REMOTE_ID_RE = re.compile(
    r"""<remote-id\s+type=["']([^"']+)["']\s*>([^<]+)</remote-id>""",
    re.IGNORECASE,
)
GENTOO_REVISION_RE = re.compile(r"-r(\d+)$")
SNAPSHOT_COMMIT_RE = re.compile(
    r"/(?:archive/|-/archive/)([0-9a-fA-F]{40})(?:[./]|$)"
)
VERSION_SUFFIX_RE = re.compile(
    r"(?:[-_.])(dev|alpha|beta|pre|rc|post|p)(\d*)$", re.IGNORECASE
)
SUPPORTED_HOSTS = {
    "github.com": "github",
    "gitlab.gnome.org": "gitlab",
    "gitlab.freedesktop.org": "gitlab",
}
REMOTE_ID_HOSTS = {
    "github": "github.com",
    "gnome-gitlab": "gitlab.gnome.org",
    "freedesktop-gitlab": "gitlab.freedesktop.org",
}


@dataclass(frozen=True, order=True)
class Upstream:
    provider: str
    host: str
    project: str

    @property
    def label(self) -> str:
        return f"{self.host}/{self.project}"


@dataclass(frozen=True)
class Package:
    name: str
    version: str
    ebuild: Path
    slot: str = "0"


@dataclass(frozen=True)
class CommitSource:
    name: str
    version: str
    ebuild: Path
    upstream: Upstream
    pinned_commit: str | None = None

    @property
    def is_live(self) -> bool:
        return self.version == "9999"


@dataclass(frozen=True)
class Release:
    upstream: Upstream
    tag: str
    published_at: str | None = None
    url: str | None = None


@dataclass(frozen=True)
class Version:
    numbers: tuple[int, ...]
    suffix_rank: int
    suffix_number: int
    revision: int


@dataclass(frozen=True)
class ReleaseCheck:
    upstream: Upstream
    tag: str | None = None
    published_at: str | None = None
    url: str | None = None
    error: str | None = None
    has_release: bool = True
    releases: tuple[Release, ...] = ()
    match_major: bool = False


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


def _upstream_from_url(url: str) -> Upstream | None:
    try:
        parts = urlsplit(url.rstrip(".,);"))
    except ValueError:
        return None

    host = (parts.hostname or "").lower()
    provider = SUPPORTED_HOSTS.get(host)
    if provider is None:
        return None

    path = unquote(parts.path).strip("/")
    if host == "github.com":
        segments = path.split("/")
        if len(segments) < 2:
            return None
        project = f"{segments[0]}/{segments[1].removesuffix('.git')}"
    else:
        project = path.split("/-/", maxsplit=1)[0].removesuffix(".git")

    if "/" not in project or any(
        part in {"", ".", ".."} for part in project.split("/")
    ):
        return None
    return Upstream(provider, host, project)


def _upstreams_in_value(value: str, package_name: str) -> set[Upstream]:
    expanded = re.sub(r"\$\{PN\}", package_name, value, flags=re.IGNORECASE)
    return {
        upstream
        for url in SOURCE_URL_RE.findall(expanded)
        if (upstream := _upstream_from_url(url)) is not None
    }


def _snapshot_commit_urls(src_uri: str) -> list[str]:
    return [
        url
        for url in SOURCE_URL_RE.findall(src_uri)
        if SNAPSHOT_COMMIT_RE.search(url)
    ]


def _pinned_commits(
    snapshot_urls: list[str], upstream: Upstream
) -> set[str]:
    commits: set[str] = set()
    for url in snapshot_urls:
        if _upstream_from_url(url) != upstream:
            continue
        match = SNAPSHOT_COMMIT_RE.search(url)
        if match is not None:
            commits.add(match.group(1).lower())
    return commits


def _metadata_upstreams(metadata: str) -> set[Upstream]:
    upstreams: set[Upstream] = set()
    for remote_type, raw_project in REMOTE_ID_RE.findall(metadata):
        host = REMOTE_ID_HOSTS.get(remote_type.lower())
        project = raw_project.strip().strip("/")
        if host is None or "/" not in project:
            continue
        upstreams.add(Upstream(SUPPORTED_HOSTS[host], host, project))
    return upstreams


def find_upstream(
    ebuild_text: str, metadata_text: str, package_name: str
) -> tuple[Upstream | None, str | None]:
    """Resolve the primary supported upstream using ebuild and metadata hints."""
    homepage = _upstreams_in_value(
        assignment_value(ebuild_text, "HOMEPAGE"), package_name
    )
    sources = _upstreams_in_value(
        assignment_value(ebuild_text, "SRC_URI"), package_name
    )
    sources.update(
        _upstreams_in_value(
            assignment_value(ebuild_text, "EGIT_REPO_URI"), package_name
        )
    )
    metadata = _metadata_upstreams(metadata_text)

    if len(homepage) == 1:
        return next(iter(homepage)), None
    if len(homepage) > 1:
        for evidence in (sources, metadata):
            matches = homepage & evidence
            if len(matches) == 1:
                return next(iter(matches)), None
        return None, "multiple supported upstream projects found in HOMEPAGE"

    if len(sources) == 1:
        return next(iter(sources)), None
    if len(sources) > 1:
        matches = sources & metadata
        if len(matches) == 1:
            return next(iter(matches)), None
        return None, "multiple supported upstream projects found in SRC_URI"

    if len(metadata) == 1:
        return next(iter(metadata)), None
    if len(metadata) > 1:
        return None, "multiple supported upstream projects found in metadata"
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
) -> tuple[dict[Upstream, list[Package]], list[str], dict[str, str]]:
    versions_by_upstream_package_and_slot: dict[
        tuple[Upstream, str, str], list[Package]
    ] = {}
    without_upstream: set[str] = set()
    mapping_issues: dict[str, str] = {}

    for ebuild in sorted(root.rglob("*.ebuild")):
        relative_path = ebuild.relative_to(root)
        package_name = ebuild.parent.name
        if relative_path.parts[0] == "virtual" or package_name.endswith("-meta"):
            continue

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
        ebuild_text = ebuild.read_text(encoding="utf-8", errors="replace")
        src_uri = assignment_value(ebuild_text, "SRC_URI")
        upstream, issue = find_upstream(
            ebuild_text, metadata_text, package_name
        )
        if issue is not None:
            mapping_issues[package_name] = issue
        if upstream is None:
            without_upstream.add(package_name)
            continue
        if _pinned_commits(_snapshot_commit_urls(src_uri), upstream):
            continue

        slot = assignment_value(ebuild_text, "SLOT").split("/", maxsplit=1)[0]
        package = Package(package_name, version, ebuild, slot or "0")
        key = (upstream, package_name, package.slot)
        versions_by_upstream_package_and_slot.setdefault(key, []).append(
            package
        )

    packages_by_upstream: dict[Upstream, list[Package]] = {}
    for (upstream, _, _), versions in (
        versions_by_upstream_package_and_slot.items()
    ):
        latest_ebuild = max(
            versions,
            key=lambda package: version_sort_key(package.version),
        )
        packages_by_upstream.setdefault(upstream, []).append(latest_ebuild)

    for packages in packages_by_upstream.values():
        packages.sort(key=lambda package: (package.name, package.slot))
    return (
        packages_by_upstream,
        sorted(without_upstream),
        mapping_issues,
    )


def discover_commit_sources(
    root: Path,
) -> tuple[list[CommitSource], list[str]]:
    """Find live ebuilds and ebuilds pinned to a Git commit archive."""
    sources: list[CommitSource] = []
    issues: list[str] = []
    snapshots_by_package_and_slot: dict[
        tuple[str, str], list[CommitSource]
    ] = {}

    for ebuild in sorted(root.rglob("*.ebuild")):
        relative_path = ebuild.relative_to(root)
        package_name = ebuild.parent.name
        if relative_path.parts[0] == "virtual" or package_name.endswith("-meta"):
            continue

        prefix = f"{package_name}-"
        if not ebuild.stem.startswith(prefix):
            continue
        version = ebuild.stem[len(prefix):]
        ebuild_text = ebuild.read_text(encoding="utf-8", errors="replace")
        src_uri = assignment_value(ebuild_text, "SRC_URI")
        is_live = version == "9999"
        snapshot_urls = _snapshot_commit_urls(src_uri)
        if not is_live and not snapshot_urls:
            continue

        metadata_path = ebuild.parent / "metadata.xml"
        metadata_text = (
            metadata_path.read_text(encoding="utf-8")
            if metadata_path.exists()
            else ""
        )
        upstream, issue = find_upstream(
            ebuild_text, metadata_text, package_name
        )
        if upstream is None:
            reason = issue or "no supported upstream detected"
            issues.append(f"{package_name} ({ebuild.name}): {reason}")
            continue

        if is_live:
            sources.append(
                CommitSource(package_name, version, ebuild, upstream)
            )
            continue

        pinned_commits = _pinned_commits(snapshot_urls, upstream)
        if not pinned_commits:
            continue
        if len(pinned_commits) != 1:
            issues.append(
                f"{package_name} ({ebuild.name}): expected one pinned "
                "Git commit in SRC_URI"
            )
            continue

        slot = assignment_value(ebuild_text, "SLOT").split("/", maxsplit=1)[0]
        source = CommitSource(
            package_name, version, ebuild, upstream, next(iter(pinned_commits))
        )
        snapshots_by_package_and_slot.setdefault(
            (package_name, slot or "0"), []
        ).append(source)

    for snapshots in snapshots_by_package_and_slot.values():
        sources.append(
            max(snapshots, key=lambda source: version_sort_key(source.version))
        )
    sources.sort(key=lambda source: (source.name, source.version))
    return sources, sorted(issues)


def release_for_package(
    package: Package, check: ReleaseCheck
) -> Release | None:
    if check.match_major and check.releases:
        current_version = parse_version(
            package.version, gentoo_version=True
        )
        if current_version is not None:
            same_major = [
                release
                for release in check.releases
                if (
                    (release_version := parse_version(release.tag))
                    is not None
                    and release_version.numbers[0]
                    == current_version.numbers[0]
                )
            ]
            if same_major:
                return max(
                    same_major,
                    key=lambda release: version_sort_key(release.tag),
                )

    if check.tag is None:
        return None
    return Release(
        check.upstream, check.tag, check.published_at, check.url
    )


def release_page_url(release: Release) -> str:
    tag = quote(release.tag, safe="")
    if release.upstream.provider == "github":
        return (
            f"https://github.com/{release.upstream.project}/releases/tag/"
            f"{tag}"
        )
    return f"https://{release.upstream.host}/{release.upstream.project}/-/releases/{tag}"


def markdown_report(
    packages_by_upstream: dict[Upstream, list[Package]],
    checks: dict[Upstream, ReleaseCheck],
    without_upstream: list[str],
    mapping_issues: dict[str, str],
) -> tuple[str, bool]:
    updates: list[tuple[Package, Release]] = []
    incomparable: list[tuple[Package, Release]] = []
    failures: list[tuple[Package, ReleaseCheck]] = []
    no_release: list[tuple[Package, Upstream]] = []
    checked_count = 0

    for upstream, packages in packages_by_upstream.items():
        check = checks[upstream]
        if check.error is not None:
            failures.extend((package, check) for package in packages)
        elif not check.has_release:
            no_release.extend((package, upstream) for package in packages)
        else:
            checked_count += 1
            for package in packages:
                release = release_for_package(package, check)
                if release is None:
                    no_release.append((package, upstream))
                    continue
                comparison = compare_versions(package.version, release.tag)
                if comparison is None:
                    incomparable.append((package, release))
                elif comparison < 0:
                    updates.append((package, release))

    updates.sort(key=lambda row: (row[0].name, row[0].slot))
    incomparable.sort(key=lambda row: (row[0].name, row[0].slot))
    failures.sort(key=lambda row: (row[0].name, row[0].slot))
    no_release.sort(key=lambda row: (row[0].name, row[0].slot))

    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    slot_count = sum(map(len, packages_by_upstream.values()))
    lines = [
        "# Upstream release check",
        "",
        f"Generated: {now}",
        "",
        (
            f"Checked stable releases for {checked_count} upstream projects "
            f"across {slot_count} ebuild slots."
        ),
        "",
        (
            "Gentoo `-rN` revisions are ignored for version comparison. "
            "Virtual packages and `-meta` packages are skipped. Live "
            "`9999` ebuilds and fixed-commit source archives are checked "
            "separately below."
        ),
        "",
        f"## Updates available ({len(updates)})",
        "",
    ]

    if updates:
        lines.extend(
            [
                "| Package | SLOT | Current ebuild | "
                "Latest applicable release | Published |",
                "|---|---:|---:|---:|---|",
            ]
        )
        for package, release in updates:
            release_link = (
                f"[{release.tag}]({release.url or release_page_url(release)})"
            )
            published = (release.published_at or "date unavailable")[:10]
            lines.append(
                f"| `{package.name}` | `{package.slot}` | "
                f"`{package.version}` | {release_link} | {published} |"
            )
    else:
        lines.append("No newer stable releases were found.")

    if incomparable:
        lines.extend(
            [
                "",
                f"## Version comparison needs review ({len(incomparable)})",
                "",
            ]
        )
        for package, release in incomparable:
            release_url = release.url or release_page_url(release)
            lines.append(
                f"- `{package.name}` (SLOT `{package.slot}`): ebuild "
                f"`{package.version}`, release [{release.tag}]({release_url}) "
                "(version tag is not numeric enough to compare)."
            )

    if failures:
        lines.extend(["", f"## Could not check ({len(failures)})", ""])
        for package, check in failures:
            lines.append(
                f"- `{package.name}` (`{check.upstream.label}`): "
                f"{check.error}."
            )

    if no_release:
        lines.extend(
            ["", f"## No stable release found ({len(no_release)})", ""]
        )
        for package, upstream in no_release:
            lines.append(f"- `{package.name}` (`{upstream.label}`).")

    if without_upstream:
        lines.extend(
            [
                "",
                f"## No supported upstream detected ({len(without_upstream)})",
                "",
                ", ".join(f"`{name}`" for name in without_upstream) + ".",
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
