# Copyright 1999-2026 Gentoo Authors
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit git-r3 gnome2 meson vala

DESCRIPTION="Network indicator for Wingpanel"
HOMEPAGE="https://github.com/elementary/panel-network"
EGIT_REPO_URI="https://github.com/elementary/panel-network.git"
EGIT_BRANCH="main"
SRC_URI=""

LICENSE="LGPL-2.1"
SLOT="0"
KEYWORDS=""

RDEPEND="
	>=dev-libs/glib-2.74:2
	dev-libs/granite:7
	gui-libs/gtk:4
	net-libs/libnma
	>=net-misc/networkmanager-1.24
	sys-auth/polkit
	>=pantheon-base/wingpanel-9999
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
