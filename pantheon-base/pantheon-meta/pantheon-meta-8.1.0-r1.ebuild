# Copyright 2021 Gentoo Foundation
# Distributed under the terms of the GNU General Public License v2

EAPI=8

DESCRIPTION="Pantheon DE meta package"
HOMEPAGE="https://elementary.io/"

LICENSE="metapackage"
SLOT="0"
KEYWORDS="amd64"
IUSE="accessibility bluetooth cups libnotify +minimal networkmanager pulseaudio upnp upower input_devices_wacom quick-settings user-session"

RDEPEND="
	accessibility? (
		pantheon-base/wingpanel-indicator-a11y
	)
	bluetooth? (
		pantheon-base/settings-bluetooth:3
		pantheon-base/panel-bluetooth
		pantheon-base/bluetooth-daemon
	)
	cups? (
		pantheon-base/settings-printers:3
		pantheon-extra/contract-print
	)
	input_devices_wacom? (
		pantheon-base/settings-wacom:3
	)
	media-fonts/inter
	!minimal? (
		app-editors/pantheon-code
		pantheon-extra/bookworm
		pantheon-extra/pantheon-calculator
		pantheon-extra/pantheon-calendar
		pantheon-extra/pantheon-camera
		pantheon-extra/pantheon-mail
		pantheon-extra/pantheon-maps
		pantheon-extra/pantheon-music
		pantheon-extra/pantheon-photos
		pantheon-extra/pantheon-screenshot
		pantheon-extra/pantheon-tasks
		pantheon-extra/pantheon-tweaks
		pantheon-extra/pantheon-videos
		pantheon-extra/shortcut-overlay
		pantheon-extra/pantheon-agent-geoclue2
		pantheon-extra/pantheon-agent-polkit
		sys-apps/xdg-desktop-portal-pantheon
	)
	networkmanager? (
		pantheon-base/settings-network:3
		pantheon-base/panel-network
		!minimal? (
			pantheon-extra/pantheon-capnet-assist
		)
	)
	upnp? (
		net-misc/rygel
		pantheon-base/settings-sharing:3
	)
	libnotify? (
		pantheon-base/settings-notifications:3
		pantheon-base/panel-notifications
		x11-misc/pantheon-notification-daemon
	)
	pantheon-base/applications-menu
	pantheon-base/pantheon-files
	pantheon-base/pantheon-greeter
	pantheon-base/pantheon-shell[accessibility?]
	pantheon-base/pantheon-settings
	pantheon-base/pantheon-settings-daemon
	pantheon-base/settings:3
	pantheon-base/settings-system:3
	pantheon-base/settings-applications:3
	pantheon-base/settings-datetime:3
	pantheon-base/settings-display:3
	pantheon-base/settings-keyboard:3
	pantheon-base/settings-locale:3
	pantheon-base/settings-mouse-touchpad:3
	pantheon-base/settings-onlineaccounts:3
	pantheon-base/settings-desktop:3
	pantheon-base/settings-screentime-limits:3
	pantheon-base/settings-security-privacy:3
	pantheon-base/settings-useraccounts:3
	pantheon-base/wingpanel
	pantheon-base/panel-datetime
	pantheon-base/panel-keyboard
	pantheon-base/panel-nightlight
	quick-settings? (
		pantheon-base/quick-settings
		user-session? (
			pantheon-base/wingpanel-indicator-session
		)
	)
	!quick-settings? (
		pantheon-base/wingpanel-indicator-session
	)
	pulseaudio? (
		pantheon-base/settings-sound:3
		pantheon-base/panel-sound
	)
	upower? (
		pantheon-base/settings-power:3
		pantheon-base/panel-power
	)
	x11-misc/lightdm
	x11-terms/pantheon-terminal
"
