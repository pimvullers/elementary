# Copyright 1999-2020 Gentoo Foundation
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit meson vala

DESCRIPTION="A printers plug for Switchboard"
HOMEPAGE="https://github.com/elementary/settings-printers"
SRC_URI="https://github.com/elementary/settings-printers/archive/a72e94d24066342e993f99def214c6578a331fce.tar.gz -> ${P}.tar.gz"

S="${WORKDIR}/settings-printers-a72e94d24066342e993f99def214c6578a331fce"

LICENSE="GPL-3"
SLOT="3"
KEYWORDS="amd64"

RDEPEND="
	dev-libs/glib:2
	>=dev-libs/granite-7.4.0:7
	net-print/cups
	pantheon-base/settings:3
	gui-libs/gtk:4
	>=gui-libs/libadwaita-1.4:1
"
DEPEND="${RDEPEND}
	$(vala_depend)
	virtual/pkgconfig
"

src_prepare() {
	eapply_user
	vala_setup
}
