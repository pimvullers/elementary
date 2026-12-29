# Copyright 2021 Gentoo Foundation
# Distributed under the terms of the GNU General Public License v2

EAPI=8

DESCRIPTION="Pantheon DE meta package"
HOMEPAGE="https://elementary.io/"

LICENSE="metapackage"
SLOT="0"
KEYWORDS="amd64"
IUSE="accessibility bluetooth cups +icons libnotify +minimal networkmanager pulseaudio refind +themes upnp upower input_devices_wacom"

RDEPEND="
	bluetooth? (
		pantheon-base/settings-bluetooth:3
		pantheon-base/panel-bluetooth
		pantheon-base/bluetooth-daemon
	)
	cups? (
		pantheon-base/settings-printers:3
		pantheon-extra/print
	)
	input_devices_wacom? (
		pantheon-base/settings-wacom:3
	)
	media-fonts/inter
	!minimal? (
		app-editors/code
		pantheon-extra/bookworm
		pantheon-extra/calculator
		pantheon-extra/calendar
		pantheon-extra/camera
		pantheon-extra/mail
		pantheon-extra/maps
		pantheon-extra/music
		pantheon-extra/photos
		pantheon-extra/screenshot
		pantheon-extra/tasks
		pantheon-extra/pantheon-tweaks
		pantheon-extra/videos
		pantheon-extra/shortcut-overlay
		pantheon-extra/pantheon-agent-geoclue2
		pantheon-base/pantheon-agent-polkit
		pantheon-base/portals
	)
	networkmanager? (
		pantheon-base/settings-network:3
		pantheon-base/panel-network
		!minimal? (
			pantheon-extra/capnet-assist
		)
	)
	themes? (
		icons? ( x11-themes/elementary-icons-theme )
		refind? ( x11-themes/elementary-refind-theme )
		x11-themes/elementary-sound-theme
		x11-themes/elementary-theme
		x11-themes/elementary-wallpapers
	)
	upnp? (
		net-misc/rygel
		pantheon-base/settings-sharing:3
	)
	libnotify? (
		pantheon-base/settings-notifications:3
		pantheon-base/panel-notifications
		pantheon-base/notifications
	)
	pantheon-base/applications-menu
	pantheon-base/files
	pantheon-base/greeter
	pantheon-base/session-settings[accessibility?]
	pantheon-base/default-settings
	pantheon-base/settings-daemon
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
  pantheon-base/quick-settings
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
