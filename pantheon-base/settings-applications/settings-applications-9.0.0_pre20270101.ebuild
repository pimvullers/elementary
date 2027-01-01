# Copyright 1999-2020 Gentoo Foundation
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit gnome2 meson vala

DESCRIPTION="Application configuration management"
HOMEPAGE="https://github.com/elementary/settings-applications"
SRC_URI="https://github.com/elementary/settings-applications/archive/acac1554a6df04c01681a2ac5d482cc0fe1e7feb.tar.gz -> ${P}.tar.gz"

S="${WORKDIR}/settings-applications-acac1554a6df04c01681a2ac5d482cc0fe1e7feb"

LICENSE="GPL-3"
SLOT="3"
KEYWORDS="amd64"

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
