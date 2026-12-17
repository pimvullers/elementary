# Copyright 1999-2026 Gentoo Authors
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit git-r3 gnome2 meson vala

DESCRIPTION="Power indicator for Wingpanel"
HOMEPAGE="https://github.com/elementary/panel-power"
EGIT_REPO_URI="https://github.com/elementary/panel-power.git"
EGIT_BRANCH="main"
SRC_URI=""

LICENSE="GPL-3"
SLOT="0"
KEYWORDS=""

RDEPEND="
	dev-libs/glib:2
	dev-libs/granite:7
	gnome-base/libgtop:2
	gui-libs/gtk:4
	virtual/libudev
	>=pantheon-base/wingpanel-9999
"
DEPEND="${RDEPEND}"
BDEPEND="
	$(vala_depend)
	sys-devel/gettext
	virtual/pkgconfig
"

src_prepare() {
	eapply_user
	vala_setup
}
