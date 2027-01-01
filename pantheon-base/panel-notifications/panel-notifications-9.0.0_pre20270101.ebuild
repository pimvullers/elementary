# Copyright 1999-2026 Gentoo Authors
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit gnome2 meson vala

DESCRIPTION="Notifications indicator for Wingpanel"
HOMEPAGE="https://github.com/elementary/panel-notifications"
SRC_URI="https://github.com/elementary/panel-notifications/archive/0f0f21912a332b7d7877e5fc2fa186de797cdb52.tar.gz -> ${P}.tar.gz"

S="${WORKDIR}/panel-notifications-0f0f21912a332b7d7877e5fc2fa186de797cdb52"

LICENSE="LGPL-2.1"
SLOT="0"
KEYWORDS="amd64"

RDEPEND="
	dev-libs/glib:2
	>=dev-libs/granite-7.7.0:7
	>=gui-libs/gtk-4.22:4
	gui-libs/libadwaita:1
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
