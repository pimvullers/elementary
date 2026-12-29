# Copyright 1999-2020 Gentoo Foundation
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit git-r3 meson vala

DESCRIPTION="Settings plug to show displays information"
HOMEPAGE="https://github.com/elementary/settings-display"
EGIT_REPO_URI="https://github.com/elementary/settings-display.git"
EGIT_BRANCH="main"

LICENSE="GPL-3"
SLOT="3"
KEYWORDS=""

RDEPEND="
	!pantheon-base/settings-display:0
	dev-libs/glib:2
	>=dev-libs/granite-7.7.0:7
	pantheon-base/settings:3
	pantheon-base/pantheon-wayland
	>=gui-libs/gtk-4.22:4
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
