# Wii Retro Kit — portable Windows test (v0.4.6-portable-test)

Experimental x64 Windows 10/11 package, based on the v0.4.3 Python/Tkinter installer.
Extract the entire ZIP into a new folder. Double-click Start-Wii-Retro-Kit.bat.
The launcher prefers the included runtime; no installation, registry changes, administrator permissions, pip or PowerShell required on the user's PC. Delete the folder to remove it. Do not copy the runtime to the Wii SD card.

The included Python 3.13.17 embeddable package is from python.org; Tcl/Tk components come from the matching CPython Windows installation. See runtime/LICENSE.txt, runtime/LICENSE-full.txt and runtime/PROVENANCE.json. The project MIT license does not replace third-party licenses. No custom executable is signed; Windows security policies can still block downloaded files. Do not disable protections.

USB Loader GX 4.0 r1283 is fetched from the official wiidev GitHub release and validated with a pinned SHA-256 and size rather than the inconsistent OSC archive. Other applications remain on OSC. The manifest distinguishes OSC and upstream verification. This test includes download retries with fresh OSC metadata and cache-control headers. Persistent mismatches are rejected; offline mode remains available. It uses with the original nine apps. Arcade expansion is separate. Automated GUI and offline smoke tests do not establish Wii hardware compatibility or guarantee online OSC availability.

For the source installer or Linux/macOS, see https://github.com/Calais1986/wii-retro-kit/releases/tag/v0.4.3 .
