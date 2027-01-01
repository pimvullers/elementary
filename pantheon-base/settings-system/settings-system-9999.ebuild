# Copyright 1999-2019 Gentoo Foundation
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit git-r3 meson vala

DESCRIPTION="Switchboard plug to show system information"
HOMEPAGE="https://github.com/elementary/settings-system"
EGIT_REPO_URI="https://github.com/elementary/settings-system.git"
EGIT_BRANCH="main"

LICENSE="GPL-3"
SLOT="3"
KEYWORDS=""
IUSE="systemd"

RDEPEND="
	>=dev-libs/glib-2.64:2
	sys-apps/fwupd[introspection]
	>=dev-libs/appstream-0.12.10[vala]
	pantheon-base/settings:3
	dev-libs/granite:7
	gui-libs/gtk:4
	gui-libs/libadwaita:1
	gnome-base/libgtop:2
	net-libs/libsoup:3.0
	dev-libs/libgudev
	sys-fs/udisks:2[introspection]
	sys-auth/polkit[introspection]
	systemd? ( sys-apps/systemd )
	!systemd? ( app-admin/openrc-settingsd )
"
DEPEND="${RDEPEND}
	$(vala_depend)
	virtual/pkgconfig
"

src_prepare() {
	eapply "${FILESDIR}/${PN}-8.2.0_drop_packagekit.patch"
	eapply_user
	vala_setup
}

pkg_postinst() {
	use systemd || einfo "Ensure openrc-settingsd is running when you want to use this plug."
}
