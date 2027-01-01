# Copyright 1999-2020 Gentoo Foundation
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit git-r3 gnome2 meson vala

DESCRIPTION="Switchboard plug for Online Accounts management"
HOMEPAGE="https://github.com/elementary/settings-onlineaccounts"
EGIT_REPO_URI="https://github.com/elementary/settings-onlineaccounts.git"
EGIT_BRANCH="main"
SRC_URI=""

LICENSE="GPL-3"
SLOT="3"
KEYWORDS=""

RDEPEND="
	dev-libs/glib:2
	>=dev-libs/granite-7.1.0:7
	pantheon-base/settings:3
	>=gnome-extra/evolution-data-server-3.45.1[vala]
	gui-libs/gtk:4
	>=gui-libs/libadwaita-1.4:1
"
DEPEND="${RDEPEND}
	$(vala_depend)
	virtual/pkgconfig"

src_prepare() {
	eapply_user
	vala_setup
}
