# Copyright 1999-2026 Gentoo Authors
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit gnome2 meson vala

DESCRIPTION="Bluetooth indicator for Wingpanel"
HOMEPAGE="https://github.com/elementary/panel-bluetooth"
SRC_URI="https://github.com/elementary/panel-bluetooth/archive/c009a9817dc4371d21cde1016cf6c836252cf2ab.tar.gz -> ${P}.tar.gz"

S="${WORKDIR}/panel-bluetooth-c009a9817dc4371d21cde1016cf6c836252cf2ab"

LICENSE="LGPL-2.1"
SLOT="0"
KEYWORDS="amd64"

RDEPEND="
	dev-libs/glib:2
	>=dev-libs/granite-7.0.0:7
	>=gui-libs/gtk-4.22:4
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
