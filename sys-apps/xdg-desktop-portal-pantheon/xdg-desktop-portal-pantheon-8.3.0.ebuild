# Copyright 2022 Gentoo Authors
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit gnome2 meson vala

DESCRIPTION="Pantheon XDG Desktop Portals"
HOMEPAGE="https://github.com/elementary/portals"
SRC_URI="https://github.com/elementary/portals/archive/refs/tags/${PV}.tar.gz -> ${P}.tar.gz"

S="${WORKDIR}/portals-${PV}"

LICENSE="GPL-3"
SLOT="0"
KEYWORDS="amd64"
IUSE="systemd wayland"

RDEPEND="
	dev-libs/glib:2
	dev-libs/granite:7
	sys-apps/accountsservice
	gui-libs/libadwaita:1
	gui-libs/gtk:4[X,wayland]
	x11-libs/libX11
	systemd? ( sys-apps/systemd )
	wayland? ( pantheon-base/pantheon-wayland )
"
DEPEND="${RDEPEND}"
BDEPEND="
	$(vala_depend)
	virtual/pkgconfig
"

src_prepare() {
	eapply_user
	use wayland || eapply "${FILESDIR}/${PN}-8.3.0-no-wayland.patch"
	use systemd || eapply "${FILESDIR}/${PN}-7.0.0.patch"
	vala_setup
}
