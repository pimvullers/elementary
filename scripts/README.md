# GitHub release checker

`check_github_releases.py` compares the latest stable GitHub Release for each
detected upstream repository with the newest stable ebuild version in this
overlay. It uses only the Python standard library.

## Running the checker

From the repository root, run:

```sh
python3 scripts/check_github_releases.py
```

The checker prints a Markdown report to stdout. To save it:

```sh
python3 scripts/check_github_releases.py --output /tmp/release-report.md
```

Useful options:

- `--root PATH` checks another overlay directory. By default, the script finds
  the repository root from its own location.
- `--timeout SECONDS` sets the timeout for each GitHub request (default: 20).

The checker needs network access to GitHub. It reports ebuilds with newer
upstream releases, repositories without a stable release, packages whose
upstream could not be detected, and requests or version comparisons that need
review. A nonzero exit status indicates an error, an ambiguous upstream
mapping, or an uncomparable version; update entries alone do not fail the run.

Only GitHub upstreams discovered from an ebuild's `HOMEPAGE` or `SRC_URI`, or
from the package's GitHub `remote-id` in `metadata.xml`, can be checked. Add or
correct this metadata when an upstream repository is missing. If a package
references multiple GitHub repositories and the script cannot identify which
is the upstream, review its mapping rather than assuming a dependency is the
package source.

The checker compares numeric release tags, including a leading `v`, and ignores
Gentoo `-rN` ebuild revisions. It skips live `9999` ebuilds and prerelease
GitHub releases. Packages with different upstream and ebuild versioning schemes
may need a specific comparison rule and a corresponding test.

## Running the tests

Run the focused standard-library test suite from the repository root:

```sh
python3 -m unittest discover -s scripts -p 'test_*.py' -v
```

The tests do not access the network. They cover version comparison, GitHub
repository discovery, stable ebuild selection, release-date parsing, and
Markdown report output.

## Maintaining the checker

- Add or update tests in `test_check_github_releases.py` when changing version
  parsing, upstream discovery, release lookup, or report formatting. Prefer
  small deterministic tests; mock network responses if adding coverage for
  HTTP behavior.
- Keep upstream matching conservative. Do not select an arbitrary GitHub URL
  when multiple repositories are found; report the ambiguity for manual
  inspection.
- Keep GitHub requests bounded with a timeout and a modest worker count.
  Avoid authenticated API calls: this checker uses public release pages and
  requires no token.
- Preserve explicit failure reporting. A failed request or uncomparable tag
  should not be reported as an up-to-date package.
- Re-run both the tests and the checker after changes:

  ```sh
  python3 -m unittest discover -s scripts -p 'test_*.py' -v
  python3 scripts/check_github_releases.py
  ```
