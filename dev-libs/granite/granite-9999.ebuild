# Copyright 2026 Gentoo Authors
# Distributed under the terms of the GNU General Public License v2

EAPI=8

BUILD_DIR="${WORKDIR}/${P}-build"

inherit git-r3 gnome2 meson vala

DESCRIPTION="Elementary OS library that extends GTK+"
HOMEPAGE="https://github.com/elementary/granite"
EGIT_REPO_URI="https://github.com/elementary/granite.git"
EGIT_BRANCH="main"
SRC_URI=""

LICENSE="LGPL-3+"
SLOT="9"
KEYWORDS=""
IUSE="demo"

BDEPEND="
	$(vala_depend)
	dev-lang/sassc
	virtual/pkgconfig
"
DEPEND="
	>=dev-libs/glib-2.50:2
	dev-libs/libgee:0.8[introspection]
	>=gui-libs/gtk-4.22:4[introspection]
	!>=dev-libs/granite-9:0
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
