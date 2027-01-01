# Copyright 1999-2020 Gentoo Foundation
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit git-r3 gnome2 meson vala

DESCRIPTION="Application configuration management"
HOMEPAGE="https://github.com/elementary/settings-applications"
EGIT_REPO_URI="https://github.com/elementary/settings-applications.git"
EGIT_BRANCH="main"
SRC_URI=""

LICENSE="GPL-3"
SLOT="3"
KEYWORDS=""

RDEPEND="
	!pantheon-base/settings-applications:0
	dev-libs/glib:2
	>=dev-libs/granite-7.8.0:7
	pantheon-base/settings:3
	gui-libs/gtk:4
	>=gui-libs/libadwaita-1.4:1
	>=sys-apps/flatpak-1.1.2
"
DEPEND="${RDEPEND}
	$(vala_depend)
	virtual/pkgconfig
"

src_prepare() {
	eapply_user
	vala_setup
}

src_install() {
	meson_src_install
}
