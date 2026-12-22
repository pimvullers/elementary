# Copyright 1999-2026 Gentoo Authors
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit git-r3 gnome2 meson vala

DESCRIPTION="Code editor designed for elementary OS"
HOMEPAGE="https://github.com/elementary/code"
EGIT_REPO_URI="https://github.com/elementary/code.git"
EGIT_BRANCH="master"
SRC_URI=""

LICENSE="GPL-3"
SLOT="0"
KEYWORDS=""
IUSE="plugins policykit"

RDEPEND="
	plugins? (
		app-text/editorconfig-core-c
		app-text/gtkspell:3[vala]
		net-libs/libsoup:2.4
	)
	policykit? ( sys-auth/polkit )
	dev-lang/vala:0.56
	dev-libs/glib:2
	<dev-libs/granite-7:0
	dev-libs/libgee:0.8
	dev-libs/libgit2-glib
	dev-libs/libpeas:2
	gui-libs/libhandy
	media-libs/fontconfig
	x11-libs/gtk+:3
	x11-libs/gtksourceview:4
	x11-libs/pango
	x11-libs/vte:2.91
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

src_configure() {
	local emesonargs=(
		-Dplugins=$(usex plugins true false)
		-Dhave_pkexec=$(usex policykit true false)
	)
	meson_src_configure
}
