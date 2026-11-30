# hybrid-d77 :: amorphis, the user's own screen locker and idle daemon
# (github.com/dani-77/amorphis). Not in cports; pmMac depends on it.
# Follows d77void's srcpkgs/amorphis (same tarball and checksum).
#
# PAM: amorphis refuses to lock unless /etc/pam.d/amorphis exists (it
# checks that exact path), but cports' lint wants pam.d in /usr/lib. So
# the package ships /usr/lib/pam.d/amorphis and mklive.sh copies it to
# /etc/pam.d/amorphis in the image, like the skel. pmMac's lock screen
# reads the same file, through Quickshell's PamContext with
# configDirectory /etc/pam.d, where `include` only looks inside
# /etc/pam.d. Upstream's Void policy ("include system-auth") therefore
# refuses every password on Chimera, whose system-auth is in
# /usr/lib/pam.d; files/amorphis.pam calls pam_unix directly instead.
# Both were checked in a Chimera container as a normal user, with and
# without a fixed config directory (2026-11-30): the Void policy failed
# even the right password through PamContext, this one accepts the right
# password and refuses a wrong one either way.
pkgname = "amorphis"
pkgver = "0.2.0"
pkgrel = 0
build_style = "cargo"
hostmakedepends = ["cargo-auditable", "pkgconf"]
makedepends = [
    "libxcb-devel",
    "libxkbcommon-devel",
    "linux-pam-devel",
    "rust-std",
    "wayland-devel",
]
pkgdesc = "Screen locker and idle daemon for Wayland and X11"
license = "MIT"
url = "https://github.com/dani-77/amorphis"
source = f"{url}/archive/refs/tags/v{pkgver}.tar.gz"
sha256 = "b0bdf4d1ec09b2da367fea9a1c5492783341f45de4b00265241a43fc27ab8c67"


def install(self):
    from cbuild.util import cargo

    self.install_bin(cargo.target_path(self, "amorphis"))
    self.install_bin(cargo.target_path(self, "amorphis-idle"))
    for example in ["x11", "wayland", "idle"]:
        self.install_file(f"examples/{example}.toml", "usr/share/amorphis/examples")
    self.install_file(self.files_path / "amorphis.pam", "usr/lib/pam.d", name="amorphis")
    self.install_license("LICENSE")
