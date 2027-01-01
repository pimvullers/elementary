# Copyright 1999-2026 Gentoo Authors
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit gnome2 meson vala

DESCRIPTION="Network indicator for Wingpanel"
HOMEPAGE="https://github.com/elementary/panel-network"
SRC_URI="https://github.com/elementary/panel-network/archive/ec0aea42b751288980cee3ac423cfe26df834e74.tar.gz -> ${P}.tar.gz"

S="${WORKDIR}/panel-network-ec0aea42b751288980cee3ac423cfe26df834e74"

LICENSE="LGPL-2.1"
SLOT="0"
KEYWORDS="amd64"

RDEPEND="
	>=dev-libs/glib-2.74:2
	dev-libs/granite:7
	gui-libs/gtk:4
	net-libs/libnma
	>=net-misc/networkmanager-1.24
	sys-auth/polkit
	>=pantheon-base/wingpanel-9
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
