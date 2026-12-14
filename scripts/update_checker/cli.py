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
    discover_packages,
    markdown_report,
)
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
        description="Compare ebuild versions with stable upstream releases."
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
    if args.output is None:
        sys.stdout.write(report)
    else:
        args.output.write_text(report, encoding="utf-8")
        print(f"Report written to {args.output}")
    return 1 if has_errors else 0
