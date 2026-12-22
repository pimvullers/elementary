# Copyright 2026 Gentoo Authors
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit git-r3 meson vala

DESCRIPTION="Live charting library used by elementary projects"
HOMEPAGE="https://github.com/elementary/live-chart"
EGIT_REPO_URI="https://github.com/elementary/live-chart.git"
EGIT_BRANCH="main"

LICENSE="MIT"
SLOT="0"
KEYWORDS=""

RDEPEND="
	dev-libs/glib:2
	gui-libs/gtk:4
	dev-libs/libgee:0.8
"
DEPEND="
	$(vala_depend)
	virtual/pkgconfig
	${RDEPEND}
"

src_prepare() {
	eapply_user
	sed -i '/tests/d' meson.build || die
	vala_setup
}
