# hybrid-d77 :: Guzzinit, the user's own GTK 4 service manager
# (github.com/dani-77/guzzinit), written for Dinit on Chimera first. Not
# in cports. Built as a regular Python package (pyproject, setuptools):
# its [project.scripts] entry gives /usr/bin/guzzinit, so the repo's own
# bin/ launcher, which searches for a checkout, isn't needed.
pkgname = "guzzinit"
pkgver = "0.1.0"
pkgrel = 0
build_style = "python_pep517"
hostmakedepends = [
    "python-build",
    "python-installer",
    "python-setuptools",
    "python-wheel",
]
depends = ["gtk4", "python-gobject"]
pkgdesc = "GTK 4 service manager for Dinit, runit, 66, OpenRC and CRUX rc"
license = "MIT"
url = "https://github.com/dani-77/guzzinit"
source = f"{url}/archive/refs/tags/{pkgver}.tar.gz"
sha256 = "74dab2fd8393528cb299f6feedadd369bb14ff7975a4492d73eb39318401cb66"
# its tests drive the real init systems and a GTK display, neither of
# which exists in the build sandbox
options = ["!check"]


def post_install(self):
    self.install_file("guzzinit.desktop", "usr/share/applications")
    self.install_file(
        "assets/guzzinit.svg", "usr/share/icons/hicolor/scalable/apps"
    )
    for size in ["16", "24", "32", "48", "64", "128", "256", "512"]:
        self.install_file(
            f"assets/icons/{size}x{size}.png",
            f"usr/share/icons/hicolor/{size}x{size}/apps",
            name="guzzinit.png",
        )
    self.install_license("LICENSE")
