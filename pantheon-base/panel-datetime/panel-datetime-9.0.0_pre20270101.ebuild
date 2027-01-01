# Copyright 1999-2026 Gentoo Authors
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit gnome2 meson vala

DESCRIPTION="Date & Time indicator for Wingpanel"
HOMEPAGE="https://github.com/elementary/panel-datetime"
SRC_URI="https://github.com/elementary/panel-datetime/archive/330132f7e6e0089f93db838b0cbf320926a78294.tar.gz -> ${P}.tar.gz"

S="${WORKDIR}/panel-datetime-330132f7e6e0089f93db838b0cbf320926a78294"

LICENSE="GPL-3"
SLOT="0"
KEYWORDS="amd64"

RDEPEND="
	dev-libs/glib:2
	>=dev-libs/granite-7.7.0:7
	dev-libs/libical
	gnome-extra/evolution-data-server[vala]
	gui-libs/gtk:4
	gui-libs/libadwaita:1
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
