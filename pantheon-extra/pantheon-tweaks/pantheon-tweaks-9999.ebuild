# Copyright 2022 Gentoo Foundation
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit git-r3 gnome2 meson vala

DESCRIPTION="A system settings panel for the Pantheon DE"
HOMEPAGE="https://github.com/pantheon-tweaks/pantheon-tweaks"
EGIT_REPO_URI="https://github.com/pantheon-tweaks/pantheon-tweaks.git"
EGIT_BRANCH="main"
SRC_URI=""

LICENSE="GPL-3"
SLOT="0"
KEYWORDS=""

RDEPEND="
	>=dev-libs/glib-2.74:2
	>=dev-libs/granite-7.7.0:7
	dev-libs/libgee:0.8
	>=gui-libs/gtk-4.18:4
	>=pantheon-base/settings-8.0.0:3
	x11-libs/pango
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
