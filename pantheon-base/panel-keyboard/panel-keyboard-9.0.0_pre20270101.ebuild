# Copyright 1999-2026 Gentoo Authors
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit gnome2 meson vala

DESCRIPTION="Keyboard indicator for Wingpanel"
HOMEPAGE="https://github.com/elementary/panel-keyboard"
SRC_URI="https://github.com/elementary/panel-keyboard/archive/6e392db6865b75adaaa1fe8ef663f34460035398.tar.gz -> ${P}.tar.gz"

S="${WORKDIR}/panel-keyboard-6e392db6865b75adaaa1fe8ef663f34460035398"

LICENSE="GPL-3"
SLOT="0"
KEYWORDS="amd64"

RDEPEND="
	app-i18n/ibus[vala]
	dev-libs/glib:2
	>=dev-libs/granite-7.6.0:7
	dev-libs/libxml2
	>=gui-libs/gtk-4.20:4
	>=pantheon-base/wingpanel-9
	x11-misc/xkeyboard-config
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
