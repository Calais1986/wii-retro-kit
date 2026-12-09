# Windows runtime and code signing

v0.5.3 distributes a ZIP with BAT, shared Python source and official CPython 3.13.17 x64 embedded runtime supplemented with matching Tcl/Tk. No custom EXE launcher or PowerShell installer. The official runtime includes python.exe and DLLs.

Windows packaging verifies the official embedded ZIP SHA-256, copies matching GUI libraries and runtime notices, and records provenance in runtime/PROVENANCE.json. The isolated runtime uses python313._pth. No Python installation, administrator access or pip required for the Windows package.

No project signing service is configured. Windows security policy or SmartScreen may still warn or block files. Verify the official release source; do not bypass protections. Earlier PyInstaller/PowerShell experiments are retired. No separate EXE or portable edition is planned.
