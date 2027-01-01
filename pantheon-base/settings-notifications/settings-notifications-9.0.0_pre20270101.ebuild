# Copyright 1999-2020 Gentoo Foundation
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit meson vala

DESCRIPTION="Configure which apps should be allowed to show notifications"
HOMEPAGE="https://github.com/elementary/settings-notifications"
SRC_URI="https://github.com/elementary/settings-notifications/archive/a71531c7ed0e8c323ffcaa966ab0383376cb48eb.tar.gz -> ${P}.tar.gz"

S="${WORKDIR}/settings-notifications-a71531c7ed0e8c323ffcaa966ab0383376cb48eb"

LICENSE="GPL-3"
SLOT="3"
KEYWORDS="amd64"

RDEPEND="
	dev-libs/glib:2
	dev-libs/granite:7
	pantheon-base/settings:3
	>=gui-libs/gtk-4.20:4
	>=gui-libs/libadwaita-1.4:1
"
DEPEND="${RDEPEND}
	$(vala_depend)
	virtual/pkgconfig
"

src_prepare() {
	eapply_user
	vala_setup
}
