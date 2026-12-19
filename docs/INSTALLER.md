# Installer reference — v0.5.3

For first-time users, read the [complete tutorial](USER-GUIDE.md). For system design and pending source migration, see [architecture](ARCHITECTURE.md).

## Runtime and commands

Windows ZIP includes official CPython 3.13.17 x64 and matching Tk/Tcl. Linux/macOS requires Python 3.10+ with Tkinter. No external Python packages.

```sh
python3 installer.py
python3 installer.py --zip Wii-Retro-Kit-SD.zip
python3 installer.py --sd /path/to/empty-sd
python3 installer.py --local upstream --zip Wii-Retro-Kit-offline.zip
```

Windows: use Start-Wii-Retro-Kit.bat with the same arguments. --zip and --sd are mutually exclusive. --local requires one of them. No arguments opens GUI. CLI is strict. The old build_sd.py command is a legacy utility, not the recommended entry point and does not implement full installer recovery.

## Acquisition and recovery

Four pinned official GitHub releases (USB Loader GX, Snes9x GX, FCE Ultra GX, VBA GX); five OSC v4 entries. apps.json contains IDs; direct pins are currently in installer.py. Planned upstream-first resolver and consolidated manifest are not yet deployed.

Downloads stream into unique upstream/download-* directories in 1 MiB chunks, are validated and extracted, then removed. Isolated system temporary folders protect the shared stage. User archives remain untouched. Forced interruption can leave installer-owned temporary files.

Offline requires all nine named archives. Match case-insensitively; one unambiguous browser suffix accepted. No network. Manual ZIPs receive structural checks and recorded SHA-256, not verified upstream status.

Online GUI offers Retry, Select local ZIP, Skip application, Cancel build. Invalid local replacements return to recovery. Skip preserves previously completed apps. Cancel and all-skipped produce no completed output. CLI and offline failures are fatal.

## Output

New ZIP or existing empty directory; no formatting, overwrite or console modification. Destination rechecked before publish, best-effort rollback. wii-retro-manifest.json records ID, status, source/input, observed hash, verification flags and boot files or skip reason. Local source URL is a reference, not proof of actual origin. WII-RETRO-README.txt lists omissions and replacements. Shared game directories may exist for skipped apps.

The 0.5.4-ds3-preview build also generates separate DualShock 3 USB profiles for included Nintendont and WiiStation apps; the manifest records the profile path and whether generated or preserved. No additional downloads or console system modifications are performed.

## Validation

Automated tests cover archive safety, checksum mismatch, retry, offline matching, recovery via replacement/skip/cancel, cleanup and preservation of user ZIPs. Windows GUI construction and fixture builds on all three platforms were tested. Live server checks can fail intermittently; user reported two OSC failures in v0.5.3, exact app IDs unconfirmed. No universal Wii hardware/controller compatibility is claimed.

[Release CI](https://github.com/Calais1986/wii-retro-kit/actions/runs/48345914500).
