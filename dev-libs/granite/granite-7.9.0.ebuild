# Copyright 1999-2026 Gentoo Authors
# Distributed under the terms of the GNU General Public License v2

EAPI=8

BUILD_DIR="${WORKDIR}/${P}-build"

inherit gnome2 meson vala

DESCRIPTION="Elementary OS library that extends GTK+"
HOMEPAGE="https://github.com/elementary/granite"
SRC_URI="https://github.com/elementary/${PN}/archive/${PV}.tar.gz -> ${P}.tar.gz"

LICENSE="LGPL-3+"
SLOT="7"
KEYWORDS="amd64"
IUSE="demo"

BDEPEND="
	$(vala_depend)
	dev-lang/sassc
	virtual/pkgconfig
"
DEPEND="
	>=dev-libs/glib-2.50:2
	dev-libs/libgee:0.8[introspection]
	gui-libs/gtk:4[introspection]
	!>=dev-libs/granite-7:0
	demo? ( media-libs/libshumate:1.0[introspection,vala] )
"
RDEPEND="${DEPEND}"

src_prepare() {
	default
	vala_setup
}

src_configure() {
	local emesonargs=(
		-Ddemo=$(usex demo true false)
		-Ddocumentation=false
	)
	meson_src_configure
}
