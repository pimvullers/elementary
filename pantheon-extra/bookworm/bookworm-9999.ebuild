# Copyright 2022 Gentoo Authors
# Distributed under the terms of the GNU General Public License v2

EAPI=8

PYTHON_COMPAT=( python3_{11,12,13,14,15} )

inherit git-r3 gnome2 meson python-single-r1 vala

DESCRIPTION="A simple ebook reader for Elementary OS "
HOMEPAGE="https://babluboy.github.io/bookworm/"
EGIT_REPO_URI="https://github.com/babluboy/bookworm.git"
EGIT_BRANCH="master"
SRC_URI=""

LICENSE="GPL-3"
SLOT="0"
KEYWORDS=""
IUSE="comics"
DEPEND="
	app-text/poppler[utils]
	x11-libs/gtk+:3
	dev-libs/libgee:0.8
	<dev-libs/granite-7:0
	dev-db/sqlite:3
	dev-libs/libxml2
	net-libs/webkit-gtk:4.1
	dev-libs/appstream
"
RDEPEND="${DEPEND}
	app-arch/unzip
	dev-python/html2text
	${PYTHON_DEPS}
	comics? ( app-arch/unar )"
REQUIRED_USE="${PYTHON_REQUIRED_USE}"
BDEPEND="
	$(vala_depend)
	sys-devel/gettext
	virtual/pkgconfig
"

src_prepare() {
	eapply_user
	vala_setup
}

src_install() {
	meson_src_install
	python_fix_shebang "${ED}/usr/share/bookworm/scripts/mobi_lib"/*.py
}
