# Copyright 1999-2020 Gentoo Foundation
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit gnome2 meson vala xdg

DESCRIPTION="Modular desktop settings hub"
HOMEPAGE="https://github.com/elementary/settings"
SRC_URI="https://github.com/elementary/settings/archive/refs/tags/${PV}.tar.gz -> ${P}.tar.gz"

S="${WORKDIR}/settings-${PV}"

LICENSE="GPL-3"
SLOT="3"
KEYWORDS="amd64"
IUSE="examples"

RDEPEND="
	>=dev-libs/glib-2.32:2
	>=dev-libs/granite-7.7.0:7
	dev-libs/libgee:0.8
	>=gui-libs/gtk-4.20:4
	>=gui-libs/libadwaita-1.4:1
"
DEPEND="${RDEPEND}
	$(vala_depend)
	virtual/pkgconfig
"

src_prepare() {
	eapply_user
	vala_setup
}

src_configure() {
	local emesonargs=(
		-Dexample=$(usex examples true false)
	)
	meson_src_configure
}
