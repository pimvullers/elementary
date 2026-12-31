# Upstream release checker

`check_updates.py` compares package ebuilds with stable upstream releases from
GitHub and GitLab. It also checks live `9999` ebuilds and ebuilds whose source
archive is pinned to a Git commit against the upstream default-branch HEAD.
The implementation uses only the Python standard library. Packages under
`virtual/` and package names ending in `-meta` are skipped.

## Running the checker

From the repository root, run:

```sh
python3 scripts/check_updates.py
```

The checker prints a Markdown report to stdout. To save it:

```sh
python3 scripts/check_updates.py --output /tmp/release-report.md
```

Useful options:

- `--root PATH` checks another overlay directory. By default, the script finds
  the repository root from its own location.
- `--timeout SECONDS` sets the timeout for each request (default: 20).
- `--state-file PATH` selects the live commit state file. By default, the
  tracked `scripts/update_checker/live_state.json` file under the selected
  overlay root is used.
- `--provider github` or `--provider gitlab` limits checks to one provider.
  Repeat the option to select both explicitly.

`check_github_releases.py` remains available as a GitHub-only compatibility
entry point.

The checker reports available updates, packages without a supported upstream,
ambiguous upstream mappings, upstreams without stable releases, and requests
or version comparisons that need review. A nonzero exit status indicates an
error, ambiguous mapping, uncomparable version, or failed source-commit check;
update entries alone do not fail the run.

## Live and snapshot commit checks

Live ebuilds are identified by their `9999` version and `EGIT_REPO_URI`.
The first successful check records the upstream HEAD as a baseline without
reporting an update. Later checks compare that commit with the last successful
check, report movement, and advance the baseline only after the comparison
succeeds. State is keyed by upstream repository, so live ebuilds sharing a
repository use one baseline.

An ebuild with a 40-character Git commit in an archive URL is treated as a
fixed-commit snapshot. Its pinned commit is compared directly with upstream
HEAD on each run; it does not use the live state file. GitHub repositories are
currently supported for commit checks.

When changed files include `meson.build`, the checker compares their
`dependency()` declarations and reports added or removed declarations,
including changed version constraints. This is a signal for ebuild review,
not an automatic Gentoo dependency mapping; changes expressed through other
Meson APIs or build systems are not interpreted as dependency changes.

## Upstream and release selection

Supported GitHub and GitLab upstreams are discovered from ebuild `HOMEPAGE` and
`SRC_URI` values and from supported `remote-id` entries in `metadata.xml`.
`HOMEPAGE` is preferred as the package's primary upstream; if multiple projects
are found, matching source or metadata references are used to resolve them.
Unresolved ambiguity is reported instead of selecting an arbitrary project.

GitHub single-slot packages use the GitHub latest-release page. For multi-slot
packages the checker reads up to 100 public GitHub Releases and matches each
slot against the newest stable release with the same upstream major version.
GitLab release data comes from the public Releases API; upcoming releases and
recognized prerelease tags are ignored. Multi-slot GitLab packages use the
same-major matching rule.

Version comparison ignores Gentoo `-rN` ebuild revisions and accepts numeric
tags with an optional leading `v`. Packages with different upstream and
ebuild versioning schemes may need a specific comparison rule and a
corresponding test.

## Running the tests

Run the focused standard-library test suite from the repository root:

```sh
python3 -m unittest discover -s scripts -p 'test_*.py' -v
```

The tests do not access the network. They cover version comparison, GitHub and
GitLab discovery, virtual and `-meta` exclusions, stable ebuild selection per
slot, live and fixed-commit source discovery, commit state and Meson dependency
change reporting, provider release filtering, multi-slot release matching,
and Markdown report output.

## Maintaining the checker

- Add or update tests in `test_check_updates.py` when changing version parsing,
  upstream discovery, provider behavior, or report formatting. Mock HTTP
  responses for deterministic provider tests.
- When adding a provider, add its host and `remote-id` mappings in
  `update_checker/common.py`, implement its release fetcher under
  `update_checker/providers/`, and register the fetcher in `cli.py`.
- Keep upstream matching conservative. Do not select an arbitrary project
  when multiple supported repositories are found; report the ambiguity for
  manual inspection.
- Keep requests bounded with a timeout and modest worker count. Public GitHub
  and GitLab release data requires no API token.
- Preserve explicit failure reporting. A failed request or uncomparable tag
  should not be reported as an up-to-date package.
- Re-run the tests and the generic checker after changes:

  ```sh
  python3 -m unittest discover -s scripts -p 'test_*.py' -v
  python3 scripts/check_updates.py
  ```
