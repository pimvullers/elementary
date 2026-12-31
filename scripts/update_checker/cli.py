from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys

from update_checker.common import (
    DEFAULT_ROOT,
    Package,
    ReleaseCheck,
    Upstream,
    discover_commit_sources,
    discover_packages,
    markdown_report,
)
from update_checker.commits import check_commit_sources
from update_checker.providers.github import fetch as fetch_github
from update_checker.providers.gitlab import fetch as fetch_gitlab


PROVIDERS = {
    "github": fetch_github,
    "gitlab": fetch_gitlab,
}


def main(
    argv: list[str] | None = None,
    *,
    default_providers: set[str] | None = None,
    allow_provider_selection: bool = True,
) -> int:
    parser = argparse.ArgumentParser(
        description="Check ebuild releases and Git source commits."
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=DEFAULT_ROOT,
        help=(
            "overlay root containing category directories "
            "(default: repository root)"
        ),
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="write the Markdown report to this file instead of stdout",
    )
    parser.add_argument(
        "--state-file",
        type=Path,
        help=(
            "live commit state JSON file "
            "(default: ROOT/scripts/update_checker/live_state.json)"
        ),
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=20.0,
        help="per-request network timeout in seconds (default: 20)",
    )
    if allow_provider_selection:
        parser.add_argument(
            "--provider",
            action="append",
            choices=sorted(PROVIDERS),
            dest="providers",
            help="limit checks to one or more release providers",
        )
    args = parser.parse_args(argv)

    root = args.root.resolve()
    if not root.is_dir():
        parser.error(f"not a directory: {root}")

    selected_providers = set(
        getattr(args, "providers", None)
        or default_providers
        or PROVIDERS.keys()
    )
    packages_by_upstream, without_upstream, mapping_issues = (
        discover_packages(root)
    )
    commit_sources, commit_source_issues = discover_commit_sources(root)
    commit_sources = [
        source
        for source in commit_sources
        if source.upstream.provider in selected_providers
    ]
    packages_by_upstream = {
        upstream: packages
        for upstream, packages in packages_by_upstream.items()
        if upstream.provider in selected_providers
    }

    def check_upstream(
        item: tuple[Upstream, list[Package]],
    ) -> tuple[Upstream, ReleaseCheck]:
        upstream, packages = item
        match_major = len({package.slot for package in packages}) > 1
        check = PROVIDERS[upstream.provider](
            upstream, args.timeout, match_major=match_major
        )
        return upstream, check

    with ThreadPoolExecutor(max_workers=5) as executor:
        checks = dict(executor.map(check_upstream, packages_by_upstream.items()))

    report, has_errors = markdown_report(
        packages_by_upstream,
        checks,
        without_upstream,
        mapping_issues,
    )
    state_path = args.state_file or (
        root / "scripts" / "update_checker" / "live_state.json"
    )
    commit_report, commit_errors = check_commit_sources(
        commit_sources, state_path, args.timeout
    )
    if commit_report:
        report += "\n" + commit_report
    if commit_source_issues:
        report += (
            "\n## Source discovery needs review\n\n"
            + "\n".join(f"- {issue}" for issue in commit_source_issues)
            + "\n"
        )
        has_errors = True
    has_errors = has_errors or commit_errors
    if args.output is None:
        sys.stdout.write(report)
    else:
        args.output.write_text(report, encoding="utf-8")
        print(f"Report written to {args.output}")
    return 1 if has_errors else 0
