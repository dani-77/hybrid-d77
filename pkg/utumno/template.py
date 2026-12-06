# hybrid-d77 :: Utumno, the user's own minimal Quickshell desktop shell
# (github.com/dani-77/utumno), as the niri variant's bar/launcher/lock
# screen. Same install layout as its own Void xbps-src template (void/
# srcpkgs/utumno in that repo): the whole tree under /usr/share/
# quickshell/utumno. NOT found by a plain `qs -c utumno` (qs only
# searches $XDG_CONFIG_DIRS/quickshell, default /etc/xdg) -- launch it
# through `qsd77 run -c utumno`, which prepends /usr/share to
# XDG_CONFIG_DIRS first (confirmed on the first real niri boot).
#
# Installed by hand here instead of through its own Makefile: that
# Makefile is just an `rsync -a --delete` with a few excludes, and
# install_files() does the same copy without pulling rsync into the
# build root.
#
# depends: quickshell-h77 (this project's own Quickshell build, WITH
# the Hyprland QML module its bar needs -- see that template). Runtime
# deps besides that: the commands its
# QML actually shells out to -- amixer (alsa-utils), brightnessctl,
# curl, powerprofilesctl (power-profiles-daemon), checked against the
# source, not copied blindly from the Void template (whose
# wireless_tools/alsa-tools are never called). Listed in
# mklive-image.sh's niri package set rather than as depends=, same
# convention as h77-dots' bash -- that convention came from a cbuild
# "cannot be resolved" error whose real cause (hybrid/ had no .parent
# link, see container/cbuild-entrypoint.sh) is fixed since 2026-09-25,
# so declaring them here would now work too.
#
# bin/utumno (0.5.1 on) becomes /usr/bin/utumno with its share dir
# filled in, as the Makefile does; only its `utumno greeter` subcommand
# exists so far (greetd + dwl), which hybrid-d77 doesn't use, so neither
# is a dependency. bin/ itself stays out of /usr/share, as the Makefile
# leaves it out too.
#
# eww + atop (0.4.0 on): clicking CPU or RAM on the bar opens an eww
# system monitor (monitor/d77-monitor, with its eww.yuck/eww.scss next to
# it, so no eww config needs installing). Its data comes from dgop, which
# isn't in cports, or else from atop, which d77-monitor parses itself.
# Both are in cports' user tier and are declared here, not only in the
# ISO package set, so h77-update pulls them in on installed systems too.
pkgname = "utumno"
pkgver = "0.5.2"
pkgrel = 0
depends = ["quickshell-h77", "eww", "atop"]
pkgdesc = "Minimal Quickshell desktop shell for Wayland compositors"
license = "MIT"
url = "https://github.com/dani-77/utumno"
source = f"{url}/archive/refs/tags/{pkgver}.tar.gz"
sha256 = "36286cbc7dd5aaa25c046f5a422502ef282a40b0174a9225ff4a3842e4f39e13"


def install(self):
    self.install_dir("usr/share/quickshell/utumno")
    for f in self.cwd.iterdir():
        if f.name in [".git", ".gitignore", ".claude", "Makefile", "void", "bin"]:
            continue
        if f.is_dir():
            self.install_files(f, "usr/share/quickshell/utumno")
        else:
            self.install_file(f, "usr/share/quickshell/utumno")
    _share = "/usr/share/quickshell/utumno"
    cmd = (self.cwd / "bin/utumno").read_text().replace("@SHAREDIR@", _share)
    (self.cwd / "utumno.cmd").write_text(cmd)
    self.install_bin("utumno.cmd", name="utumno")
    self.install_license("LICENSE")
