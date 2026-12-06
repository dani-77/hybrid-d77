# hybrid-d77 :: pmMac, a macOS-inspired Quickshell desktop shell
# (github.com/d77void/pmMac), for the spitfire/pmMac variant. Not in
# cports. Follows d77void's srcpkgs/pmmac: same release, same pinned
# WhiteSur icon archive and checksums, same runtime dependencies, with
# quickshell-h77 as the Quickshell and awww from cports' user tier.
# Ollama (the assistant) isn't in cports, so the assistant stays off.
# qt6-qtmultimedia: pmMac Files' video preview (import QtMultimedia),
# which d77void pulled in through its ISO package list.
#
# The Makefile builds the WhiteSur-pmMac icon theme from the second
# source, fetched (not extracted) by cbuild and handed over through
# WHITESUR_ARCHIVE, so no network is needed during install. WhiteSur's
# install.sh is bash written for GNU tools, and two of chimerautils'
# (FreeBSD) ones break it, so a shim dir goes first in PATH for that
# step: `sed` is GNU sed (gsed), since it runs `sed -i "s/.../.../"`
# with no suffix, which FreeBSD's sed rejects; and `cp` turns -r into
# -R, since FreeBSD's -r means -RL and follows the theme's ~16000
# symlinks, whose targets only exist once copied. Checked in a Chimera
# container: the theme installs with no broken links. The
# icon-theme.cache it generates is dropped: gtk's trigger builds it on
# the target.
pkgname = "pmmac"
pkgver = "0.5.1"
pkgrel = 0
hostmakedepends = [
    "bash",
    "gmake",
    "gsed",
    "gtk+3-update-icon-cache",
    "libarchive-progs",
]
depends = [
    "amorphis",
    "awww",
    "brightnessctl",
    "curl",
    "gtk+3",
    "matugen",
    "pipewire",
    "power-profiles-daemon",
    "python",
    "python-gobject",
    "qsd77",
    "qt6-qtmultimedia",
    "quickshell-h77",
    "udisks",
    "upower",
    "wl-clipboard",
    "wlsunset",
    "xdg-utils",
]
pkgdesc = "MacOS-inspired desktop shell for Niri or spitfire, built with Quickshell"
license = "MIT AND GPL-3.0-only"
url = "https://github.com/d77void/pmMac"
_whitesur_rev = "73d8040da51a9ed74e47c7366e7e9ff437601a5c"
_whitesur_archive = f"whitesur-icon-theme-{_whitesur_rev}.tar.gz"
source = [
    f"{url}/archive/refs/tags/{pkgver}.tar.gz",
    f"!https://codeload.github.com/vinceliuice/WhiteSur-icon-theme/tar.gz/{_whitesur_rev}>{_whitesur_archive}",
]
sha256 = [
    "ffd9085cdc5c3397b0b3d1384e995e163521428d7f2f2e97a9b40712c5eef090",
    "96661649071d8a9664b40d42abea75286175234473106156e9a4b25f54e6cb0c",
]


def install(self):
    shim = self.cwd / ".gnu-shim"
    shim.mkdir(exist_ok=True)
    (shim / "sed").symlink_to("/usr/bin/gsed")
    (shim / "cp").write_text(
        "#!/bin/sh\n"
        'for a do shift; [ "$a" = -r ] && a=-R; set -- "$@" "$a"; done\n'
        'exec /usr/bin/cp "$@"\n'
    )
    (shim / "cp").chmod(0o755)
    self.do(
        "gmake",
        "install",
        f"DESTDIR={self.chroot_destdir}",
        "PREFIX=/usr",
        f"WHITESUR_ARCHIVE={self.chroot_sources_path / _whitesur_archive}",
        env={"PATH": f"{self.chroot_cwd / '.gnu-shim'}:/usr/bin:/usr/sbin"},
    )
    self.uninstall("usr/share/icons/WhiteSur-pmMac/icon-theme.cache")
    self.install_license("LICENSE")
    self.install_license(
        self.destdir / "usr/share/icons/WhiteSur-pmMac/COPYING",
        name="WhiteSur-COPYING",
    )
    self.install_file("README.md", "usr/share/doc/pmmac")
    self.install_file("doc/README.md", "usr/share/doc/pmmac/doc")
