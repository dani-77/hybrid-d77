# hybrid-d77 :: spitfire session dotfiles, for the spitfire variant:
# spitfire with the pmMac desktop shell. Adapted from d77void's pmmac
# variant (pmmac/skel there): its config.lua, README.md, pmMac wallpaper
# state and wall_macos*.jpg wallpapers, plus hybrid-d77's own d77.png.
# Changes from d77void's config.lua: the polkit agent is at Chimera's
# /usr/lib path, the Qt theme stays qt6ct (h77-dots' /etc/environment)
# instead of gtk3, there's no d77run binding (not in this image), and
# h77-welcome starts from a marker file, as on niri, instead of
# d77void's ~/.auto.sh.
#
# Ships its own skel .profile and README.md, same paths as h77-sway-dots
# and h77-niri-dots -- the three are alternative sessions, one per ISO,
# never meant to be installed together.
#
# The skel goes to /usr/share/hybrid-d77/skel like the other *-dots
# packages; mklive.sh copies it into the image's /etc/skel. pmMac's
# wallpaper state points at /usr/share/backgrounds/hybrid-d77-pmmac.jpg
# (wall_macos2.jpg), installed here outside the skel, as d77void does.
# The dock's pinned apps start as pmMac Files, Firefox and Alacritty:
# pmMac's Settings.qml pins librewolf.desktop, which isn't in this image,
# and a dock-pins.json in its state dir (~/.local/state/pmmac, from the
# shell's StateDir pragma) takes precedence over Settings.qml.
pkgname = "h77-spitfire-dots"
pkgver = "0.1.0"
pkgrel = 1
build_style = "meta"
depends = ["h77-dots", "h77-welcome", "pmmac", "spitfire"]
pkgdesc = "Spitfire session dotfiles for hybrid-d77"
license = "custom:meta"
url = "https://github.com/dani-77/hybrid-d77"


def install(self):
    self.install_files(self.template_path / "skel", "usr/share/hybrid-d77")
    self.install_file(
        self.files_path / "hybrid-d77-pmmac.jpg", "usr/share/backgrounds"
    )
