# Copyright 1999-2020 Gentoo Foundation
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit gnome2 meson vala

DESCRIPTION="Configure various aspects of the security of the system"
HOMEPAGE="https://github.com/elementary/settings-security-privacy"
SRC_URI="https://github.com/elementary/settings-security-privacy/archive/14c3499f6ec92216625f68e8f111e8026e2e00dd.tar.gz -> ${P}.tar.gz"

S="${WORKDIR}/settings-security-privacy-14c3499f6ec92216625f68e8f111e8026e2e00dd"

LICENSE="GPL-3"
SLOT="3"
KEYWORDS="amd64"

RDEPEND="
	dev-libs/glib:2
	dev-libs/granite:7
	pantheon-base/settings:3
	sys-auth/polkit
	>=gui-libs/gtk-4.10:4
"
DEPEND="${RDEPEND}
	$(vala_depend)
	virtual/pkgconfig
"

src_prepare() {
	eapply_user
	vala_setup
}

src_configure() {
	local emesonargs=(
		-Dzeitgeist=disabled
	)
	meson_src_configure
}
