# Copyright 1999-2026 Gentoo Authors
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit git-r3 gnome2 meson vala

DESCRIPTION="The terminal of the 21st century"
HOMEPAGE="https://github.com/elementary/terminal"
EGIT_REPO_URI="https://github.com/elementary/terminal.git"
EGIT_BRANCH="main"
SRC_URI=""

LICENSE="GPL-3"
SLOT="0"
KEYWORDS=""

RDEPEND="
	>=dev-libs/glib-2.50:2
	dev-libs/libgee:0.8
	>=dev-libs/granite-7.7.0:7
	>=dev-libs/libpcre2-10.4
	>=gui-libs/gtk-4.1:4
	>=gui-libs/libadwaita-1.5:1
	>=gui-libs/vte-0.76:2.91-gtk4[vala]
"
DEPEND="${RDEPEND}"
BDEPEND="
	$(vala_depend)
	sys-devel/gettext
	virtual/pkgconfig
"

pkg_setup() {
	vala_setup
}

src_prepare() {
	eapply_user
}
