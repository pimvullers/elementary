from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import tempfile

from update_checker.common import CommitSource, Upstream
from update_checker.providers.github import (
    fetch_default_branch_head,
    fetch_meson_dependency_changes,
)


STATE_VERSION = 1


def _load_state(path: Path) -> dict[str, str]:
    if not path.exists():
        return {}
    try:
        contents = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ValueError(f"cannot read commit state file {path}: {error}") from error
    if (
        not isinstance(contents, dict)
        or contents.get("version") != STATE_VERSION
        or not isinstance(contents.get("live"), dict)
    ):
        raise ValueError(f"invalid commit state file format: {path}")

    state: dict[str, str] = {}
    for upstream, commit in contents["live"].items():
        if (
            not isinstance(upstream, str)
            or not isinstance(commit, str)
            or len(commit) != 40
            or any(character not in "0123456789abcdef" for character in commit)
        ):
            raise ValueError(f"invalid live commit entry in state file: {path}")
        state[upstream] = commit
    return state


def _write_state(path: Path, state: dict[str, str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    contents = json.dumps(
        {"version": STATE_VERSION, "live": dict(sorted(state.items()))},
        indent=2,
    ) + "\n"
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            "w",
            encoding="utf-8",
            dir=path.parent,
            prefix=f".{path.name}.",
            delete=False,
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)
            temporary_file.write(contents)
        os.replace(temporary_path, path)
    finally:
        if temporary_path is not None and temporary_path.exists():
            temporary_path.unlink()


def check_commit_sources(
    sources: list[CommitSource],
    state_path: Path,
    timeout: float,
) -> tuple[str, bool]:
    """Check moving live sources and fixed-commit source archives."""
    if not sources:
        return "", False

    try:
        live_state = _load_state(state_path)
    except ValueError as error:
        return (
            "## Could not check source commits\n\n"
            f"- {error}\n",
            True,
        )

    upstreams = sorted(
        {source.upstream for source in sources},
        key=lambda upstream: upstream.label,
    )
    supported = [
        upstream for upstream in upstreams if upstream.provider == "github"
    ]
    unsupported = {
        upstream: f"commit checks are not supported for {upstream.provider}"
        for upstream in upstreams
        if upstream.provider != "github"
    }

    with ThreadPoolExecutor(max_workers=5) as executor:
        heads = dict(
            zip(
                supported,
                executor.map(
                    lambda upstream: fetch_default_branch_head(upstream, timeout),
                    supported,
                ),
            )
        )

    comparison_keys: set[tuple[Upstream, str, str]] = set()
    for source in sources:
        if source.upstream in unsupported:
            continue
        head, error = heads[source.upstream]
        if error is not None or head is None:
            continue
        base = (
            live_state.get(source.upstream.label)
            if source.is_live
            else source.pinned_commit
        )
        if base is not None and base != head:
            comparison_keys.add((source.upstream, base, head))

    comparisons: dict[
        tuple[Upstream, str, str],
        tuple[str | None, tuple[str, ...] | None, str | None],
    ] = {}
    ordered_comparisons = sorted(
        comparison_keys,
        key=lambda item: (item[0].label, item[1], item[2]),
    )
    with ThreadPoolExecutor(max_workers=5) as executor:
        results = executor.map(
            lambda item: fetch_meson_dependency_changes(
                item[0], item[1], item[2], timeout
            ),
            ordered_comparisons,
        )
        comparisons.update(zip(ordered_comparisons, results))

    events: list[
        tuple[CommitSource, str, str, tuple[str, ...] | None, str | None]
    ] = []
    failures: list[str] = []
    baselines: set[str] = set()
    state_changed = False
    previous_live_state = dict(live_state)

    for source in sources:
        if source.upstream in unsupported:
            failures.append(
                f"`{source.name}` ({source.upstream.label}): "
                f"{unsupported[source.upstream]}"
            )
            continue
        head, error = heads[source.upstream]
        if error is not None or head is None:
            failures.append(
                f"`{source.name}` ({source.upstream.label}): "
                f"{error or 'could not determine upstream HEAD'}"
            )
            continue

        if source.is_live:
            previous = previous_live_state.get(source.upstream.label)
            if previous is None:
                live_state[source.upstream.label] = head
                baselines.add(source.upstream.label)
                state_changed = True
                continue
            if previous == head:
                continue
        else:
            previous = source.pinned_commit
            if previous is None or previous == head:
                continue

        relation, changes, comparison_error = comparisons[
            (source.upstream, previous, head)
        ]
        if comparison_error is not None or changes is None:
            failures.append(
                f"`{source.name}` ({source.upstream.label}): "
                f"could not compare source commits and Meson dependencies: "
                f"{comparison_error or 'unknown comparison error'}"
            )
            events.append(
                (source, previous, head, None, comparison_error)
            )
            continue
        if not source.is_live and relation == "not_ahead":
            continue
        events.append((source, previous, head, changes, relation))
        if source.is_live:
            live_state[source.upstream.label] = head
            state_changed = True

    if state_changed:
        try:
            _write_state(state_path, live_state)
        except OSError as error:
            failures.append(f"could not write commit state file {state_path}: {error}")
            baselines.clear()

    lines = [
        "## Live and snapshot source commits",
        "",
        (
            f"Checked upstream HEAD for {len(sources)} live or "
            "fixed-commit ebuild sources."
        ),
        "",
    ]
    if events:
        for source, previous, head, changes, comparison_error in sorted(
            events, key=lambda event: (event[0].name, event[0].version)
        ):
            commit_url = (
                f"https://github.com/{source.upstream.project}/commit/{head}"
            )
            if source.is_live:
                source_kind = "live source moved"
            elif changes is None:
                source_kind = "snapshot comparison failed"
            elif comparison_error == "diverged":
                source_kind = "snapshot diverges from upstream HEAD"
            else:
                source_kind = "snapshot is behind"
            lines.append(
                f"- `{source.name}` (`{source.version}`): {source_kind}, "
                f"`{previous[:12]}` -> [`{head[:12]}`]({commit_url})."
            )
            if changes is None:
                lines.append(
                    "  - Meson dependency comparison failed: "
                    f"{comparison_error or 'unknown error'}."
                )
            elif changes:
                lines.extend(f"  - {change}" for change in changes)
            else:
                lines.append(
                    "  - No changes to Meson `dependency()` declarations detected."
                )
    else:
        lines.append("No live or snapshot source commit updates were found.")

    if baselines:
        lines.extend(
            [
                "",
                f"Initialized {len(baselines)} live upstream baseline(s).",
            ]
        )
    if failures:
        lines.extend(["", f"### Could not check ({len(failures)})", ""])
        lines.extend(f"- {failure}" for failure in failures)

    return "\n".join(lines) + "\n", bool(failures)
