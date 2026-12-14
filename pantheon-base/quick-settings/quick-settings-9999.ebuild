# Copyright 1999-2026 Gentoo Authors
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit git-r3 gnome2 meson vala

DESCRIPTION="Access frequently used settings and system actions"
HOMEPAGE="https://github.com/elementary/quick-settings"
EGIT_REPO_URI="https://github.com/elementary/quick-settings.git"
EGIT_BRANCH="main"
SRC_URI=""

LICENSE="GPL-3"
SLOT="0"
KEYWORDS=""

RDEPEND="
	dev-libs/glib:2
	>=dev-libs/granite-7.7.0:7
	dev-libs/libportal
	dev-libs/wayland
	gui-libs/gtk:4[wayland]
	gui-libs/libadwaita:1
	>=pantheon-base/wingpanel-9999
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
	eapply "${FILESDIR}/${P}_no-packagekit.patch"
	vala_setup
}
