# Copyright 1999-2026 Gentoo Authors
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit git-r3 gnome2 meson vala

DESCRIPTION="A lightweight and stylish app launcher for Pantheon and other DEs"
HOMEPAGE="https://github.com/elementary/applications-menu"
EGIT_REPO_URI="https://github.com/elementary/applications-menu.git"
EGIT_BRANCH="main"
SRC_URI=""

LICENSE="GPL-3"
SLOT="0"
KEYWORDS=""

RDEPEND="
	dev-libs/glib:2
	dev-libs/granite:7
	dev-libs/json-glib
	dev-libs/libgee:0.8
	gui-libs/gtk:4
	gui-libs/libadwaita:1
	pantheon-base/switchboard:3
	>=pantheon-base/wingpanel-9999
"
DEPEND="${RDEPEND}"
BDEPEND="
	$(vala_depend)
	virtual/pkgconfig
"

src_prepare() {
	eapply_user
	vala_setup
}

src_configure() {
	local emesonargs=(
		-Dwith-zeitgeist=false
	)
	meson_src_configure
}
