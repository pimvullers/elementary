# Copyright 1999-2026 Gentoo Authors
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit gnome2 meson vala

DESCRIPTION="Sound indicator for Wingpanel"
HOMEPAGE="https://github.com/elementary/panel-sound"
SRC_URI="https://github.com/elementary/panel-sound/archive/8cedd76b05b79408efbb58510f78b2d9e4ba5599.tar.gz -> ${P}.tar.gz"

S="${WORKDIR}/panel-sound-8cedd76b05b79408efbb58510f78b2d9e4ba5599"

LICENSE="GPL-3"
SLOT="0"
KEYWORDS="amd64"

RDEPEND="
	dev-libs/glib:2
	>=dev-libs/granite-7.7.0:7
	>=gui-libs/gtk-4.22:4[wayland]
	media-libs/libcanberra
	media-libs/libpulse[glib]
	x11-libs/libnotify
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
