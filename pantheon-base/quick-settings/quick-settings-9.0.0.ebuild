# Copyright 1999-2026 Gentoo Authors
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit gnome2 meson vala

DESCRIPTION="Access frequently used settings and system actions"
HOMEPAGE="https://github.com/elementary/quick-settings"
SRC_URI="https://github.com/elementary/quick-settings/archive/${PV}.tar.gz -> ${P}.tar.gz"

LICENSE="GPL-3"
SLOT="0"
KEYWORDS="amd64"

RDEPEND="
	dev-libs/glib:2
	>=dev-libs/granite-7.7.0:7
	dev-libs/libportal
	dev-libs/wayland
	gui-libs/gtk:4[wayland]
	gui-libs/libadwaita:1
	>=pantheon-base/wingpanel-9
	sys-apps/accountsservice[vala]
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
	eapply "${FILESDIR}/quick-settings-9999_no-packagekit.patch"
	vala_setup
}
