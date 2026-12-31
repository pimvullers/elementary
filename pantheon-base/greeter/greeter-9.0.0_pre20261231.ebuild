# Copyright 2021 Gentoo Authors
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit gnome2 meson vala

DESCRIPTION="LightDM Greeter for Pantheon"
HOMEPAGE="https://github.com/elementary/greeter"
SRC_URI="https://github.com/elementary/greeter/archive/957a492346773b9e213350e90cfadd04047e4f8e.tar.gz -> ${P}.tar.gz"

S="${WORKDIR}/greeter-957a492346773b9e213350e90cfadd04047e4f8e"

LICENSE="GPL-3"
SLOT="0"
KEYWORDS="amd64"

RDEPEND="
	dev-libs/glib:2
	dev-libs/granite:7
	dev-libs/wayland
	gui-libs/gtk:4[wayland]
	gui-libs/libadwaita:1
	sys-apps/accountsservice
	>=x11-misc/lightdm-1.30.0[introspection,vala]
"
DEPEND="${RDEPEND}"
BDEPEND="
	$(vala_depend)
	sys-devel/gettext
	dev-util/wayland-scanner
	virtual/pkgconfig
"

src_prepare() {
	eapply_user
	vala_setup
}
