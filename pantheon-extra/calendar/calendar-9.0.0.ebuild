# Copyright 2023 Gentoo Foundation
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit gnome2 meson vala

DESCRIPTION="Desktop calendar app designed for elementary OS"
HOMEPAGE="https://github.com/elementary/calendar"
SRC_URI="https://github.com/elementary/calendar/archive/${PV}.tar.gz -> ${P}.tar.gz"

S="${WORKDIR}/calendar-${PV}"

LICENSE="GPL-3"
SLOT="0"
KEYWORDS="amd64"

RDEPEND="
	app-misc/geoclue:2.0
	dev-libs/folks
	dev-libs/glib:2
	>=dev-libs/granite-7.7.0:7
	dev-libs/libgee:0.8
	dev-libs/libical[glib,vala]
	dev-libs/libportal[gtk]
	>=gnome-extra/evolution-data-server-3.46.4[vala]
	media-libs/libshumate:1.0
	sci-geosciences/geocode-glib:2
	>=gui-libs/gtk-4.20:4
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
