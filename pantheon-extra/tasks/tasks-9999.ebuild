# Copyright 1999-2019 Gentoo Foundation
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit git-r3 gnome2 meson vala

DESCRIPTION="Elementary OS tasks and reminders"
HOMEPAGE="https://github.com/elementary/tasks"
EGIT_REPO_URI="https://github.com/elementary/tasks.git"
EGIT_BRANCH="main"
SRC_URI=""

LICENSE="GPL-3"
SLOT="0"
KEYWORDS=""

RDEPEND="
	>=dev-libs/glib-2.68:2
	>=dev-libs/granite-7.7.0:7
	dev-libs/libical[glib,vala]
	dev-libs/libportal[gtk]
	>=gnome-extra/evolution-data-server-3.46.4[vala]
	media-libs/libshumate:1.0
	sci-geosciences/geocode-glib:2
	app-misc/geoclue:2.0
	>=gui-libs/gtk-4.12:4
	>=gui-libs/libadwaita-1.4:1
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
