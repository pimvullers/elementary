# Copyright 1999-2019 Gentoo Foundation
# Distributed under the terms of the GNU General Public License v2

EAPI=8

MESON_MIN_VER=1.3.0
inherit systemd gnome2 meson

DESCRIPTION="Default settings for the Pantheon Desktop Environment"
HOMEPAGE="https://github.com/elementary/default-settings"
SRC_URI="https://github.com/elementary/default-settings/archive/915d1a0b63865ce3f0d44a68318d55ef9ca90fe6.tar.gz -> ${P}.tar.gz"

S="${WORKDIR}/default-settings-915d1a0b63865ce3f0d44a68318d55ef9ca90fe6"

LICENSE="GPL-2+"
SLOT="0"
KEYWORDS="amd64"
IUSE="systemd"

RDEPEND="
	x11-themes/elementary-icons-theme
	x11-themes/elementary-sound-theme
	x11-themes/elementary-theme
	x11-themes/elementary-wallpapers
	media-fonts/open-sans
	media-fonts/roboto
	pantheon-base/settings-daemon
	sys-apps/dbus
	sys-auth/polkit
	sys-apps/accountsservice
	systemd? (
		sys-apps/flatpak
		sys-apps/systemd
	)
"

src_prepare() {
	eapply_user
	eapply "${FILESDIR}/default-settings-9.0.0_drop_test_page.patch"
}

src_configure() {
	local emesonargs=(
		-Dappcenter-flatpak=false
		-Dsystemdsystemunitdir=$(usex systemd $(systemd_get_systemunitdir) no)
	)
	meson_src_configure
}
