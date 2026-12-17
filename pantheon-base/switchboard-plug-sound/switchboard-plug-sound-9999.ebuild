# Copyright 1999-2020 Gentoo Foundation
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit git-r3 meson vala

DESCRIPTION="Switchboard Sound Plug"
HOMEPAGE="https://github.com/elementary/settings-sound"
EGIT_REPO_URI="https://github.com/elementary/settings-sound.git"
EGIT_BRANCH="main"

LICENSE="GPL-3"
SLOT="3"
KEYWORDS=""

RDEPEND="
	dev-libs/glib:2
	dev-libs/granite:7
	media-libs/libcanberra-gtk3
	media-libs/libpulse[glib]
	pantheon-base/switchboard:3
	gui-libs/gtk:4[X]
	gui-libs/libadwaita:1
"
DEPEND="${RDEPEND}
	$(vala_depend)
	virtual/pkgconfig
"

src_prepare() {
	eapply_user
	vala_setup
}
