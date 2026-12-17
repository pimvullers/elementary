# Copyright 2021 Gentoo Authors
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit gnome2 meson vala

DESCRIPTION="Gtk notification server for Pantheon"
HOMEPAGE="https://github.com/elementary/notifications"
SRC_URI="https://github.com/elementary/notifications/archive/refs/tags/${PV}.tar.gz -> ${P}.tar.gz"

S="${WORKDIR}/notifications-${PV}"

LICENSE="GPL-3"
SLOT="0"
KEYWORDS="amd64"

RDEPEND="
	dev-libs/glib:2
	>=dev-libs/granite-7.7.0:7
	dev-libs/wayland
	gui-libs/gtk:4[wayland]
	gui-libs/libadwaita:1
	media-libs/libcanberra
"
DEPEND="${RDEPEND}"
BDEPEND="
	$(vala_depend)
	dev-util/wayland-scanner
	sys-devel/gettext
	virtual/pkgconfig
"

src_prepare() {
	eapply_user
	vala_setup
}
