# Copyright 1999-2020 Gentoo Foundation
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit gnome2 meson vala

DESCRIPTION="Configure the Pantheon desktop environment using Switchboard"
HOMEPAGE="https://github.com/elementary/settings-desktop"
SRC_URI="https://github.com/elementary/settings-desktop/archive/${PV}.tar.gz -> ${P}.tar.gz"

S="${WORKDIR}/settings-desktop-${PV}"

LICENSE="GPL-3"
SLOT="3"
KEYWORDS="amd64"

RDEPEND="
	dev-libs/glib:2
	>=dev-libs/granite-7.7.0:7
	media-libs/gexiv2[vala]
	pantheon-base/switchboard:3
	>=gui-libs/gtk-4.22:4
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
