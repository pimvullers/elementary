import tempfile
import unittest
from pathlib import Path

from check_github_releases import (
    Package,
    ReleaseCheck,
    ReleaseDateParser,
    compare_versions,
    discover_packages,
    find_upstream_repository,
    markdown_report,
)


class VersionComparisonTests(unittest.TestCase):
    def test_ignores_gentoo_revisions_and_leading_v(self) -> None:
        self.assertEqual(compare_versions("8.0.1-r2", "v8.0.1"), 0)

    def test_compares_onboard_release_numbering(self) -> None:
        self.assertEqual(compare_versions("1.4.4.5", "v1.4.4-6"), -1)

    def test_prereleases_sort_before_final_releases(self) -> None:
        self.assertEqual(compare_versions("1.2.0-rc1", "1.2.0"), -1)

    def test_rejects_non_numeric_tags(self) -> None:
        self.assertIsNone(compare_versions("1.2.0", "latest"))


class RepositoryDiscoveryTests(unittest.TestCase):
    def test_expands_package_name_in_source_url(self) -> None:
        repo, issue = find_upstream_repository(
            'HOMEPAGE="https://example.org"\n'
            'SRC_URI="https://github.com/example/${PN}/archive/${PV}.tar.gz"',
            "",
            "demo-package",
        )
        self.assertEqual(repo, "example/demo-package")
        self.assertIsNone(issue)

    def test_prefers_a_single_github_homepage(self) -> None:
        repo, issue = find_upstream_repository(
            'HOMEPAGE="https://github.com/example/project"',
            (
                '<pkgmetadata><remote-id type="github">'
                "example/project</remote-id></pkgmetadata>"
            ),
            "project",
        )
        self.assertEqual(repo, "example/project")
        self.assertIsNone(issue)

    def test_uses_latest_stable_ebuild_and_skips_live_ebuild(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            package_directory = root / "category" / "demo"
            package_directory.mkdir(parents=True)
            metadata = (
                '<pkgmetadata><remote-id type="github">'
                "example/demo</remote-id></pkgmetadata>"
            )
            (package_directory / "metadata.xml").write_text(
                metadata, encoding="utf-8"
            )
            for version in ("1.2.0", "1.10.0", "9999"):
                (package_directory / f"demo-{version}.ebuild").write_text(
                    'HOMEPAGE="https://example.org"\n', encoding="utf-8"
                )

            packages, without_repository, mapping_issues = discover_packages(
                root
            )

        self.assertEqual(packages["example/demo"][0].version, "1.10.0")
        self.assertEqual(without_repository, [])
        self.assertEqual(mapping_issues, {})


class ReleaseDateParserTests(unittest.TestCase):
    def test_reads_first_release_timestamp(self) -> None:
        parser = ReleaseDateParser()
        parser.feed(
            '<relative-time datetime="2026-12-13T12:23:25Z"></relative-time>'
            '<relative-time datetime="2026-12-12T12:23:25Z"></relative-time>'
        )
        self.assertEqual(parser.published_at, "2026-12-13T12:23:25Z")

    def test_report_lists_newer_releases_and_published_date(self) -> None:
        package = Package("demo", "1.0.0", Path("demo-1.0.0.ebuild"))
        check = ReleaseCheck(
            repo="example/demo",
            tag="1.1.0",
            published_at="2026-12-13T12:23:25Z",
            url="https://github.com/example/demo/releases/tag/1.1.0",
        )

        report, has_errors = markdown_report(
            {"example/demo": [package]},
            {"example/demo": check},
            [],
            {},
        )

        self.assertIn(
            "| `demo` | `1.0.0` | "
            "[1.1.0](https://github.com/example/demo/releases/tag/1.1.0) "
            "| 2026-12-13 |",
            report,
        )
        self.assertFalse(has_errors)


if __name__ == "__main__":
    unittest.main()
