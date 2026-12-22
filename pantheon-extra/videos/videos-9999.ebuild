# Copyright 2021 Gentoo Foundation
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit git-r3 gnome2 meson vala

DESCRIPTION="Video player and library app designed for elementary OS"
HOMEPAGE="https://github.com/elementary/videos"
EGIT_REPO_URI="https://github.com/elementary/videos.git"
EGIT_BRANCH="main"
SRC_URI=""

LICENSE="GPL-3"
SLOT="0"
KEYWORDS=""

RDEPEND="
	dev-libs/glib:2
	>=dev-libs/granite-7.3.0:7
	dev-libs/libgee:0.8
	media-plugins/gst-plugins-meta:1.0
	media-libs/gst-plugins-base:1.0
	media-libs/gstreamer:1.0
	>=gui-libs/gtk-4.10:4
	gui-libs/libadwaita:1
	x11-libs/gdk-pixbuf:2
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
