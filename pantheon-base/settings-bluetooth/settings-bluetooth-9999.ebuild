# Copyright 1999-2019 Gentoo Foundation
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit git-r3 meson vala

DESCRIPTION="Switchboard plug to setup bluetooth devices"
HOMEPAGE="https://github.com/elementary/settings-bluetooth"
EGIT_REPO_URI="https://github.com/elementary/settings-bluetooth.git"
EGIT_BRANCH="main"

LICENSE="LGPL-2.1"
SLOT="3"
KEYWORDS=""

RDEPEND="
	dev-libs/glib:2
	>=dev-libs/granite-7.4.0:7
	pantheon-base/settings:3
	gui-libs/gtk:4
	>=gui-libs/libadwaita-1.4:1
	>=pantheon-base/bluetooth-daemon-1.1.0
"
DEPEND="${RDEPEND}
	$(vala_depend)
	virtual/pkgconfig
"

src_prepare() {
	eapply_user
	vala_setup
}
