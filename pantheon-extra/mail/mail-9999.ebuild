# Copyright 1999-2017 Gentoo Foundation
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit git-r3 gnome2 meson vala

DESCRIPTION="Elementary OS mail reader"
HOMEPAGE="https://github.com/elementary/mail"
EGIT_REPO_URI="https://github.com/elementary/mail.git"
EGIT_BRANCH="master"
SRC_URI=""

LICENSE="GPL-3"
SLOT="0"
KEYWORDS=""

RDEPEND="
	dev-libs/glib:2
	<dev-libs/granite-7:0
	dev-libs/folks
	dev-libs/libgee:0.8
	gui-libs/libhandy:1
	dev-libs/libportal[gtk]
	net-libs/webkit-gtk:4.1
	>=gnome-extra/evolution-data-server-3.58[vala]
	x11-libs/gtk+:3
"
DEPEND="${RDEPEND}"
BDEPEND="
	$(vala_depend)
	sys-devel/gettext
	virtual/pkgconfig
"

src_prepare() {
	rm "${S}/vapi/camel-1.2.vapi"

	eapply_user
	vala_setup
}
