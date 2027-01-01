# Copyright 1999-2020 Gentoo Foundation
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit gnome2 meson vala

DESCRIPTION="Switchboard plug for Online Accounts management"
HOMEPAGE="https://github.com/elementary/settings-onlineaccounts"
SRC_URI="https://github.com/elementary/settings-onlineaccounts/archive/438ed76478a392093b6e5777883b6faaca8a32df.tar.gz -> ${P}.tar.gz"

S="${WORKDIR}/settings-onlineaccounts-438ed76478a392093b6e5777883b6faaca8a32df"

LICENSE="GPL-3"
SLOT="3"
KEYWORDS="amd64"

RDEPEND="
	dev-libs/glib:2
	>=dev-libs/granite-7.1.0:7
	>=gnome-extra/evolution-data-server-3.45.1[vala]
	pantheon-base/settings:3
	gui-libs/gtk:4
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
