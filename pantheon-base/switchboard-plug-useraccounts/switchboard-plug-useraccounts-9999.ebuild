# Copyright 1999-2021 Gentoo Foundation
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit git-r3 meson vala

DESCRIPTION="Switchboard User Accounts Plug"
HOMEPAGE="https://github.com/elementary/settings-useraccounts"
EGIT_REPO_URI="https://github.com/elementary/settings-useraccounts.git"
EGIT_BRANCH="main"

LICENSE="GPL-3"
SLOT="3"
KEYWORDS=""

RDEPEND="
	dev-libs/glib:2
	>=dev-libs/granite-7.4.0:7
	dev-libs/libgee:0.8
	dev-libs/libpwquality
	gnome-base/gnome-desktop:4
	pantheon-base/switchboard:3
	sys-apps/accountsservice
	>=gui-libs/gtk-4.10:4
	gui-libs/libadwaita:1
"
DEPEND="${RDEPEND}
	$(vala_depend)
	virtual/pkgconfig
"

src_prepare() {
	eapply_user
	vala_setup
}
