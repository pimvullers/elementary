# Copyright 1999-2026 Gentoo Authors
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit gnome2 meson vala

DESCRIPTION="Power indicator for Wingpanel"
HOMEPAGE="https://github.com/elementary/panel-power"
SRC_URI="https://github.com/elementary/panel-power/archive/a05fccab01492de8e3f938c92fe9c76e1ebea14c.tar.gz -> ${P}.tar.gz"

S="${WORKDIR}/panel-power-a05fccab01492de8e3f938c92fe9c76e1ebea14c"

LICENSE="GPL-3"
SLOT="0"
KEYWORDS="amd64"

RDEPEND="
	dev-libs/glib:2
	dev-libs/granite:7
	gnome-base/libgtop:2
	gui-libs/gtk:4
	virtual/libudev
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
