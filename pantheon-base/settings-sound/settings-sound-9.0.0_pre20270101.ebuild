# Copyright 1999-2020 Gentoo Foundation
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit meson vala

DESCRIPTION="Switchboard Sound Plug"
HOMEPAGE="https://github.com/elementary/settings-sound"
SRC_URI="https://github.com/elementary/settings-sound/archive/c99a5504a02d396c2471fe82585416d7ce560d98.tar.gz -> ${P}.tar.gz"

S="${WORKDIR}/settings-sound-c99a5504a02d396c2471fe82585416d7ce560d98"

LICENSE="GPL-3"
SLOT="3"
KEYWORDS="amd64"

RDEPEND="
	dev-libs/glib:2
	dev-libs/granite:7
	media-libs/libcanberra
	media-libs/libpulse[glib]
	pantheon-base/settings:3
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
