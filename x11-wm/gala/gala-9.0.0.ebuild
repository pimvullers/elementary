# Copyright 1999-2026 Gentoo Authors
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit gnome2 systemd meson vala

DESCRIPTION="Pantheon's Window Manager"
HOMEPAGE="https://github.com/elementary/gala"
SRC_URI="https://github.com/elementary/gala/archive/${PV}.tar.gz -> ${P}.tar.gz"

LICENSE="GPL-3"
SLOT="0"
KEYWORDS="amd64"
IUSE="systemd"

VALA_USE_DEPEND="vapigen"

RDEPEND="
	app-accessibility/at-spi2-core:2
	app-i18n/ibus
	dev-db/sqlite:3
	>=dev-libs/glib-2.78:2
	dev-libs/granite:7
	dev-libs/libgee:0.8
	dev-libs/wayland
	gnome-base/gnome-desktop:4
	gui-libs/gtk:4[wayland]
	x11-libs/gdk-pixbuf:2
	x11-libs/libXext
	>=x11-wm/mutter-50 <x11-wm/mutter-52
	systemd? ( sys-apps/systemd )
"
DEPEND="${RDEPEND}"
BDEPEND="
	$(vala_depend)
	dev-util/wayland-scanner
	virtual/pkgconfig
"

src_prepare() {
	eapply_user
	vala_setup

	sed -i -e "s#'vapigen'#'${VAPIGEN}'#" meson.build || die
}

src_configure() {
	local emesonargs=(
		-Dsystemd=$(usex systemd true false)
		-Dsystemduserunitdir=$(usex systemd "$(systemd_get_userunitdir)" no)
	)
	meson_src_configure
}
