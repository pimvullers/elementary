# Copyright 1999-2020 Gentoo Foundation
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit gnome2 meson vala

DESCRIPTION="Switchboard Screen Time & Limits Plug"
HOMEPAGE="https://github.com/elementary/settings-screentime-limits"
SRC_URI="https://github.com/elementary/settings-screentime-limits/archive/7bd5282810089e558e9064a2b6c835d4069e8bd5.tar.gz -> ${P}.tar.gz"

S="${WORKDIR}/settings-screentime-limits-7bd5282810089e558e9064a2b6c835d4069e8bd5"

LICENSE="GPL-3"
SLOT="3"
KEYWORDS="amd64"
IUSE="systemd"

RDEPEND="
	!pantheon-base/settings-screentime-limits:0
	dev-libs/glib:2
	>=dev-libs/granite-7.4.0:7
	dev-libs/libgee:0.8
	dev-libs/malcontent
	pantheon-base/settings:3
	sys-auth/polkit
	systemd? ( sys-apps/systemd )
	sys-apps/accountsservice
	sys-apps/flatpak
	gui-libs/gtk:4
	gui-libs/libadwaita:1
"
DEPEND="${RDEPEND}
	$(vala_depend)
	virtual/pkgconfig
"

src_prepare() {
	eapply_user
	use systemd || sed -i -e '/systemd_dep/d' meson.build data/meson.build
	vala_setup
}

src_install() {
	meson_src_install
}
