# Copyright 2025 Gentoo Foundation
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit git-r3 gnome2 meson vala

DESCRIPTION="Map viewer designed for elementary OS"
HOMEPAGE="https://github.com/elementary/maps"
EGIT_REPO_URI="https://github.com/elementary/maps.git"
EGIT_BRANCH="main"
SRC_URI=""

LICENSE="GPL-3"
SLOT="0"
KEYWORDS=""

RDEPEND="
	>=dev-libs/glib-2.74:2
	>=dev-libs/granite-7.6.0:7
	media-libs/libshumate:1.0
	>=sci-geosciences/geocode-glib-3.26.3:2
	app-misc/geoclue:2.0
	gui-libs/gtk:4
	gui-libs/libadwaita:1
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
