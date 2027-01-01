# Copyright 1999-2026 Gentoo Authors
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit gnome2 meson vala

DESCRIPTION="Nightlight indicator for Wingpanel"
HOMEPAGE="https://github.com/elementary/panel-nightlight"
SRC_URI="https://github.com/elementary/panel-nightlight/archive/13c1e311fe0d9b3aa47a68ff3d282c914201f004.tar.gz -> ${P}.tar.gz"

S="${WORKDIR}/panel-nightlight-13c1e311fe0d9b3aa47a68ff3d282c914201f004"

LICENSE="GPL-2"
SLOT="0"
KEYWORDS="amd64"

RDEPEND="
	dev-libs/glib:2
	dev-libs/granite:7
	>=gui-libs/gtk-4.22:4
	>=pantheon-base/wingpanel-9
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
