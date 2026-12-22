# Copyright 1999-2021 Gentoo Foundation
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit git-r3 gnome2 meson vala

DESCRIPTION="Pantheon Polkit Agent"
HOMEPAGE="https://github.com/elementary/pantheon-agent-polkit"
EGIT_REPO_URI="https://github.com/elementary/pantheon-agent-polkit.git"
EGIT_BRANCH="main"
SRC_URI=""

LICENSE="LGPL-2.1"
SLOT="0"
KEYWORDS=""

RDEPEND="
	app-crypt/gcr:4
	gui-libs/libadwaita:1
	dev-libs/glib:2
	>=dev-libs/granite-7.7.0:7
	sys-auth/polkit[introspection]
	gui-libs/gtk:4
	>=pantheon-base/pantheon-wayland-1.1.0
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
