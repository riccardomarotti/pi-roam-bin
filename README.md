# pi-roam-bin

Official stable x86_64 archives from https://dl.earendil.com/pi-roam/stable/manifest.json.
Node, esbuild and pi-env are private to /opt/pi-roam. Only pi-roam goes on PATH.

Run python3 update.py before makepkg -si.
Edit PKGBUILD.in for packaging changes. For a local build matching AUR, first clone the AUR repo into aur/.
The previous PKGBUILD is read as text. New upstream versions reset pkgrel to 1.
For a newer build of the same version, only pkgrel increases. The legacy .r suffix
is retained unchanged until the first upstream version increase.
The workflow regenerates PKGBUILD and .SRCINFO each run and publishes only to AUR.
Use main as default branch. Run manually without AUR_SSH_PRIVATE_KEY for a build-only test.
Adding that repository secret enables AUR publication on pushes to main, manual and daily runs.
