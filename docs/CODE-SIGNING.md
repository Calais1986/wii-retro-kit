# Code signing — deferred

Starting with v0.4.3, this project distributes the Python source and a BAT launcher, not a standalone Windows executable. The earlier unsigned EXE releases are superseded. No signing service is configured. Windows may still warn about downloaded scripts; do not disable security protections. Install Python from its official distributor. A future return to executable distribution would require a separate signing and runtime-license review.

Version 0.5.0 uses a BAT/PowerShell shell installer on Windows and Python on Linux/macOS. No standalone executable is included. See [Windows manual](WINDOWS.md).
