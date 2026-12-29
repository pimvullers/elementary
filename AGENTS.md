# Package update and validation guidance

## Repository layout

- Gentoo packages use `category/package/package-VERSION.ebuild`.
- Keep `-9999.ebuild` in sync with the released ebuild for build dependencies and
  source requirements whenever a stable release changes them.
- Update `Manifest` files with `ebuild`, not by hand.
- Do not revert unrelated working-tree changes. Inspect `git status` before
  editing and preserve existing in-progress work.

## Finding updates

From the repository root, run:

```sh
python3 scripts/check_updates.py
```

Use `--output` only when a saved report is useful. For focused provider checks:

```sh
python3 scripts/check_updates.py --provider github
python3 scripts/check_updates.py --provider gitlab
```

Treat checker output as the starting point, not as proof of a safe update:
verify the reported tag, publication date, release type, slot, and upstream
source URL before changing package files.

## Updating a package

1. Inspect the package directory, including the current stable and `9999`
   ebuilds. Compare both against the upstream release source.
2. Confirm the upstream release archive layout. Download it and inspect
   `meson.build` and source dependency declarations before editing.
3. Add a new stable ebuild rather than overwriting an existing release unless
   the task explicitly requests a different policy.
4. Choose the best ebuild base based on how closely it matches the new source.
   The `9999` ebuild is often a closer base than the previous stable release,
   because it may already track newer upstream changes. In that case, use its
   dependencies and build logic, adapting the live source fetch to the stable
   release archive pattern. Do not assume either ebuild is automatically the
   right template.
5. Use the existing package style:
   - preserve the selected base's relevant build logic;
   - update `PV`-derived values naturally through existing variables;
   - retain `SLOT`, `KEYWORDS`, license, and package-specific patches;
   - update dependencies only when the upstream source or existing repository
     conventions require them.
6. Keep dependency expressions accurate and repository-consistent. Prefer
   versioned constraints used elsewhere in the overlay when upstream enforces
   minimum versions, for example `>=dev-libs/granite-7.7.0:7`,
   `>=gui-libs/gtk-4.22:4`, and `pantheon-base/pantheon-wayland`.
7. Apply equivalent dependency changes to the `-9999.ebuild` when the live
   source tracks the same requirements.
8. Download the release archive and place it in `/var/cache/distfiles`, or let
   `ebuild manifest` fetch it. Do not commit archives under the repository.

Typical commands:

```sh
curl -L --fail --retry 3 \
  -o /var/cache/distfiles/package-VERSION.tar.gz \
  https://github.com/owner/package/archive/refs/tags/VERSION.tar.gz

ebuild category/package/package-VERSION.ebuild manifest
```

Use the upstream archive URL already established by the package unless the
release convention differs. Verify the archive contents and top-level directory
match `SRC_URI` and `S`.

## Validating package updates

Run the narrowest relevant checks after an update:

```sh
pkgcheck scan -r elementary '=category/package-VERSION'
ebuild category/package/package-VERSION.ebuild clean unpack
```

Also run:

- `ebuild category/package/package-VERSION.ebuild manifest` to verify checksums
  and regenerate the `Manifest`;
- `git diff --check` to detect whitespace errors;
- `git diff --stat` and `git diff -- ...` to review the exact package changes;
- source/configure/build checks through Portage when dependencies and system
  state allow it.

Do not report success unless checksum verification and source unpack complete.
Record validation limitations explicitly if a full emerge or build cannot be
run.

## Updating the release checker

Run the standard-library test suite from the repository root:

```sh
python3 -m unittest discover -s scripts -p 'test_*.py' -v
```

Add or update mocked tests in `scripts/test_check_updates.py` for changes to
version parsing, upstream discovery, release filtering, provider behavior, or
Markdown report formatting. Re-run `python3 scripts/check_updates.py` after
checker changes.
