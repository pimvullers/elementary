# Copyright 1999-2020 Gentoo Foundation
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit git-r3 meson vala

DESCRIPTION="Adjust keyboard settings from Switchboard"
HOMEPAGE="https://github.com/elementary/settings-keyboard"
EGIT_REPO_URI="https://github.com/elementary/settings-keyboard.git"
EGIT_BRANCH="main"

LICENSE="GPL-3"
SLOT="3"
KEYWORDS=""

RDEPEND="
	app-i18n/ibus
	gui-libs/libadwaita:1
	dev-libs/glib:2
	dev-libs/granite:7
	dev-libs/libxml2
	pantheon-base/switchboard:3
	gui-libs/gtk:4
	x11-misc/xkeyboard-config
"

DEPEND="${RDEPEND}
	$(vala_depend)
	virtual/pkgconfig
"

src_prepare() {
	eapply_user
	vala_setup
}
