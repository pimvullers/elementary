# Copyright 1999-2021 Gentoo Foundation
# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit git-r3 gnome2 meson vala

DESCRIPTION="Elementary Monitor"
HOMEPAGE="https://github.com/elementary/monitor"
EGIT_REPO_URI="https://github.com/elementary/monitor.git"
EGIT_BRANCH="main"
SRC_URI=""

LICENSE="GPL-3"
SLOT="0"
KEYWORDS=""

# Optional features from meson_options.txt
IUSE="video_cards_nvidia wingpanel-indicator"

# Build-time dependencies (map from upstream README)
DEPEND="
	dev-libs/glib:2
	dev-lang/sassc
	$(vala_depend)
	sys-devel/gettext
	virtual/pkgconfig
	dev-libs/libgee:0.8
	>=dev-libs/granite-7.7.0:7
	gnome-base/libgtop:2
	gui-libs/libadwaita:1
	sys-apps/flatpak
	dev-libs/json-glib
	sys-fs/udisks:2
	>=gui-libs/gtk-4.20:4[X]
	dev-libs/live-chart
	sys-apps/pciutils
	sys-apps/systemd
	x11-libs/libX11
	video_cards_nvidia? ( x11-drivers/nvidia-drivers )
	wingpanel-indicator? ( >=pantheon-base/wingpanel-9 gui-libs/gtk:4 )
"

# Runtime dependencies
RDEPEND="
	dev-libs/glib:2
	>=dev-libs/granite-7.7.0:7
	dev-libs/libgee:0.8
	gui-libs/libadwaita:1
	dev-libs/json-glib
	sys-fs/udisks:2
	sys-apps/flatpak
	>=gui-libs/gtk-4.20:4[X]
	dev-libs/live-chart
	sys-apps/pciutils
	sys-apps/systemd
	x11-libs/libX11
	video_cards_nvidia? ( x11-drivers/nvidia-drivers )
	wingpanel-indicator? ( >=pantheon-base/wingpanel-9 gui-libs/gtk:4 )
"

src_configure() {
	local emesonargs=(
		"-Dindicator-wingpanel=$(usex wingpanel-indicator enabled disabled)"
		"-Dnvidia=$(usex video_cards_nvidia enabled disabled)"
	)

	meson_src_configure
}

src_prepare() {
	default
	vala_setup
}
