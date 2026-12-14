#!/bin/sh
# hybrid-d77 :: install one of the hybrid-d77 sessions (sway, niri or
# spitfire) on top of an existing Chimera Linux system, without the ISO.
# Works on x86_64 and aarch64 (issue #3: Chimera base on a Pinebook Pro).
#
#   doas sh install.sh <sway|niri|spitfire> [options]
#
#   --user NAME   the account whose home gets the dotfiles (default: the
#                 user who ran doas/sudo, else the only one under /home)
#   --no-user     don't touch any home; only /etc/skel is set up
#   --minimal     the session only, without the ISO's application set
#                 (firefox, thunderbird, mpv, neovim, the dev tools...)
#   --keep-os-release
#                 leave /etc/os-release as Chimera's
#   --yes         don't ask for confirmation
#
# What it does, mirroring what the ISO build does (vendor/chimera-live/
# mklive-image.sh for the package lists, mklive.sh and
# pkg/h77-installer/files/post-install for the rest):
#   1. downloads this project's own packages from the GitHub release for
#      this architecture ("h77-pkgs" on x86_64, "h77-pkgs-<arch>"
#      elsewhere), checks SHA256SUMS and trusts that release's key --
#      the same way h77-update does, into the same place, so h77-update
#      keeps working afterwards;
#   2. apk adds the variant's packages (Chimera's main + user repos plus
#      that local repo);
#   3. points /etc/os-release at hybrid-d77's, copies the default home
#      to /etc/skel, puts amorphis' PAM policy in /etc/pam.d (spitfire);
#   4. enables polkitd, networkmanager, seatd, rtkit and syslog-ng at
#      boot and adds the user to network, storage, audio and video;
#   5. copies the default home into the user's home. A file already
#      there that differs is kept as <file>.h77-bak-<date> first.
#
# Not installed, unlike the ISO: the kernel and the live/installer bits
# (base-live, h77-installer, h77-install-scripts, mocinha) -- the system
# already has its own kernel and bootloader, and they're left alone.
#
# The package lists below are copies of mklive-image.sh's: keep the
# two in step when one changes.
set -eu

REPO="${HYBRID_D77_REPO:-dani-77/hybrid-d77}"

# H77_COMMON_PKGS, split in two: what the session needs, and the
# applications the ISO adds on top (skipped with --minimal).
SESSION_PKGS="chimera-repo-user \
foot brightnessctl grim slurp wl-clipboard \
fuzzel fonts-hack-ttf fonts-nerd-hack fonts-font-awesome-otf bash \
curl jq \
elogind libseat-seatd libseat-seatd-dinit mate-polkit \
dbus dbus-dinit polkit polkit-dinit \
networkmanager networkmanager-dinit power-profiles-daemon \
pipewire wireplumber pavucontrol alsa-utils \
xdg-desktop-portal xdg-desktop-portal-gtk \
xdg-user-dirs xdg-user-dirs-gtk xdg-utils \
udisks udiskie udiskie-dinit \
qt6ct kvantum breeze-gtk nwg-look papirus-icon-theme \
thunar file-roller musl-locales dialog \
h77-dots h77-welcome guzzinit"

APP_PKGS="wget2 firefox thunderbird \
acpi bash-completion bc-gh cmus cups system-config-printer \
fastfetch feh gettext htop inxi imagemagick mousepad mpv \
nano smartmontools transmission ufw unzip usbutils \
neovim yt-dlp zathura zathura-pdf-poppler gnome-calculator \
git clang gmake tree-sitter-cli"

SWAY_PKGS="sway swaybg swaylock swayidle swayimg waybar \
swaync wmenu cliphist wlsunset xwayland-satellite \
playerctl python-gobject xdg-desktop-portal-wlr \
h77-sway-dots"

NIRI_PKGS="niri xwayland-satellite swaybg swaync swayidle xdg-desktop-portal-gnome \
quickshell-h77 matugen utumno qsd77 upower eww atop \
h77-niri-dots"

SPITFIRE_PKGS="spitfire xwayland-satellite xdg-desktop-portal-wlr gnome-keyring swayidle \
quickshell-h77 qsd77 pmmac amorphis awww matugen qt6-qtmultimedia \
upower wlsunset \
h77-spitfire-dots"

# Same list as h77-installer's post-install.
SERVICES="polkitd networkmanager seatd rtkit syslog-ng"
GROUPS="network storage audio video"

msg() { printf '>> %s\n' "$*"; }
warn() { printf '!! %s\n' "$*" >&2; }
die() { warn "$*"; exit 1; }

usage() {
	sed -n '5,16p' "$0" 2> /dev/null | sed 's/^# \{0,1\}//' >&2 ||
		echo "usage: install.sh <sway|niri|spitfire> [--user NAME|--no-user] [--minimal] [--keep-os-release] [--yes]" >&2
	exit 1
}

VARIANT=""
TARGET_USER=""
NO_USER=0
MINIMAL=0
KEEP_OS_RELEASE=0
YES=0

while [ $# -gt 0 ]; do
	case "$1" in
		sway|niri|spitfire) VARIANT="$1" ;;
		--user) [ $# -ge 2 ] || usage; TARGET_USER="$2"; shift ;;
		--user=*) TARGET_USER="${1#--user=}" ;;
		--no-user) NO_USER=1 ;;
		--minimal) MINIMAL=1 ;;
		--keep-os-release) KEEP_OS_RELEASE=1 ;;
		--yes|-y) YES=1 ;;
		-h|--help) usage ;;
		*) warn "unknown argument: $1"; usage ;;
	esac
	shift
done

[ -n "$VARIANT" ] || usage
[ "$(id -u)" -eq 0 ] || die "run as root (doas sh install.sh $VARIANT)"
command -v apk > /dev/null || die "apk not found -- this is for Chimera Linux"
if [ -r /etc/os-release ]; then
	# shellcheck disable=SC1091
	. /etc/os-release
	case " ${ID:-} ${ID_LIKE:-} " in
		*" chimera "*) ;;
		*) die "this doesn't look like Chimera Linux (ID=${ID:-?})" ;;
	esac
fi

ARCH=$(apk --print-arch)
case "$ARCH" in
	x86_64) TAG="h77-pkgs" ;;
	*) TAG="h77-pkgs-$ARCH" ;;
esac

case "$VARIANT" in
	sway) VARIANT_PKGS="$SWAY_PKGS" ;;
	niri) VARIANT_PKGS="$NIRI_PKGS" ;;
	spitfire) VARIANT_PKGS="$SPITFIRE_PKGS" ;;
esac

# The three *-dots packages all ship the same files (.profile, README.md
# ...) in /usr/share/hybrid-d77/skel, so apk can't have two at once.
for v in sway niri spitfire; do
	[ "$v" = "$VARIANT" ] && continue
	if apk info -e "h77-$v-dots" > /dev/null 2>&1; then
		die "the $v variant is installed (h77-$v-dots); remove it first: apk del h77-$v-dots"
	fi
done

if [ "$NO_USER" -eq 0 ] && [ -z "$TARGET_USER" ]; then
	TARGET_USER="${DOAS_USER:-${SUDO_USER:-}}"
	if [ -z "$TARGET_USER" ] || [ "$TARGET_USER" = root ]; then
		TARGET_USER=""
		n=0
		for d in /home/*/; do
			[ -d "$d" ] || continue
			n=$((n + 1))
			TARGET_USER=$(basename "$d")
		done
		[ "$n" -le 1 ] || die "several users under /home: pick one with --user NAME (or --no-user)"
	fi
	[ -n "$TARGET_USER" ] || die "no user found: create one first (useradd -m NAME), or pass --no-user"
fi
TARGET_HOME=""
if [ -n "$TARGET_USER" ]; then
	TARGET_HOME=$(awk -F: -v u="$TARGET_USER" '$1 == u { print $6 }' /etc/passwd)
	[ -n "$TARGET_HOME" ] || die "no such user: $TARGET_USER"
	[ -d "$TARGET_HOME" ] || die "$TARGET_USER's home ($TARGET_HOME) doesn't exist"
fi

PKGS="$SESSION_PKGS $VARIANT_PKGS"
[ "$MINIMAL" -eq 1 ] || PKGS="$PKGS $APP_PKGS"

echo "hybrid-d77 $VARIANT on this Chimera system ($ARCH)"
echo "  packages:  ${VARIANT} session$([ "$MINIMAL" -eq 1 ] || echo ' + the ISO application set'), from Chimera and the $TAG release"
echo "  services:  $SERVICES (at next boot)"
if [ -n "$TARGET_USER" ]; then
	echo "  user:      $TARGET_USER ($TARGET_HOME): default home copied in, groups $GROUPS"
else
	echo "  user:      none (only /etc/skel)"
fi
[ "$KEEP_OS_RELEASE" -eq 1 ] || echo "  os-release: hybrid-d77 (Chimera stays in ID_LIKE)"
if [ "$YES" -eq 0 ]; then
	if [ -r /dev/tty ]; then
		printf 'Continue? [y/N] '
		read -r ans < /dev/tty || ans=""
		case "$ans" in
			[yYsS]*) ;;
			*) die "cancelled" ;;
		esac
	else
		die "no terminal to confirm on: pass --yes"
	fi
fi

# --- 1. the packages this project builds ----------------------------
msg "enabling Chimera's user repository"
apk add chimera-repo-user
apk update
apk add curl jq

api="https://api.github.com/repos/${REPO}/releases/tags/${TAG}"
msg "fetching $TAG from $REPO"
json=$(curl -fsSL "$api") || die "couldn't read the $TAG release (no internet, or no build for $ARCH?)"

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT INT TERM
echo "$json" | jq -r '.assets[] | "\(.name) \(.browser_download_url)"' |
	while read -r name url; do
		curl -fsSL -o "$tmp/$name" "$url"
	done
[ -f "$tmp/SHA256SUMS" ] || die "the release has no SHA256SUMS -- not installing unverified packages"
(cd "$tmp" && sha256sum -c SHA256SUMS) > /dev/null || die "checksum mismatch in the downloaded packages"

pubkey=$(find "$tmp" -maxdepth 1 -name '*.rsa.pub' | head -1)
[ -n "$pubkey" ] || die "no *.rsa.pub in the release"
mkdir -p /etc/apk/keys
cp -f "$pubkey" "/etc/apk/keys/$(basename "$pubkey")"

# Same place h77-update uses.
repodir=/var/cache/h77-update/hybrid
rm -rf "$repodir"
mkdir -p "$repodir/$ARCH"
mv "$tmp"/*.apk "$tmp"/APKINDEX.tar.gz "$repodir/$ARCH/"

# --- 2. install -------------------------------------------------------
msg "installing packages"
# shellcheck disable=SC2086 # word lists on purpose
apk add --repository "file://$repodir" $PKGS

# --- 3. the image-build steps from mklive.sh ---------------------------
if [ "$KEEP_OS_RELEASE" -eq 0 ] && [ -f /usr/lib/hybrid-d77-os-release ]; then
	msg "/etc/os-release -> hybrid-d77"
	rm -f /etc/os-release
	ln -s ../usr/lib/hybrid-d77-os-release /etc/os-release
fi

if [ -d /usr/share/hybrid-d77/skel ]; then
	msg "default home -> /etc/skel"
	# File by file with cp -Pp rather than mklive.sh's `cp -a`:
	# chimerautils' cp -a also copies ACLs through openat2(2), which
	# qemu-user doesn't implement (it failed when tested on aarch64 under
	# emulation), and tar isn't on every Chimera system.
	(
		cd /usr/share/hybrid-d77/skel
		find . -type d | while IFS= read -r d; do
			mkdir -p "/etc/skel/$d"
		done
		find . ! -type d | while IFS= read -r f; do
			rm -f "/etc/skel/$f"
			cp -Pp "$f" "/etc/skel/$f"
		done
	)
fi

if [ -f /usr/lib/pam.d/amorphis ]; then
	msg "amorphis PAM policy -> /etc/pam.d"
	mkdir -p /etc/pam.d
	cp -p /usr/lib/pam.d/amorphis /etc/pam.d/amorphis
fi

# --- 4. services and groups (h77-installer's post-install) --------------
# boot.d links, not `dinitctl enable`: that would start NetworkManager
# right now, next to whatever is managing the network at the moment.
msg "enabling services at boot"
mkdir -p /etc/dinit.d/boot.d
for svc in $SERVICES; do
	if [ -f "/usr/lib/dinit.d/$svc" ]; then
		ln -sf "../$svc" "/etc/dinit.d/boot.d/$svc"
		echo "   + $svc"
	fi
done
for svc in dhcpcd iwd wpa_supplicant connmand; do
	if [ -e "/etc/dinit.d/boot.d/$svc" ]; then
		warn "$svc is also enabled at boot and may fight NetworkManager over the network: dinitctl disable $svc"
	fi
done

if [ -n "$TARGET_USER" ]; then
	for g in $GROUPS; do
		if grep -q "^$g:" /etc/group; then
			usermod -aG "$g" "$TARGET_USER"
		fi
	done
	msg "$TARGET_USER added to: $GROUPS"
fi

# --- 5. the user's home -------------------------------------------------
if [ -n "$TARGET_USER" ] && [ -d /usr/share/hybrid-d77/skel ]; then
	msg "default home -> $TARGET_HOME"
	stamp=$(date +%Y%m%d%H%M%S)
	ugroup=$(id -gn "$TARGET_USER")
	(
		cd /usr/share/hybrid-d77/skel
		find . -type d | while IFS= read -r d; do
			if [ ! -d "$TARGET_HOME/$d" ]; then
				mkdir -p "$TARGET_HOME/$d"
				chown "$TARGET_USER:$ugroup" "$TARGET_HOME/$d"
			fi
		done
		find . ! -type d | while IFS= read -r f; do
			dst="$TARGET_HOME/$f"
			if [ -e "$dst" ] || [ -h "$dst" ]; then
				if [ ! -h "$f" ] && [ ! -h "$dst" ] && cmp -s "$f" "$dst"; then
					continue
				fi
				mv "$dst" "$dst.h77-bak-$stamp"
				echo "   kept the old ${f#./} as ${f#./}.h77-bak-$stamp"
			fi
			cp -Pp "$f" "$dst"
			chown -h "$TARGET_USER:$ugroup" "$dst"
		done
	)
fi

echo ""
msg "done. Reboot, log in as ${TARGET_USER:-your user} on tty1 and $VARIANT starts from ~/.profile."
msg "keybinds: ~/README.md. Later updates of the hybrid-d77 packages: doas h77-update"
