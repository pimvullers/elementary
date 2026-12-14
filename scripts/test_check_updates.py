import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from update_checker.common import (
    Package,
    Release,
    ReleaseCheck,
    Upstream,
    compare_versions,
    discover_packages,
    find_upstream,
    markdown_report,
)
from update_checker.providers.github import (
    ReleaseDateParser,
    fetch_latest_release,
    fetch_release_history as fetch_github_history,
)
from update_checker.providers.gitlab import fetch as fetch_gitlab


class VersionComparisonTests(unittest.TestCase):
    def test_ignores_gentoo_revisions_and_leading_v(self) -> None:
        self.assertEqual(compare_versions("8.0.1-r2", "v8.0.1"), 0)

    def test_compares_onboard_release_numbering(self) -> None:
        self.assertEqual(compare_versions("1.4.4.5", "v1.4.4-6"), -1)

    def test_prereleases_sort_before_final_releases(self) -> None:
        self.assertEqual(compare_versions("1.2.0-rc1", "1.2.0"), -1)

    def test_rejects_non_numeric_tags(self) -> None:
        self.assertIsNone(compare_versions("1.2.0", "latest"))


class UpstreamDiscoveryTests(unittest.TestCase):
    def test_expands_package_name_in_source_url(self) -> None:
        upstream, issue = find_upstream(
            'HOMEPAGE="https://example.org"\n'
            'SRC_URI="https://github.com/example/${PN}/archive/${PV}.tar.gz"',
            "",
            "demo-package",
        )
        self.assertEqual(
            upstream,
            Upstream("github", "github.com", "example/demo-package"),
        )
        self.assertIsNone(issue)

    def test_prefers_one_github_homepage(self) -> None:
        upstream, issue = find_upstream(
            'HOMEPAGE="https://github.com/example/project"',
            (
                '<pkgmetadata><remote-id type="github">'
                "example/project</remote-id></pkgmetadata>"
            ),
            "project",
        )
        self.assertEqual(
            upstream, Upstream("github", "github.com", "example/project")
        )
        self.assertIsNone(issue)

    def test_prefers_package_source_over_gitlab_build_inputs(self) -> None:
        ebuild = (
            'HOMEPAGE="https://gitlab.freedesktop.org/pwithnall/malcontent"\n'
            'SRC_URI="\n'
            " https://gitlab.freedesktop.org/pwithnall/malcontent/-/archive/"
            "${PV}/${P}.tar.bz2\n"
            " https://gitlab.gnome.org/GNOME/gvdb/-/archive/commit/gvdb.tar.bz2\n"
            '"\n'
        )
        metadata = (
            '<remote-id type="freedesktop-gitlab">'
            "pwithnall/malcontent</remote-id>"
            '<remote-id type="gnome-gitlab">GNOME/gvdb</remote-id>'
        )

        upstream, issue = find_upstream(ebuild, metadata, "malcontent")

        self.assertEqual(
            upstream,
            Upstream(
                "gitlab",
                "gitlab.freedesktop.org",
                "pwithnall/malcontent",
            ),
        )
        self.assertIsNone(issue)

    def test_skips_virtual_and_meta_packages(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            for category, name in (
                ("virtual", "virtual-theme"),
                ("pantheon-base", "pantheon-meta"),
                ("dev-libs", "example-meta"),
            ):
                package_directory = root / category / name
                package_directory.mkdir(parents=True)
                (package_directory / f"{name}-1.0.ebuild").write_text(
                    'DESCRIPTION="test"\n', encoding="utf-8"
                )

            packages, without_upstream, mapping_issues = discover_packages(
                root
            )

        self.assertEqual(packages, {})
        self.assertEqual(without_upstream, [])
        self.assertEqual(mapping_issues, {})


class PackageDiscoveryTests(unittest.TestCase):
    def test_keeps_latest_stable_ebuild_in_each_slot(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            package_directory = root / "dev-libs" / "granite"
            package_directory.mkdir(parents=True)
            (package_directory / "metadata.xml").write_text(
                '<remote-id type="github">elementary/granite</remote-id>',
                encoding="utf-8",
            )
            for version, slot in (
                ("6.2.0", "0/${PV}"),
                ("6.1.0", "0/${PV}"),
                ("7.8.1", "7"),
                ("9999", "7"),
            ):
                (package_directory / f"granite-{version}.ebuild").write_text(
                    f'SLOT="{slot}"\n'
                    'HOMEPAGE="https://github.com/elementary/granite"\n',
                    encoding="utf-8",
                )

            packages, without_upstream, mapping_issues = discover_packages(
                root
            )

        upstream = Upstream("github", "github.com", "elementary/granite")
        self.assertEqual(
            [
                (package.version, package.slot)
                for package in packages[upstream]
            ],
            [("6.2.0", "0"), ("7.8.1", "7")],
        )
        self.assertEqual(without_upstream, [])
        self.assertEqual(mapping_issues, {})


class ReleaseProviderTests(unittest.TestCase):
    @patch("update_checker.providers.github.urlopen")
    def test_github_latest_release_page(self, urlopen: MagicMock) -> None:
        response = MagicMock()
        response.__enter__.return_value = response
        response.geturl.return_value = (
            "https://github.com/example/project/releases/tag/v2.0.0"
        )
        response.read.return_value = (
            b'<relative-time datetime="2026-04-05T12:00:00Z"></relative-time>'
        )
        urlopen.return_value = response

        upstream = Upstream("github", "github.com", "example/project")
        check = fetch_latest_release(upstream, timeout=1.0)

        self.assertIsNone(check.error)
        self.assertEqual(check.tag, "v2.0.0")
        self.assertEqual(check.published_at, "2026-04-05T12:00:00Z")
        self.assertEqual(
            check.url,
            "https://github.com/example/project/releases/tag/v2.0.0",
        )

    @patch("update_checker.providers.http.urlopen")
    def test_github_history_filters_drafts_and_prereleases(
        self, urlopen: MagicMock
    ) -> None:
        response = MagicMock()
        response.__enter__.return_value = response
        response.read.return_value = (
            b'[{"tag_name":"7.9.0","draft":false,"prerelease":false,'
            b'"published_at":"2026-12-13T12:34:41Z",'
            b'"html_url":"https://github.com/elementary/granite/releases/tag/7.9.0"},'
            b'{"tag_name":"6.3.0","draft":false,"prerelease":false,'
            b'"published_at":"2026-12-13T12:31:56Z",'
            b'"html_url":"https://github.com/elementary/granite/releases/tag/6.3.0"},'
            b'{"tag_name":"8.0.0-rc1","draft":false,"prerelease":true},'
            b'{"tag_name":"8.0.0","draft":true,"prerelease":false}]'
        )
        urlopen.return_value = response

        upstream = Upstream("github", "github.com", "elementary/granite")
        check = fetch_github_history(upstream, timeout=1.0)

        self.assertIsNone(check.error)
        self.assertEqual(check.tag, "7.9.0")
        self.assertEqual(
            [release.tag for release in check.releases],
            ["7.9.0", "6.3.0"],
        )

    @patch("update_checker.providers.http.urlopen")
    def test_gitlab_history_ignores_prerelease_and_upcoming(
        self, urlopen: MagicMock
    ) -> None:
        response = MagicMock()
        response.__enter__.return_value = response
        response.read.return_value = (
            b'[{"tag_name":"0.14.0","upcoming_release":false,'
            b'"released_at":"2026-03-18T15:13:26Z",'
            b'"web_url":"https://gitlab.freedesktop.org/pwithnall/malcontent/-/releases/0.14.0"},'
            b'{"tag_name":"0.14.alpha","upcoming_release":false},'
            b'{"tag_name":"0.15.0","upcoming_release":true}]'
        )
        urlopen.return_value = response

        upstream = Upstream(
            "gitlab", "gitlab.freedesktop.org", "pwithnall/malcontent"
        )
        check = fetch_gitlab(upstream, timeout=1.0, match_major=False)

        self.assertIsNone(check.error)
        self.assertEqual(check.tag, "0.14.0")
        self.assertEqual([release.tag for release in check.releases], ["0.14.0"])
        request = urlopen.call_args.args[0]
        self.assertIn(
            "pwithnall%2Fmalcontent",
            request.full_url,
        )


class ReleaseDateParserTests(unittest.TestCase):
    def test_reads_first_release_timestamp(self) -> None:
        parser = ReleaseDateParser()
        parser.feed(
            '<relative-time datetime="2026-12-13T12:23:25Z"></relative-time>'
            '<relative-time datetime="2026-12-12T12:23:25Z"></relative-time>'
        )
        self.assertEqual(parser.published_at, "2026-12-13T12:23:25Z")


class ReportTests(unittest.TestCase):
    def test_reports_same_major_updates_for_each_slot(self) -> None:
        upstream = Upstream("github", "github.com", "elementary/granite")
        packages = [
            Package("granite", "6.2.0", Path("granite-6.2.0.ebuild"), "0"),
            Package("granite", "7.8.1", Path("granite-7.8.1.ebuild"), "7"),
        ]
        releases = (
            Release(
                upstream,
                "7.9.0",
                "2026-12-13T12:34:41Z",
                "https://github.com/elementary/granite/releases/tag/7.9.0",
            ),
            Release(
                upstream,
                "6.3.0",
                "2026-12-13T12:31:56Z",
                "https://github.com/elementary/granite/releases/tag/6.3.0",
            ),
        )
        check = ReleaseCheck(
            upstream,
            tag="7.9.0",
            published_at="2026-12-13T12:34:41Z",
            url="https://github.com/elementary/granite/releases/tag/7.9.0",
            releases=releases,
            match_major=True,
        )

        report, has_errors = markdown_report(
            {upstream: packages},
            {upstream: check},
            [],
            {},
        )

        self.assertIn(
            "| `granite` | `0` | `6.2.0` | "
            "[6.3.0](https://github.com/elementary/granite/releases/tag/6.3.0) "
            "| 2026-12-13 |",
            report,
        )
        self.assertIn(
            "| `granite` | `7` | `7.8.1` | "
            "[7.9.0](https://github.com/elementary/granite/releases/tag/7.9.0) "
            "| 2026-12-13 |",
            report,
        )
        self.assertFalse(has_errors)

    def test_reports_gitlab_release_links(self) -> None:
        upstream = Upstream(
            "gitlab", "gitlab.gnome.org", "pwithnall/libgsystemservice"
        )
        package = Package(
            "libgsystemservice",
            "0.2.0",
            Path("libgsystemservice-0.2.0.ebuild"),
        )
        release = Release(
            upstream,
            "0.3.0",
            "2025-04-23T23:48:29Z",
            "https://gitlab.gnome.org/pwithnall/libgsystemservice/-/releases/0.3.0",
        )
        check = ReleaseCheck(
            upstream,
            tag=release.tag,
            published_at=release.published_at,
            url=release.url,
        )

        report, has_errors = markdown_report(
            {upstream: [package]},
            {upstream: check},
            [],
            {},
        )

        self.assertIn(
            "[0.3.0](https://gitlab.gnome.org/pwithnall/"
            "libgsystemservice/-/releases/0.3.0)",
            report,
        )
        self.assertFalse(has_errors)


if __name__ == "__main__":
    unittest.main()
