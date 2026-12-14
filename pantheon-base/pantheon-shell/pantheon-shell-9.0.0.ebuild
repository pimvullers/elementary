# Copyright 2021 Gentoo Foundation
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit gnome2 meson

DESCRIPTION="Pantheon DE shell"
HOMEPAGE="https://github.com/elementary/session-settings"
SRC_URI="https://github.com/elementary/session-settings/archive/${PV}.tar.gz -> ${P}.tar.gz"

S="${WORKDIR}/session-settings-${PV}"

LICENSE="metapackage"
SLOT="0"
KEYWORDS="amd64"
IUSE="accessibility gnome-keyring ssh-agent systemd wayland X"
REQUIRED_USE="ssh-agent? ( gnome-keyring )"

RDEPEND="
	accessibility? ( app-accessibility/orca )
	gnome-base/gnome-session
	gnome-base/gnome-settings-daemon
	gnome-base/gsettings-desktop-schemas
	gnome-keyring? ( gnome-base/gnome-keyring[ssh-agent?] )
	pantheon-base/applications-menu
	pantheon-base/bluetooth-daemon
	pantheon-base/pantheon-dock
	pantheon-base/pantheon-settings-daemon
	pantheon-base/switchboard-plug-parental-controls
	pantheon-base/wingpanel
	pantheon-extra/pantheon-agent-polkit
	x11-misc/xdg-user-dirs-gtk
	x11-wm/gala
"
BDEPEND="dev-util/desktop-file-utils"

PDEPEND="
	pantheon-base/pantheon-settings
"

src_prepare() {
	eapply "${FILESDIR}/${PN}-9.0.0-wayland.patch"
	eapply_user

	use accessibility || sed -i -e "/'orca',/d" -e "/orca/d" \
		meson.build session/meson.build
	use gnome-keyring || sed -i \
		-e "/'gnome-keyring-daemon'/d" \
		-e "/'gcr-ssh-agent'/d" \
		-e "/gnome_keyring/d" \
		-e "/gnome-keyring-/d" \
		meson.build session/meson.build
}

src_configure() {
	local emesonargs=(
		-Dsystemd=$(usex systemd true false)
		-Dx11=$(usex X true false)
		-Dwayland=$(usex wayland true false)
	)

	meson_src_configure
}
