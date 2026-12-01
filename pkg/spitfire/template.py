# hybrid-d77 :: spitfire, the user's own tiling Wayland compositor
# (github.com/dani-77/spitfire), for the spitfire/pmMac variant. Not in
# cports. Follows d77void's srcpkgs/spitfire (same features, same
# tarball and checksum) in the shape of cports' own user/niri: both are
# Smithay compositors, and Smithay comes from git in Cargo.lock, which
# cargo vendor fetches in the prepare phase.
#
# Installed by hand rather than through the project's Makefile: its
# install target expects target/release/, while cbuild builds into a
# per-triple target dir (cargo.target_path). Same files as the Makefile,
# except spitfire-portals.conf, which goes to /usr/share like niri's
# instead of /etc (xdg-desktop-portal reads both). spitfire-session runs
# dbus-run-session, hence dbus. libEGL is loaded at runtime, so it's
# declared like niri's, but from libglvnd, which replaced mesa-egl-libs
# (niri's template still names the old package).
pkgname = "spitfire"
pkgver = "0.10.1"
pkgrel = 0
build_style = "cargo"
make_build_args = ["--features", "udev,xwayland"]
make_check_args = [*make_build_args]
hostmakedepends = ["cargo-auditable", "pkgconf"]
makedepends = [
    "libdisplay-info-devel",
    "libinput-devel",
    "libseat-devel",
    "libxkbcommon-devel",
    "mesa-devel",
    "pixman-devel",
    "rust-std",
    "udev-devel",
    "wayland-devel",
]
depends = ["dbus", "so:libEGL.so.1!libglvnd", "xwayland-satellite"]
pkgdesc = "Tiling Wayland compositor with a live-reloadable Lua config"
license = "MIT"
url = "https://github.com/dani-77/spitfire"
source = f"{url}/archive/refs/tags/v{pkgver}.tar.gz"
sha256 = "695eb681335058719967543014f027807afb47988e38d0f1c8e5dec5818f2d71"


def install(self):
    from cbuild.util import cargo

    self.install_bin(cargo.target_path(self, "spitfire"))
    self.install_bin(cargo.target_path(self, "spitfirectl"))
    self.install_bin("packaging/spitfire-session")
    self.install_file("packaging/spitfire.desktop", "usr/share/wayland-sessions")
    self.install_file(
        "packaging/spitfire-portals.conf", "usr/share/xdg-desktop-portal"
    )
    self.install_file(
        "assets/logo/spitfire-wc-icon.svg",
        "usr/share/icons/hicolor/scalable/apps",
        name="spitfire.svg",
    )
    for size in ["16", "32", "192", "512"]:
        self.install_file(
            f"assets/logo/spitfire-wc-icon-{size}.png",
            f"usr/share/icons/hicolor/{size}x{size}/apps",
            name="spitfire.png",
        )
    self.install_file("examples/config.lua", "usr/share/spitfire")
    self.install_license("LICENSE")
