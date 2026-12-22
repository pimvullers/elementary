# Copyright 1999-2026 Gentoo Authors
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit git-r3 gnome2 meson vala

DESCRIPTION="Stylish top panel that holds indicators and spawns an application launcher"
HOMEPAGE="https://github.com/elementary/wingpanel"
EGIT_REPO_URI="https://github.com/elementary/wingpanel.git"
EGIT_BRANCH="main"
SRC_URI=""

LICENSE="GPL-3"
SLOT="0"
KEYWORDS=""
IUSE="examples"

RDEPEND="
	>=dev-libs/glib-2.32:2
	>=dev-libs/granite-7.6.0:7
	dev-libs/libgee:0.8
	dev-libs/wayland
	gui-libs/gtk:4[wayland]
	x11-wm/gala
"
DEPEND="${RDEPEND}"
BDEPEND="
	$(vala_depend)
	dev-util/wayland-scanner
	virtual/pkgconfig
"

src_prepare() {
	default
	# Keep PR #760's SONAME change, but restore pkg-config's API version for Vala API checks.
	eapply "${FILESDIR}/wingpanel-9-pkgconfig-version.patch"
	vala_setup
}

src_configure() {
	local emesonargs=(
		-Dexample=$(usex examples true false)
	)
	meson_src_configure
}
