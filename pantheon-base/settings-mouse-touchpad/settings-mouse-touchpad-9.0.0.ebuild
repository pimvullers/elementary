# Copyright 1999-2020 Gentoo Foundation
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit meson vala

DESCRIPTION="Mouse and touchpad settings"
HOMEPAGE="https://github.com/elementary/settings-mouse-touchpad"
SRC_URI="https://github.com/elementary/settings-mouse-touchpad/archive/${PV}.tar.gz -> ${P}.tar.gz"

S="${WORKDIR}/settings-mouse-touchpad-${PV}"

LICENSE="GPL-3"
SLOT="3"
KEYWORDS="amd64"

RDEPEND="
	dev-libs/glib:2
	>=dev-libs/granite-7.7.0:7
	dev-libs/libxml2:2
	pantheon-base/settings:3
	>=gui-libs/gtk-4.22:4
"
DEPEND="${RDEPEND}
	$(vala_depend)
	virtual/pkgconfig
"

src_prepare() {
	eapply_user
	vala_setup
}
